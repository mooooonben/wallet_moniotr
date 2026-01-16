"""
Lido Staking Position Query Module
Query stETH and wstETH staking positions
"""

from web3 import Web3
from config import ETH_RPC_URL
from protocols_config import LIDO_ETH
from utils.price import get_token_price

# stETH ABI (ERC-20 + Lido specific)
STETH_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "symbol",
        "outputs": [{"name": "", "type": "string"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "getTotalPooledEther",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "getTotalShares",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [{"name": "_account", "type": "address"}],
        "name": "sharesOf",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [{"name": "_sharesAmount", "type": "uint256"}],
        "name": "getPooledEthByShares",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    }
]

# wstETH ABI
WSTETH_ABI = [
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "symbol",
        "outputs": [{"name": "", "type": "string"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "stEthPerToken",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "tokensPerStEth",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [{"name": "_wstETHAmount", "type": "uint256"}],
        "name": "getStETHByWstETH",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [{"name": "_stETHAmount", "type": "uint256"}],
        "name": "getWstETHByStETH",
        "outputs": [{"name": "", "type": "uint256"}],
        "type": "function"
    }
]


def get_lido_positions(address: str, include_prices: bool = True) -> dict:
    """
    Query Lido staking positions (stETH and wstETH)

    Args:
        address: Ethereum wallet address
        include_prices: Whether to fetch USD prices (default True)

    Returns:
        dict: Staking position data including stETH and wstETH balances
    """
    try:
        # Connect to Ethereum
        w3 = Web3(Web3.HTTPProvider(ETH_RPC_URL))

        if not w3.is_connected():
            return {
                'success': False,
                'error': 'Cannot connect to Ethereum node',
                'chain': 'ETH',
                'protocol': 'lido'
            }

        # Validate address
        if not w3.is_address(address):
            return {
                'success': False,
                'error': 'Invalid Ethereum address format',
                'chain': 'ETH',
                'protocol': 'lido'
            }

        checksum_address = w3.to_checksum_address(address)

        # Contract addresses
        steth_address = w3.to_checksum_address(LIDO_ETH["contracts"]["stETH"])
        wsteth_address = w3.to_checksum_address(LIDO_ETH["contracts"]["wstETH"])

        # Create contract instances
        steth = w3.eth.contract(address=steth_address, abi=STETH_ABI)
        wsteth = w3.eth.contract(address=wsteth_address, abi=WSTETH_ABI)

        # Query stETH balance
        steth_balance_raw = steth.functions.balanceOf(checksum_address).call()
        steth_balance = steth_balance_raw / 1e18

        # Query wstETH balance
        wsteth_balance_raw = wsteth.functions.balanceOf(checksum_address).call()
        wsteth_balance = wsteth_balance_raw / 1e18

        # Get wstETH -> stETH conversion rate
        steth_per_wsteth = 1.0
        wsteth_as_steth = 0.0
        if wsteth_balance_raw > 0:
            wsteth_as_steth_raw = wsteth.functions.getStETHByWstETH(wsteth_balance_raw).call()
            wsteth_as_steth = wsteth_as_steth_raw / 1e18
            steth_per_wsteth = wsteth_as_steth / wsteth_balance if wsteth_balance > 0 else 1.0
        else:
            # Get rate even if balance is 0
            try:
                steth_per_token = wsteth.functions.stEthPerToken().call()
                steth_per_wsteth = steth_per_token / 1e18
            except Exception:
                steth_per_wsteth = 1.0

        # Total stETH equivalent
        total_steth = steth_balance + wsteth_as_steth

        # Build positions data
        positions = {
            "stETH": {
                "token": "stETH",
                "token_address": steth_address,
                "balance": steth_balance,
                "balance_raw": str(steth_balance_raw),
                "decimals": 18,
            },
            "wstETH": {
                "token": "wstETH",
                "token_address": wsteth_address,
                "balance": wsteth_balance,
                "balance_raw": str(wsteth_balance_raw),
                "decimals": 18,
                "steth_equivalent": wsteth_as_steth,
            }
        }

        # Get current block
        block_number = w3.eth.block_number

        result = {
            "success": True,
            "chain": "ETH",
            "address": checksum_address,
            "protocol": "lido",
            "protocol_name": "Lido",
            "position_type": "staking",
            "positions": positions,
            "total_steth": total_steth,
            "steth_per_wsteth": round(steth_per_wsteth, 6),
            "block_height": block_number,
            "rpc_url": ETH_RPC_URL,
        }

        # Fetch USD prices if requested
        if include_prices:
            eth_price = get_token_price("ETH")
            steth_price = get_token_price("stETH")

            # Use stETH price if available, otherwise approximate with ETH price
            price_to_use = steth_price if steth_price else eth_price

            if price_to_use:
                positions["stETH"]["price_usd"] = price_to_use
                positions["stETH"]["value_usd"] = round(steth_balance * price_to_use, 2)

                positions["wstETH"]["price_usd"] = round(price_to_use * steth_per_wsteth, 2)
                positions["wstETH"]["value_usd"] = round(wsteth_as_steth * price_to_use, 2)

                result["total_value_usd"] = round(total_steth * price_to_use, 2)
                result["eth_price_usd"] = eth_price
                result["steth_price_usd"] = steth_price

        return result

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'ETH',
            'protocol': 'lido'
        }


def get_lido_stats() -> dict:
    """
    Get Lido protocol statistics

    Returns:
        dict: Protocol stats including total staked, APR, etc.
    """
    try:
        w3 = Web3(Web3.HTTPProvider(ETH_RPC_URL))

        if not w3.is_connected():
            return {
                'success': False,
                'error': 'Cannot connect to Ethereum node',
                'chain': 'ETH',
                'protocol': 'lido'
            }

        steth_address = w3.to_checksum_address(LIDO_ETH["contracts"]["stETH"])
        wsteth_address = w3.to_checksum_address(LIDO_ETH["contracts"]["wstETH"])

        steth = w3.eth.contract(address=steth_address, abi=STETH_ABI)
        wsteth = w3.eth.contract(address=wsteth_address, abi=WSTETH_ABI)

        # Get total pooled ether
        total_pooled_ether = steth.functions.getTotalPooledEther().call()
        total_shares = steth.functions.getTotalShares().call()

        # Get wstETH/stETH rate
        steth_per_wsteth = wsteth.functions.stEthPerToken().call()

        # Get prices for TVL calculation
        eth_price = get_token_price("ETH")
        tvl_usd = None
        if eth_price:
            tvl_usd = round((total_pooled_ether / 1e18) * eth_price, 2)

        return {
            "success": True,
            "chain": "ETH",
            "protocol": "lido",
            "protocol_name": "Lido",
            "stats": {
                "total_pooled_ether": total_pooled_ether / 1e18,
                "total_shares": total_shares / 1e18,
                "steth_per_wsteth": steth_per_wsteth / 1e18,
                "tvl_usd": tvl_usd,
            },
            "block_height": w3.eth.block_number,
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'ETH',
            'protocol': 'lido'
        }
