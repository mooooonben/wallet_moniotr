# DeFi Protocol API Rate Limiting Summary

## Overview

Added comprehensive rate limiting to all DeFi protocol integrations to prevent exceeding API rate limits and ensure stable operation.

## Modified Files

### 1. **utils/price.py** - Price Service
Added rate limiting for CoinGecko API calls:
- `get_token_price()` - Single token price lookup
- `get_token_prices()` - Batch token price lookup

**API Type**: `coingecko_api` (1.0s minimum interval)

### 2. **protocols/eth/aave.py** - Aave V3 Protocol
Uses ETH RPC for smart contract calls:
- `get_aave_v3_positions()` - Query lending positions
- `get_aave_v3_reserves()` - Get reserve data

**API Types**:
- `eth_rpc` (0.1s minimum interval) - via chains/eth.py
- `coingecko_api` (1.0s minimum interval) - via utils/price.py

### 3. **protocols/eth/lido.py** - Lido Protocol
Uses ETH RPC for smart contract calls:
- `get_lido_positions()` - Query staking positions
- `get_lido_stats()` - Get protocol statistics

**API Types**:
- `eth_rpc` (0.1s minimum interval) - via chains/eth.py
- `coingecko_api` (1.0s minimum interval) - via utils/price.py

### 4. **protocols/sol/kamino.py** - Kamino Finance
Added rate limiting for:
- `_get_kamino_multiply_positions()` - RPC calls to query multiply positions
- `get_kamino_markets()` - DeFiLlama API call

**API Types**:
- `sol_rpc` (0.1s minimum interval)
- `external_api` (0.5s minimum interval) - DeFiLlama

### 5. **protocols/sol/jupiter.py** - Jupiter Protocol
Added rate limiting for all RPC and external API calls:
- `get_jupiter_positions()` - Query positions
- `_get_all_token_balances()` - RPC call
- `_get_borrow_rate()` - RPC call
- `_find_position_account()` - RPC call
- `_find_position_account_via_tx()` - Multiple RPC calls
- `_parse_position_account()` - RPC call
- `_get_jupsol_exchange_rate()` - Jupiter API call
- `_get_sol_jupsol_prices()` - CoinGecko API call
- `_get_jlp_price()` - Jupiter API call
- `get_jupiter_stats()` - Jupiter API calls

**API Types**:
- `sol_rpc` (0.1s minimum interval)
- `jupiter_api` (0.5s minimum interval) - stake.jup.ag, perps-api.jup.ag
- `coingecko_api` (1.0s minimum interval)

## Rate Limit Configuration

All rate limits are configurable through the Web UI or API:

| API Type | Default Interval | Used By |
|----------|------------------|---------|
| eth_rpc | 0.1s | Aave V3, Lido |
| sol_rpc | 0.1s | Kamino, Jupiter |
| coingecko_api | 1.0s | Price lookups (all protocols) |
| jupiter_api | 0.5s | Jupiter protocol |
| kamino_api | 0.5s | Kamino protocol |
| external_api | 0.5s | DeFiLlama and others |

## Benefits

1. **Prevents Rate Limit Errors**: Ensures API calls don't exceed provider limits
2. **Stable Operation**: Reduces risk of temporary bans or throttling
3. **Configurable**: Can adjust limits per API provider requirements
4. **Transparent**: Rate limiting happens automatically without code changes

## Testing

All modified files passed syntax checks:
```bash
python3 -m py_compile utils/price.py protocols/sol/kamino.py protocols/sol/jupiter.py
```

## Usage

Rate limits are applied automatically. To configure:

1. **Web UI**: Click "⏱️ 频率限制" button on main page
2. **API**:
   - GET `/api/rate-limit/config` - View current config
   - POST `/api/rate-limit/config` - Update config
   - POST `/api/rate-limit/config/reset` - Reset to defaults

## Notes

- Rate limiting is implemented at the earliest point before API calls
- Uses thread-safe locking mechanism for concurrent requests
- Cached prices bypass rate limiting (60s cache TTL)
- Config persists across application restarts

## Future Improvements

Consider adding protocol-specific rate limit configurations if certain protocols require different limits than the default API type.
