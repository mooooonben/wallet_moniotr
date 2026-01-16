"""
DeFi 代币配置文件
包含常见代币的合约地址和基本信息
"""

# Ethereum ERC-20 代币配置
ETH_TOKENS = {
    # 原生代币
    "ETH": {
        "name": "Ethereum",
        "symbol": "ETH",
        "decimals": 18,
        "address": None,  # 原生代币，无合约地址
        "type": "native"
    },

    # DeFi 协议代币
    "AAVE": {
        "name": "Aave Token",
        "symbol": "AAVE",
        "decimals": 18,
        "address": "0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9",
        "type": "erc20"
    },
    "UNI": {
        "name": "Uniswap",
        "symbol": "UNI",
        "decimals": 18,
        "address": "0x1f9840a85d5aF5bf1D1762F925BDADdC4201F984",
        "type": "erc20"
    },
    "COMP": {
        "name": "Compound",
        "symbol": "COMP",
        "decimals": 18,
        "address": "0xc00e94Cb662C3520282E6f5717214004A7f26888",
        "type": "erc20"
    },
    "MKR": {
        "name": "Maker",
        "symbol": "MKR",
        "decimals": 18,
        "address": "0x9f8F72aA9304c8B593d555F12eF6589cC3A579A2",
        "type": "erc20"
    },
    "SNX": {
        "name": "Synthetix Network Token",
        "symbol": "SNX",
        "decimals": 18,
        "address": "0xC011a73ee8576Fb46F5E1c5751cA3B9Fe0af2a6F",
        "type": "erc20"
    },
    "CRV": {
        "name": "Curve DAO Token",
        "symbol": "CRV",
        "decimals": 18,
        "address": "0xD533a949740bb3306d119CC777fa900bA034cd52",
        "type": "erc20"
    },

    # 稳定币
    "USDT": {
        "name": "Tether USD",
        "symbol": "USDT",
        "decimals": 6,
        "address": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
        "type": "erc20"
    },
    "USDC": {
        "name": "USD Coin",
        "symbol": "USDC",
        "decimals": 6,
        "address": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
        "type": "erc20"
    },
    "DAI": {
        "name": "Dai Stablecoin",
        "symbol": "DAI",
        "decimals": 18,
        "address": "0x6B175474E89094C44Da98b954EedeAC495271d0F",
        "type": "erc20"
    },

    # Wrapped 代币
    "WETH": {
        "name": "Wrapped Ether",
        "symbol": "WETH",
        "decimals": 18,
        "address": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
        "type": "erc20"
    },
    "WBTC": {
        "name": "Wrapped BTC",
        "symbol": "WBTC",
        "decimals": 8,
        "address": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
        "type": "erc20"
    }
}

# Solana SPL 代币配置
SOL_TOKENS = {
    # 原生代币
    "SOL": {
        "name": "Solana",
        "symbol": "SOL",
        "decimals": 9,
        "mint": None,  # 原生代币
        "type": "native"
    },

    # DeFi 协议代币
    "JUP": {
        "name": "Jupiter",
        "symbol": "JUP",
        "decimals": 6,
        "mint": "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN",
        "type": "spl"
    },
    "JLP": {
        "name": "Jupiter Perpetuals LP",
        "symbol": "JLP",
        "decimals": 6,
        "mint": "27G8MtK7VtTcCHkpASjSDdkWWYfoqT6ggEuKidVJidD4",
        "type": "spl"
    },
    "KMNO": {
        "name": "Kamino",
        "symbol": "KMNO",
        "decimals": 6,
        "mint": "KMNo3nJsBXfcpJTVhZcXLW7RmTwTt4GVFE7suUBo9sS",
        "type": "spl"
    },
    "ORCA": {
        "name": "Orca",
        "symbol": "ORCA",
        "decimals": 6,
        "mint": "orcaEKTdK7LKz57vaAYr9QeNsVEPfiu6QeMU1kektZE",
        "type": "spl"
    },
    "RAY": {
        "name": "Raydium",
        "symbol": "RAY",
        "decimals": 6,
        "mint": "4k3Dyjzvzp8eMZWUXbBCjEvwSkkk59S5iCNLY3QrkX6R",
        "type": "spl"
    },
    "BONK": {
        "name": "Bonk",
        "symbol": "BONK",
        "decimals": 5,
        "mint": "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263",
        "type": "spl"
    },

    # 稳定币
    "USDC": {
        "name": "USD Coin",
        "symbol": "USDC",
        "decimals": 6,
        "mint": "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v",
        "type": "spl"
    },
    "USDT": {
        "name": "Tether USD",
        "symbol": "USDT",
        "decimals": 6,
        "mint": "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB",
        "type": "spl"
    }
}

# Cosmos/Osmosis 代币配置
COSMOS_TOKENS = {
    # Osmosis 原生代币
    "OSMO": {
        "name": "Osmosis",
        "symbol": "OSMO",
        "decimals": 6,
        "denom": "uosmo",
        "type": "native",
        "coingecko_id": "osmosis"
    },

    # IBC 资产 (常见代币)
    "ATOM": {
        "name": "Cosmos Hub",
        "symbol": "ATOM",
        "decimals": 6,
        "denom": "uatom",
        "ibc_denom": "ibc/27394FB092D2ECCD56123C74F36E4C1F926001CEADA9CA97EA622B25F41E5EB2",
        "type": "ibc",
        "coingecko_id": "cosmos"
    },
    "USDC": {
        "name": "USD Coin (Axelar)",
        "symbol": "USDC",
        "decimals": 6,
        "denom": "uusdc",
        "ibc_denom": "ibc/D189335C6E4A68B513C10AB227BF1C1D38C746766278BA3EEB4FB14124F1D858",
        "type": "ibc",
        "coingecko_id": "usd-coin"
    },
    "USDC_NOBLE": {
        "name": "USD Coin (Noble)",
        "symbol": "USDC",
        "decimals": 6,
        "ibc_denom": "ibc/498A0751C798A0D9A389AA3691123DADA57DAA4FE165D5C75894505B876BA6E4",
        "type": "ibc",
        "coingecko_id": "usd-coin"
    },
    "USDT": {
        "name": "Tether USD",
        "symbol": "USDT",
        "decimals": 6,
        "ibc_denom": "ibc/4ABBEF4C8926DDDB320AE5188CFD63267ABBCEFC0583E4AE05D6E5AA2401DDAB",
        "type": "ibc",
        "coingecko_id": "tether"
    },
    "TIA": {
        "name": "Celestia",
        "symbol": "TIA",
        "decimals": 6,
        "ibc_denom": "ibc/D79E7D83AB399BFFF93433E54FAA480C191248FC556924A2A8351AE2638B3877",
        "type": "ibc",
        "coingecko_id": "celestia"
    },
    "DYDX": {
        "name": "dYdX",
        "symbol": "DYDX",
        "decimals": 18,
        "ibc_denom": "ibc/831F0B1BBB1D08A2B75311892876D71565478C532967545476DF4C2D7492E48C",
        "type": "ibc",
        "coingecko_id": "dydx-chain"
    },
    "INJ": {
        "name": "Injective",
        "symbol": "INJ",
        "decimals": 18,
        "ibc_denom": "ibc/64BA6E31FE887D66C6F8F31C7B1A80C7CA179239677B4088BB55F5EA07DBE273",
        "type": "ibc",
        "coingecko_id": "injective-protocol"
    },
    # Stride 流动性质押代币
    "stATOM": {
        "name": "Stride Staked ATOM",
        "symbol": "stATOM",
        "decimals": 6,
        "ibc_denom": "ibc/C140AFD542AE77BD7DCC83F13FDD8C5E5BB8C4929785E6EC2F4C636F98F17901",
        "type": "ibc",
        "coingecko_id": "stride-staked-atom"
    },
    "stOSMO": {
        "name": "Stride Staked OSMO",
        "symbol": "stOSMO",
        "decimals": 6,
        "ibc_denom": "ibc/D176154B0C63D1F9C6DCFB4F70349EBF2E2B5A87A05902F57A6AE92B863E9AEC",
        "type": "ibc",
        "coingecko_id": "stride-staked-osmo"
    },
    "stTIA": {
        "name": "Stride Staked TIA",
        "symbol": "stTIA",
        "decimals": 6,
        "ibc_denom": "ibc/698350B8A61D575025F3ED13E9AC9C0F45C89DEFE92F76D5838F1D3C1A7FF7C9",
        "type": "ibc",
        "coingecko_id": "stride-staked-tia"
    },
    # MilkyWay 流动性质押
    "stDYDX": {
        "name": "Stride Staked DYDX",
        "symbol": "stDYDX",
        "decimals": 18,
        "ibc_denom": "ibc/980E82A9F8E7CA8CD480F4577E73682A6D3855A267D1831485D7EBEF0E7A6C2C",
        "type": "ibc",
        "coingecko_id": "stride-staked-dydx"
    },
    # 其他主要 Cosmos 资产
    "NTRN": {
        "name": "Neutron",
        "symbol": "NTRN",
        "decimals": 6,
        "ibc_denom": "ibc/126DA09104B71B164883842B769C0E9EC1486C0887D27A9999E395C2C8FB5682",
        "type": "ibc",
        "coingecko_id": "neutron-3"
    },
    "STARS": {
        "name": "Stargaze",
        "symbol": "STARS",
        "decimals": 6,
        "ibc_denom": "ibc/987C17B11ABC2B20019178ACE62929FE9840202CE79498E29FE8E5CB02B7C0A4",
        "type": "ibc",
        "coingecko_id": "stargaze"
    },
    "JUNO": {
        "name": "Juno",
        "symbol": "JUNO",
        "decimals": 6,
        "ibc_denom": "ibc/46B44899322F3CD854D2D46DEEF881958467CDD4B3B10086DA49296BBED94BED",
        "type": "ibc",
        "coingecko_id": "juno-network"
    },
    "AKT": {
        "name": "Akash Network",
        "symbol": "AKT",
        "decimals": 6,
        "ibc_denom": "ibc/1480B8FD20AD5FCAE81EA87584D269547DD4D436843C1D20F15E00EB64743EF4",
        "type": "ibc",
        "coingecko_id": "akash-network"
    },
    "KUJI": {
        "name": "Kujira",
        "symbol": "KUJI",
        "decimals": 6,
        "ibc_denom": "ibc/BB6BCDB515050BAE97516111873CCD7BCF1FD0CCB723CC12F3C4F704D6C646CE",
        "type": "ibc",
        "coingecko_id": "kujira"
    },
    "SEI": {
        "name": "Sei",
        "symbol": "SEI",
        "decimals": 6,
        "ibc_denom": "ibc/71F11BC0AF8E526B80E44172EBA9D3F0A8E03950BB882325435691EBC9450B1D",
        "type": "ibc",
        "coingecko_id": "sei-network"
    },
    # Wrapped 资产 (Axelar)
    "WETH_AXL": {
        "name": "Wrapped ETH (Axelar)",
        "symbol": "WETH.axl",
        "decimals": 18,
        "ibc_denom": "ibc/EA1D43981D5C9A1C4AAEA9C23BB1D4FA126BA9BC7020A25E0AE4AA841EA25DC5",
        "type": "ibc",
        "coingecko_id": "ethereum"
    },
    "WBTC_AXL": {
        "name": "Wrapped BTC (Axelar)",
        "symbol": "WBTC.axl",
        "decimals": 8,
        "ibc_denom": "ibc/D1542AA8762DB13087D8364F3EA6509FD6F009A34F00426AF9E4F9FA85CBBF1F",
        "type": "ibc",
        "coingecko_id": "wrapped-bitcoin"
    }
}

# dYdX 原生代币配置
DYDX_TOKENS = {
    "DYDX": {
        "name": "dYdX",
        "symbol": "DYDX",
        "decimals": 18,
        "denom": "adydx",
        "type": "native",
        "coingecko_id": "dydx-chain"
    },
    "USDC": {
        "name": "USD Coin (Noble)",
        "symbol": "USDC",
        "decimals": 6,
        "ibc_denom": "ibc/8E27BA2D5493AF5636760E354E46004562C46AB7EC0CC4C1CA14E9E20E2545B5",
        "type": "ibc",
        "coingecko_id": "usd-coin"
    }
}

# Aptos Coin 配置
APT_TOKENS = {
    # 原生代币
    "APT": {
        "name": "Aptos Coin",
        "symbol": "APT",
        "decimals": 8,
        "type_tag": "0x1::aptos_coin::AptosCoin",
        "type": "native"
    },

    # 常见代币（示例）
    "USDC": {
        "name": "USD Coin (Wormhole)",
        "symbol": "USDC",
        "decimals": 6,
        "type_tag": "0xf22bede237a07e121b56d91a491eb7bcdfd1f5907926a9e58338f964a01b17fa::asset::USDC",
        "type": "coin"
    },
    "USDT": {
        "name": "Tether USD (Wormhole)",
        "symbol": "USDT",
        "decimals": 6,
        "type_tag": "0xf22bede237a07e121b56d91a491eb7bcdfd1f5907926a9e58338f964a01b17fa::asset::USDT",
        "type": "coin"
    },
    "WETH": {
        "name": "Wrapped Ether (Wormhole)",
        "symbol": "WETH",
        "decimals": 8,
        "type_tag": "0xf22bede237a07e121b56d91a491eb7bcdfd1f5907926a9e58338f964a01b17fa::asset::WETH",
        "type": "coin"
    }
}


def get_token_info(chain: str, symbol: str) -> dict:
    """
    获取代币信息

    Args:
        chain: 链类型 (ETH/SOL/APT/COSMOS)
        symbol: 代币符号

    Returns:
        dict: 代币信息，如果未找到返回 None
    """
    symbol = symbol.upper()

    if chain == "ETH":
        return ETH_TOKENS.get(symbol)
    elif chain == "SOL":
        return SOL_TOKENS.get(symbol)
    elif chain == "APT":
        return APT_TOKENS.get(symbol)
    elif chain == "COSMOS":
        return COSMOS_TOKENS.get(symbol)

    return None


def get_supported_tokens(chain: str) -> dict:
    """
    获取指定链支持的所有代币

    Args:
        chain: 链类型 (ETH/SOL/APT/COSMOS)

    Returns:
        dict: 代币配置字典
    """
    if chain == "ETH":
        return ETH_TOKENS
    elif chain == "SOL":
        return SOL_TOKENS
    elif chain == "APT":
        return APT_TOKENS
    elif chain == "COSMOS":
        return COSMOS_TOKENS

    return {}


def list_all_tokens() -> dict:
    """
    列出所有支持的代币

    Returns:
        dict: 按链分类的所有代币
    """
    return {
        "ETH": list(ETH_TOKENS.keys()),
        "SOL": list(SOL_TOKENS.keys()),
        "APT": list(APT_TOKENS.keys()),
        "COSMOS": list(COSMOS_TOKENS.keys())
    }
