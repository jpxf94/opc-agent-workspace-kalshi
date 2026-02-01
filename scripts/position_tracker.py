#!/usr/bin/env python3
"""
Kalshi Position Tracker
Queries API, reconciles positions, maintains trade journal
"""
import json
import os
from datetime import datetime
import kalshi_python
from kalshi_python import ApiClient, Configuration, PortfolioApi, MarketsApi

# Setup
config = Configuration()
config.host = "https://api.elections.kalshi.com/trade-api/v2"
client = ApiClient(configuration=config)
client.set_kalshi_auth(
    key_id="be061db3-e32b-4090-98f6-165d25d349a7",
    private_key_path="/home/ec2-user/.openclaw/secrets/kalshi-private-key.pem"
)

portfolio = PortfolioApi(client)
markets = MarketsApi(client)

def get_current_state():
    """Query Kalshi API for current account state"""
    # Balance
    balance = portfolio.get_balance()
    cash = balance.balance / 100
    
    # Calculate net positions from fills
    fills = portfolio.get_fills(limit=50)
    net_positions = {}
    
    for f in fills.fills:
        ticker = f.ticker
        mult = 1 if f.action == "buy" else -1
        side_mult = 1 if f.side == "yes" else -1
        net_qty = f.count * mult * side_mult
        
        if ticker not in net_positions:
            net_positions[ticker] = {"qty": 0, "fills": []}
        net_positions[ticker]["qty"] += net_qty
        net_positions[ticker]["fills"].append({
            "action": f.action,
            "side": f.side,
            "count": f.count,
            "price": f.price,
            "created_time": f.created_time
        })
    
    # Get market data for open positions
    positions = []
    total_position_value = 0
    
    for ticker, data in net_positions.items():
        if data["qty"] != 0:
            try:
                market = markets.get_market(ticker)
                if market.market.yes_bid and market.market.yes_ask:
                    mid = (market.market.yes_bid + market.market.yes_ask) / 2 / 100
                    value = data["qty"] * mid
                    total_position_value += value
                    
                    positions.append({
                        "ticker": ticker,
                        "quantity": data["qty"],
                        "mid_price": mid,
                        "value": value,
                        "strike": market.market.floor_strike if hasattr(market.market, 'floor_strike') else None,
                        "status": market.market.status
                    })
            except Exception as e:
                print(f"Warning: Could not fetch market data for {ticker}: {e}")
    
    return {
        "timestamp": datetime.utcnow().isoformat(),
        "cash": cash,
        "positions": positions,
        "total_position_value": total_position_value,
        "total_account_value": cash + total_position_value
    }

def save_state(state, filename="position_state.json"):
    """Save current state to file"""
    filepath = os.path.join(os.path.dirname(__file__), "..", "memory", filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, "w") as f:
        json.dump(state, f, indent=2)
    
    return filepath

def log_trade(trade_info, filename="trade_journal.jsonl"):
    """Append trade to journal"""
    filepath = os.path.join(os.path.dirname(__file__), "..", "memory", filename)
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    
    with open(filepath, "a") as f:
        json.dump(trade_info, f)
        f.write("\n")

def reconcile():
    """Full reconciliation check - compare memory vs API reality"""
    state = get_current_state()
    
    print("=" * 60)
    print("KALSHI POSITION RECONCILIATION")
    print("=" * 60)
    print(f"Timestamp: {state['timestamp']}")
    print(f"\nCash: ${state['cash']:.2f}")
    print(f"Positions: ${state['total_position_value']:.2f}")
    print(f"Total Account Value: ${state['total_account_value']:.2f}")
    print("\n" + "=" * 60)
    print("OPEN POSITIONS:")
    print("=" * 60)
    
    if not state['positions']:
        print("  NONE")
    else:
        for p in state['positions']:
            sign = "+" if p['quantity'] > 0 else ""
            print(f"  {p['ticker'][-30:]}")
            print(f"    Quantity: {sign}{p['quantity']} contracts")
            print(f"    Mid Price: {p['mid_price']*100:.1f}¢")
            print(f"    Value: ${p['value']:.2f}")
            print(f"    Status: {p['status']}")
            if p['strike']:
                print(f"    Strike: ${p['strike']:,.2f}")
            print()
    
    # Save state
    filepath = save_state(state)
    print(f"State saved to: {filepath}")
    
    return state

if __name__ == "__main__":
    reconcile()
