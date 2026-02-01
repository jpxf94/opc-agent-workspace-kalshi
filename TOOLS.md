# TOOLS.md - Kalshi Lead Local Notes

## Kalshi API

- **Key ID**: `be061db3-e32b-4090-98f6-165d25d349a7`
- **Private Key**: `/home/ec2-user/.openclaw/secrets/kalshi-private-key.pem`
- **Env File**: `source ~/.openclaw/secrets/kalshi.env`
- **API Docs**: https://trading-api.readme.io/reference
- **Base URL**: https://api.elections.kalshi.com/trade-api/v2 (migrated Jan 2026)

## X/Twitter

- **Cookies**: `/home/ec2-user/.openclaw/secrets/x-cookies.json`
- **Use via**: `bird` skill with cookie auth

## Markets I Trade

**KXBTCD** - Hourly BTC price (expires every hour at :00)
**KXBTC15** - 15-min BTC price (expires every 15 min at :00, :15, :30, :45)

Both follow same pattern: Will BTC be above $X at expiry time?

## Trading Protocol

1. **Edge threshold**: 3% minimum (my estimate - market price)
2. **Bet size**: $5-15 per trade (higher for >5% edge)
3. **Volume**: Target 4-6 trades per hour across both markets
4. **Token efficiency**: All analysis in one session, no sub-agents

## Notes

- Never commit secrets to git
- Secrets directory: `~/.openclaw/secrets/` (chmod 700)
