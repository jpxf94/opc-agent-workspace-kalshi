#!/usr/bin/env python3
"""Kalshi Trading Script - V2 API with RSA-SHA256 signing"""

import json
import sys
import time
import base64
import requests
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend

# Config
API_BASE = "https://api.elections.kalshi.com/trade-api/v2"
KEY_ID = "be061db3-e32b-4090-98f6-165d25d349a7"
KEY_PATH = "/home/ec2-user/.openclaw/secrets/kalshi-private-key.pem"

def load_private_key():
    with open(KEY_PATH, "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None, backend=default_backend())

def sign_request(method, path, timestamp):
    """Sign request per Kalshi V2 API spec: timestamp + method + path"""
    private_key = load_private_key()
    # Message format: timestamp (ms) + method + path
    message = f"{timestamp}{method}{path}".encode('utf-8')
    signature = private_key.sign(
        message,
        padding.PKCS1v15(),
        hashes.SHA256()
    )
    return base64.b64encode(signature).decode('utf-8')

def api_request(method, path, data=None):
    """Make authenticated API request"""
    timestamp = str(int(time.time() * 1000))
    signature = sign_request(method, path, timestamp)
    
    headers = {
        "KALSHI-ACCESS-KEY": KEY_ID,
        "KALSHI-ACCESS-SIGNATURE": signature,
        "KALSHI-ACCESS-TIMESTAMP": timestamp,
        "Content-Type": "application/json",
        "Accept": "application/json"
    }
    
    url = f"{API_BASE}{path}"
    
    try:
        if method == "GET":
            resp = requests.get(url, headers=headers, timeout=10)
        elif method == "POST":
            resp = requests.post(url, headers=headers, json=data, timeout=10)
        else:
            raise ValueError(f"Unsupported method: {method}")
        
        return resp.json()
    except Exception as e:
        return {"error": str(e)}

def get_balance():
    return api_request("GET", "/portfolio/balance")

def get_positions():
    return api_request("GET", "/portfolio/positions")

def place_order(ticker, side, count, price_cents):
    """Place a limit order
    side: 'yes' or 'no'
    price_cents: price in cents (1-99)
    """
    data = {
        "ticker": ticker,
        "action": "buy",
        "side": side,
        "count": count,
        "type": "limit",
    }
    if side == "yes":
        data["yes_price"] = price_cents
    else:
        data["no_price"] = price_cents
    
    return api_request("POST", "/portfolio/orders", data)

def main():
    if len(sys.argv) < 2:
        print("Usage: kalshi_trade.py <command> [args]")
        print("Commands: balance, positions, buy <ticker> <yes|no> <count> <price_cents>")
        sys.exit(1)
    
    cmd = sys.argv[1]
    
    if cmd == "balance":
        print(json.dumps(get_balance(), indent=2))
    elif cmd == "positions":
        print(json.dumps(get_positions(), indent=2))
    elif cmd == "buy":
        if len(sys.argv) != 6:
            print("Usage: buy <ticker> <yes|no> <count> <price_cents>")
            sys.exit(1)
        ticker, side, count, price = sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
        print(json.dumps(place_order(ticker, side, count, price), indent=2))
    else:
        print(f"Unknown command: {cmd}")
        sys.exit(1)

if __name__ == "__main__":
    main()
