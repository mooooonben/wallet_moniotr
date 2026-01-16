"""
Price Service - CoinGecko API Integration
Provides token price queries with caching support
"""

import time
import requests
from typing import Dict, List, Optional
from rate_limiter import rate_limiter

# CoinGecko API endpoint
COINGECKO_API_URL = "https://api.coingecko.com/api/v3"

# Token symbol to CoinGecko ID mapping
COINGECKO_IDS = {
    # Native tokens
    "ETH": "ethereum",
    "SOL": "solana",
    "APT": "aptos",

    # Stablecoins
    "USDC": "usd-coin",
    "USDT": "tether",
    "DAI": "dai",
    "FRAX": "frax",

    # Ethereum DeFi tokens
    "AAVE": "aave",
    "UNI": "uniswap",
    "COMP": "compound-governance-token",
    "MKR": "maker",
    "CRV": "curve-dao-token",
    "LDO": "lido-dao",
    "SNX": "havven",
    "LINK": "chainlink",
    "WETH": "weth",
    "WBTC": "wrapped-bitcoin",
    "stETH": "staked-ether",
    "wstETH": "wrapped-steth",
    "cbETH": "coinbase-wrapped-staked-eth",
    "rETH": "rocket-pool-eth",

    # Solana DeFi tokens
    "JUP": "jupiter-exchange-solana",
    "RAY": "raydium",
    "ORCA": "orca",
    "MNDE": "marinade",
    "mSOL": "msol",
    "jitoSOL": "jito-staked-sol",
    "BONK": "bonk",
    "JTO": "jito-governance-token",
    "KMNO": "kamino",

    # Other common tokens
    "BTC": "bitcoin",
    "BNB": "binancecoin",
    "MATIC": "matic-network",
    "ARB": "arbitrum",
    "OP": "optimism",
}

# Price cache: {token_id: {"price": float, "timestamp": float}}
_price_cache: Dict[str, Dict] = {}
CACHE_TTL = 60  # Cache TTL in seconds


def get_coingecko_id(symbol: str) -> Optional[str]:
    """Get CoinGecko ID for a token symbol"""
    return COINGECKO_IDS.get(symbol.upper())


def clear_price_cache():
    """Clear all cached prices"""
    global _price_cache
    _price_cache = {}


def _is_cache_valid(token_id: str) -> bool:
    """Check if cached price is still valid"""
    if token_id not in _price_cache:
        return False
    cache_entry = _price_cache[token_id]
    return (time.time() - cache_entry["timestamp"]) < CACHE_TTL


def get_token_price(symbol_or_id: str, vs_currency: str = "usd") -> Optional[float]:
    """
    Get the current price of a token in the specified currency

    Args:
        symbol_or_id: Token symbol (e.g., "ETH", "AAVE") or CoinGecko ID (e.g., "osmosis", "cosmos")
        vs_currency: Target currency (default: "usd")

    Returns:
        Token price or None if not found
    """
    # 先尝试作为 symbol 查找
    token_id = get_coingecko_id(symbol_or_id)
    # 如果找不到，假设传入的就是 coingecko_id
    if not token_id:
        token_id = symbol_or_id.lower()

    # Check cache
    cache_key = f"{token_id}_{vs_currency}"
    if _is_cache_valid(cache_key):
        return _price_cache[cache_key]["price"]

    try:
        # Apply rate limiting for CoinGecko API
        rate_limiter.wait_if_needed('coingecko_api')

        response = requests.get(
            f"{COINGECKO_API_URL}/simple/price",
            params={
                "ids": token_id,
                "vs_currencies": vs_currency
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        if token_id in data and vs_currency in data[token_id]:
            price = data[token_id][vs_currency]
            _price_cache[cache_key] = {
                "price": price,
                "timestamp": time.time()
            }
            return price
        return None
    except Exception as e:
        print(f"Error fetching price for {symbol_or_id}: {e}")
        return None


def get_token_prices(symbols: List[str], vs_currency: str = "usd") -> Dict[str, Optional[float]]:
    """
    Get prices for multiple tokens in a single API call

    Args:
        symbols: List of token symbols
        vs_currency: Target currency (default: "usd")

    Returns:
        Dictionary mapping symbol to price (None if not found)
    """
    result = {}
    symbols_to_fetch = []
    token_id_to_symbol = {}

    # Check cache first
    for symbol in symbols:
        token_id = get_coingecko_id(symbol)
        if not token_id:
            result[symbol] = None
            continue

        cache_key = f"{token_id}_{vs_currency}"
        if _is_cache_valid(cache_key):
            result[symbol] = _price_cache[cache_key]["price"]
        else:
            symbols_to_fetch.append(symbol)
            token_id_to_symbol[token_id] = symbol

    # Fetch missing prices
    if symbols_to_fetch:
        token_ids = [get_coingecko_id(s) for s in symbols_to_fetch if get_coingecko_id(s)]

        if token_ids:
            try:
                # Apply rate limiting for CoinGecko API
                rate_limiter.wait_if_needed('coingecko_api')

                response = requests.get(
                    f"{COINGECKO_API_URL}/simple/price",
                    params={
                        "ids": ",".join(token_ids),
                        "vs_currencies": vs_currency
                    },
                    timeout=10
                )
                response.raise_for_status()
                data = response.json()

                for token_id, price_data in data.items():
                    if vs_currency in price_data:
                        price = price_data[vs_currency]
                        symbol = token_id_to_symbol.get(token_id)
                        if symbol:
                            result[symbol] = price
                            cache_key = f"{token_id}_{vs_currency}"
                            _price_cache[cache_key] = {
                                "price": price,
                                "timestamp": time.time()
                            }
            except Exception as e:
                print(f"Error fetching prices: {e}")

    # Fill in None for any missing symbols
    for symbol in symbols:
        if symbol not in result:
            result[symbol] = None

    return result


def calculate_usd_value(amount: float, symbol: str) -> Optional[float]:
    """
    Calculate USD value for a token amount

    Args:
        amount: Token amount
        symbol: Token symbol

    Returns:
        USD value or None if price not available
    """
    price = get_token_price(symbol)
    if price is not None:
        return amount * price
    return None


def get_supported_price_tokens() -> List[str]:
    """Get list of tokens with price support"""
    return list(COINGECKO_IDS.keys())


# Aave specific token mappings (aToken symbol to underlying)
AAVE_TOKEN_MAPPING = {
    "aEthWETH": "ETH",
    "aEthUSDC": "USDC",
    "aEthUSDT": "USDT",
    "aEthDAI": "DAI",
    "aEthWBTC": "WBTC",
    "aEthLINK": "LINK",
    "aEthAAVE": "AAVE",
    # Variable debt tokens
    "variableDebtEthWETH": "ETH",
    "variableDebtEthUSDC": "USDC",
    "variableDebtEthUSDT": "USDT",
    "variableDebtEthDAI": "DAI",
    "variableDebtEthWBTC": "WBTC",
}


def get_underlying_symbol(atoken_symbol: str) -> str:
    """Get underlying token symbol from aToken symbol"""
    return AAVE_TOKEN_MAPPING.get(atoken_symbol, atoken_symbol)
