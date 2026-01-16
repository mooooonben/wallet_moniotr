"""
DeFi Protocol Configuration
Contract addresses and protocol metadata for supported DeFi protocols
"""

# =============================================================================
# ETHEREUM PROTOCOLS
# =============================================================================

# Aave V3 Ethereum Mainnet
AAVE_V3_ETH = {
    "name": "Aave V3",
    "chain": "ETH",
    "type": "lending",
    "contracts": {
        "pool": "0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2",
        "pool_data_provider": "0x7B4EB56E7CD4b454BA8ff71E4518426369a138a3",
        "ui_pool_data_provider": "0x91c0eA31b49B69Ea18607702c5d9aC360bf3dE7d",
        "oracle": "0x54586bE62E3c3580375aE3723C145253060Ca0C2",
    },
    # Aave V3 reserve tokens on Ethereum
    "reserves": {
        "WETH": {
            "underlying": "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",
            "aToken": "0x4d5F47FA6A74757f35C14fD3a6Ef8E3C9BC514E8",
            "variableDebtToken": "0xeA51d7853EEFb32b6ee06b1C12E6dcCA88Be0fFE",
            "decimals": 18,
            "symbol": "ETH",
        },
        "USDC": {
            "underlying": "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            "aToken": "0x98C23E9d8f34FEFb1B7BD6a91B7FF122F4e16F5c",
            "variableDebtToken": "0x72E95b8931767C79bA4EeE721354d6E99a61D004",
            "decimals": 6,
            "symbol": "USDC",
        },
        "USDT": {
            "underlying": "0xdAC17F958D2ee523a2206206994597C13D831ec7",
            "aToken": "0x23878914EFE38d27C4D67Ab83ed1b93A74D4086a",
            "variableDebtToken": "0x6df1C1E379bC5a00a7b4C6e67A203333772f45A8",
            "decimals": 6,
            "symbol": "USDT",
        },
        "DAI": {
            "underlying": "0x6B175474E89094C44Da98b954EescdeCB5a6A9906",
            "aToken": "0x018008bfb33d285247A21d44E50697654f754e63",
            "variableDebtToken": "0xcF8d0c70c850859266F5C338b38F9D663181C314",
            "decimals": 18,
            "symbol": "DAI",
        },
        "WBTC": {
            "underlying": "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599",
            "aToken": "0x5Ee5bf7ae06D1Be5997A1A72006FE6C607eC6DE8",
            "variableDebtToken": "0x40aAbEf1aa8f0eEc637E0E7d92fbfFB2F26A8b7B",
            "decimals": 8,
            "symbol": "WBTC",
        },
        "LINK": {
            "underlying": "0x514910771AF9Ca656af840dff83E8264EcF986CA",
            "aToken": "0x5E8C8A7243651DB1384C0dDfDbE39761E8e7E51a",
            "variableDebtToken": "0x63B1129ca97D2b9F97f45670787Ac12a9dF1110a",
            "decimals": 18,
            "symbol": "LINK",
        },
        "AAVE": {
            "underlying": "0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9",
            "aToken": "0xA700b4eB416Be35b2911fd5Dee80678ff64fF6C9",
            "variableDebtToken": "0xBae535520Abd9f8C85E58929e0006A2c8B372F74",
            "decimals": 18,
            "symbol": "AAVE",
        },
        "wstETH": {
            "underlying": "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0",
            "aToken": "0x0B925eD163218f6662a35e0f0371Ac234f9E9371",
            "variableDebtToken": "0xC96113eED8cAB59cD8A66813bCB0cEb29F30152E",
            "decimals": 18,
            "symbol": "wstETH",
        },
        "cbETH": {
            "underlying": "0xBe9895146f7AF43049ca1c1AE358B0541Ea49704",
            "aToken": "0x977b6fc5dE62598B08C85AC8Cf2b745874E8b78c",
            "variableDebtToken": "0x0c91bcA95b5FE69164cE583A2ec9429A569798Ed",
            "decimals": 18,
            "symbol": "cbETH",
        },
        "rETH": {
            "underlying": "0xae78736Cd615f374D3085123A210448E74Fc6393",
            "aToken": "0xCc9EE9483f662091a1de4795249E24AC0aC2630f",
            "variableDebtToken": "0xae8F6F8F07D43F2528c4e4E7d7B7C37a7Ee1D0AF",
            "decimals": 18,
            "symbol": "rETH",
        },
    }
}

# Lido Staking
LIDO_ETH = {
    "name": "Lido",
    "chain": "ETH",
    "type": "staking",
    "contracts": {
        "stETH": "0xae7ab96520DE3A18E5e111B5EaAb095312D7fE84",
        "wstETH": "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0",
        "withdrawal_queue": "0x889edC2eDab5f40e902b864aD4d7AdE8E412F9B1",
    }
}

# Uniswap V3
UNISWAP_V3_ETH = {
    "name": "Uniswap V3",
    "chain": "ETH",
    "type": "lp",
    "contracts": {
        "factory": "0x1F98431c8aD98523631AE4a59f267346ea31F984",
        "nft_position_manager": "0xC36442b4a4522E871399CD717aBDD847Ab11FE88",
        "quoter_v2": "0x61fFE014bA17989E743c5F6cB21bF9697530B21e",
    }
}

# Curve Finance
CURVE_ETH = {
    "name": "Curve",
    "chain": "ETH",
    "type": "lp",
    "contracts": {
        "address_provider": "0x0000000022D53366457F9d5E68Ec105046FC4383",
        "registry": "0x90E00ACe148ca3b23Ac1bC8C240C2a7Dd9c2d7f5",
    }
}

# Compound V3
COMPOUND_V3_ETH = {
    "name": "Compound V3",
    "chain": "ETH",
    "type": "lending",
    "contracts": {
        "comet_usdc": "0xc3d688B66703497DAA19211EEdff47f25384cdc3",
        "comet_weth": "0xA17581A9E3356d9A858b789D68B4d866e593aE94",
        "rewards": "0x1B0e765F6224C21223AeA2af16c1C46E38885a40",
    }
}

# =============================================================================
# SOLANA PROTOCOLS
# =============================================================================

# Marinade Finance
MARINADE_SOL = {
    "name": "Marinade",
    "chain": "SOL",
    "type": "staking",
    "program_ids": {
        "main": "MarBmsSgKXdrN1egZf5sqe1TMai9K1rChYNDJgjq7aD",
    },
    "tokens": {
        "mSOL": "mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So",
    }
}

# Jito Staking
JITO_SOL = {
    "name": "Jito",
    "chain": "SOL",
    "type": "staking",
    "tokens": {
        "jitoSOL": "J1toso1uCk3RLmjorhTtrVwY9HJ7X8V9yYac6Y7kGCPn",
    }
}

# Kamino Finance
KAMINO_SOL = {
    "name": "Kamino",
    "chain": "SOL",
    "type": "lending",
    "program_ids": {
        "lending": "KLend2g3cP87ber8VAHJEp9gBHGqJkj58UnAqoEu8Lo",
        "liquidity": "6LtLpnUFNByNXLyCoK9wA2MykKAmQNZKBdY8s47dehDc",
    }
}

# Raydium
RAYDIUM_SOL = {
    "name": "Raydium",
    "chain": "SOL",
    "type": "lp",
    "program_ids": {
        "amm_v4": "675kPX9MHTjS2zt1qfr1NYHuzeLXfQM9H24wFSUt1Mp8",
        "clmm": "CAMMCzo5YL8w4VFF8KVHrK22GGUsp5VTaW7grrKgrWqK",
    }
}

# Orca
ORCA_SOL = {
    "name": "Orca",
    "chain": "SOL",
    "type": "lp",
    "program_ids": {
        "whirlpool": "whirLbMiicVdio4qvUfM5KAg6Ct8VwpYzGff3uctyCc",
    }
}

# Jupiter
JUPITER_SOL = {
    "name": "Jupiter",
    "chain": "SOL",
    "type": "staking",
    "program_ids": {
        "perpetuals": "PERPHjGBqRHArX4DySjwM6UJHiR3sWAatqfdBS2verq",
        "governance": "GovaE4iu227srtG2s3tZzB4RmWBzw8sTwrCLZz7kN7rY",
    },
    "tokens": {
        "JUP": "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN",
        "jupSOL": "jupSoLaHXQiZZTSfEWMTRRgpnyFm8f6sZdosWBjx93v",
    }
}

# =============================================================================
# PROTOCOL REGISTRY
# =============================================================================

ETH_PROTOCOLS = {
    "aave_v3": AAVE_V3_ETH,
    "lido": LIDO_ETH,
    "uniswap_v3": UNISWAP_V3_ETH,
    "curve": CURVE_ETH,
    "compound_v3": COMPOUND_V3_ETH,
}

SOL_PROTOCOLS = {
    "marinade": MARINADE_SOL,
    "jito": JITO_SOL,
    "kamino": KAMINO_SOL,
    "jupiter": JUPITER_SOL,
    "raydium": RAYDIUM_SOL,
    "orca": ORCA_SOL,
}

ALL_PROTOCOLS = {
    "ETH": ETH_PROTOCOLS,
    "SOL": SOL_PROTOCOLS,
}


def get_protocol_config(chain: str, protocol: str) -> dict:
    """Get configuration for a specific protocol"""
    chain = chain.upper()
    protocol = protocol.lower()

    if chain not in ALL_PROTOCOLS:
        return None

    return ALL_PROTOCOLS[chain].get(protocol)


def get_supported_protocols(chain: str = None) -> dict:
    """Get list of supported protocols, optionally filtered by chain"""
    if chain:
        chain = chain.upper()
        if chain not in ALL_PROTOCOLS:
            return {}
        return {
            protocol: config["name"]
            for protocol, config in ALL_PROTOCOLS[chain].items()
        }

    result = {}
    for chain_name, protocols in ALL_PROTOCOLS.items():
        result[chain_name] = {
            protocol: config["name"]
            for protocol, config in protocols.items()
        }
    return result


def get_protocols_by_type(position_type: str, chain: str = None) -> list:
    """Get protocols filtered by position type (lending, lp, staking)"""
    result = []
    chains_to_check = [chain.upper()] if chain else ALL_PROTOCOLS.keys()

    for chain_name in chains_to_check:
        if chain_name not in ALL_PROTOCOLS:
            continue
        for protocol_id, config in ALL_PROTOCOLS[chain_name].items():
            if config["type"] == position_type:
                result.append({
                    "chain": chain_name,
                    "protocol": protocol_id,
                    "name": config["name"],
                    "type": config["type"],
                })
    return result
