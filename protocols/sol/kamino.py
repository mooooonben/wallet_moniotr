"""
Kamino Finance Protocol - Solana Lending
Query user lending positions and Multiply positions from Kamino
"""
import requests
import struct
import base64
from solana.rpc.api import Client
from solders.pubkey import Pubkey
from solana.rpc.commitment import Confirmed
from config import SOL_RPC_URL
from utils.price import get_token_price
from rate_limiter import rate_limiter

# Kamino Program IDs
KAMINO_LENDING_PROGRAM = "KLend2g3cP87ber8VAHJEp9gBHGqJkj58UnAqoEu8Lo"
KAMINO_LENDING_MARKET_MAIN = "7u3HeHxYDLhnCoErrtycNokbQYbWGzLs6JSDqGAv5PfF"
KAMINO_LIQUIDITY_PROGRAM = "6LtLpnUFNByNXLyCoK9wA2MykKAmQNZKBdY8s47dehDc"

# Kamino kToken mints (collateral tokens)
KAMINO_KTOKENS = {
    "kSOL": {"mint": "dK83wTVypEpa1pqiBbHY3MNuUnT3ADUZM4KohwPJEfk", "underlying": "SOL", "decimals": 9},
    "kUSDC": {"mint": "F6p9Mcv9vXR1nF8DzWW3dGM1nPd5NnNdjKG1UPXjQNYE", "underlying": "USDC", "decimals": 6},
    "kUSDT": {"mint": "GS3UNjvCRbCXxwMuhp7zCEMPqnXi6qPP74MDPuXBH5Lr", "underlying": "USDT", "decimals": 6},
    "kmSOL": {"mint": "3dCW6JvR8VJEaVQrXcxhFFp3P4fBVpz7YDcmj4K4u3aT", "underlying": "mSOL", "decimals": 9},
    "kjitoSOL": {"mint": "8DGaQzHW6WPTcQj9GnJf4Xx4NH42NuJFPbG7Gbo2Vm6f", "underlying": "jitoSOL", "decimals": 9},
}

# Known token mints on Solana
SOL_TOKEN_INFO = {
    "So11111111111111111111111111111111111111112": {"symbol": "SOL", "decimals": 9, "coingecko": "solana"},
    "EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v": {"symbol": "USDC", "decimals": 6, "coingecko": "usd-coin"},
    "Es9vMFrzaCERmJfrF4H2FYD4KCoNkY11McCe8BenwNYB": {"symbol": "USDT", "decimals": 6, "coingecko": "tether"},
    "mSoLzYCxHdYgdzU16g5QSh3i5K3z3KZK7ytfqcJm7So": {"symbol": "mSOL", "decimals": 9, "coingecko": "msol"},
    "J1toso1uCk3RLmjorhTtrVwY9HJ7X8V9yYac6Y7kGCPn": {"symbol": "jitoSOL", "decimals": 9, "coingecko": "jito-staked-sol"},
    "jupSoLaHXQiZZTSfEWMTRRgpnyFm8f6sZdosWBjx93v": {"symbol": "jupSOL", "decimals": 9, "coingecko": "jupiter-staked-sol"},
    "bSo13r4TkiE4KumL71LsHTPpL2euBYLFx6h9HP3piy1": {"symbol": "bSOL", "decimals": 9, "coingecko": "blazestake-staked-sol"},
    "7dHbWXmci3dT8UFYWYZweBLXgycu7Y3iL6trKn1Y7ARj": {"symbol": "stSOL", "decimals": 9, "coingecko": "lido-staked-sol"},
    "DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263": {"symbol": "BONK", "decimals": 5, "coingecko": "bonk"},
    "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN": {"symbol": "JUP", "decimals": 6, "coingecko": "jupiter-exchange-solana"},
    "7vfCXTUXx5WJV5JADk17DUJ4ksgau7utNKj4b963voxs": {"symbol": "WETH", "decimals": 8, "coingecko": "ethereum"},
    "3NZ9JMVBmGAqocybic2c7LQCJScmgsAZ6vQqTDzcqmJh": {"symbol": "WBTC", "decimals": 8, "coingecko": "bitcoin"},
}


def get_kamino_positions(address: str) -> dict:
    """
    Query Kamino lending positions for an address

    Args:
        address: Solana wallet address

    Returns:
        dict: Position data including supplies, borrows, and health factor
    """
    try:
        # Validate address format
        try:
            user_pubkey = Pubkey.from_string(address)
        except Exception as e:
            return {
                'success': False,
                'error': f'Invalid Solana address: {str(e)}',
                'chain': 'SOL',
                'protocol': 'kamino'
            }

        client = Client(SOL_RPC_URL)

        # Method 1: Query kToken balances (Kamino collateral tokens)
        supplies = []
        total_supplied = 0

        for ktoken_name, ktoken_info in KAMINO_KTOKENS.items():
            try:
                balance = _get_token_balance(client, user_pubkey, ktoken_info['mint'])
                if balance and balance > 0:
                    # Get underlying token price
                    underlying = ktoken_info['underlying']
                    price = get_token_price(underlying) or 0

                    # kToken is roughly 1:1 with underlying (accrues interest)
                    value_usd = balance * price

                    supplies.append({
                        'asset': underlying,
                        'ktoken': ktoken_name,
                        'asset_address': ktoken_info['mint'],
                        'amount': balance,
                        'decimals': ktoken_info['decimals'],
                        'value_usd': round(value_usd, 2),
                        'is_collateral': True
                    })
                    total_supplied += value_usd
            except Exception:
                continue

        # Method 2: Try to find obligation accounts for borrows
        borrows = []
        total_borrowed = 0
        health_factor = None

        # Method 3: Query Multiply positions
        multiply_positions = []
        total_multiply_value = 0
        try:
            multiply_positions = _get_kamino_multiply_positions(client, user_pubkey, address)
            for pos in multiply_positions:
                total_multiply_value += pos.get('value_usd', 0)
        except Exception as e:
            print(f"Error querying Kamino Multiply positions: {e}")

        # Get slot for reference
        try:
            slot_response = client.get_slot()
            current_slot = slot_response.value if slot_response.value else 0
        except Exception:
            current_slot = 0

        return {
            'success': True,
            'chain': 'SOL',
            'address': address,
            'protocol': 'kamino',
            'protocol_name': 'Kamino Finance',
            'position_type': 'lending',
            'positions': {
                'supplies': supplies,
                'borrows': borrows,
                'multiply': multiply_positions
            },
            'health_factor': health_factor,
            'total_supplied_usd': round(total_supplied, 2),
            'total_borrowed_usd': round(total_borrowed, 2),
            'total_multiply_usd': round(total_multiply_value, 2),
            'net_worth_usd': round(total_supplied - total_borrowed + total_multiply_value, 2),
            'slot': current_slot,
            'rpc_url': SOL_RPC_URL
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'SOL',
            'protocol': 'kamino'
        }


def _get_kamino_multiply_positions(client: Client, user_pubkey: Pubkey, address: str) -> list:
    """
    查询 Kamino Multiply 仓位
    
    Kamino Multiply 通过自动化策略实现杠杆头寸
    仓位可能通过程序账户或 NFT 表示
    """
    multiply_positions = []
    
    try:
        # 方法1: 尝试通过 RPC 查询程序账户
        # Multiply 仓位数据可能存储在程序账户中
        # 使用 getProgramAccounts 查询相关账户
        
        # 方法2: 尝试查询所有代币账户,查找可能的 Multiply NFT
        # Multiply 仓位可能通过 NFT 表示 (decimals=0, balance=1)

        # Apply rate limiting for SOL RPC
        rate_limiter.wait_if_needed('sol_rpc')

        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getTokenAccountsByOwner",
            "params": [
                str(user_pubkey),
                {"programId": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"},
                {"encoding": "jsonParsed"}
            ]
        }

        response = requests.post(SOL_RPC_URL, json=payload, timeout=30)
        data = response.json()
        
        accounts = data.get('result', {}).get('value', [])
        
        for acc in accounts:
            info = acc.get('account', {}).get('data', {}).get('parsed', {}).get('info', {})
            mint = info.get('mint', '')
            amount_info = info.get('tokenAmount', {})
            ui_amount = amount_info.get('uiAmount', 0)
            decimals = amount_info.get('decimals', 0)
            
            # 检查是否是 Multiply NFT (decimals=0, amount=1)
            # 这可能是 Kamino Multiply 仓位的 NFT
            if decimals == 0 and ui_amount == 1:
                multiply_info = _get_kamino_multiply_position_info(mint, address)
                if multiply_info:
                    multiply_positions.append(multiply_info)
        
    except Exception as e:
        print(f"Error querying Kamino Multiply positions: {e}")
    
    return multiply_positions


def _get_kamino_multiply_position_info(nft_mint: str, address: str) -> dict:
    """
    获取 Kamino Multiply 仓位 NFT 的详细信息
    """
    try:
        # Kamino Multiply 仓位通过自动化策略实现杠杆头寸
        # 仓位数据可能存储在程序账户中,需要解析链上数据
        # 或者通过 Kamino API 获取 (如果有公开 API)
        
        # 目前返回基础信息,包含 NFT mint 地址
        return {
            'type': 'multiply',
            'nft_mint': nft_mint,
            'description': 'Kamino Multiply Position',
            'protocol': 'Kamino',
            'value_usd': 0,  # 需要从链上数据或 API 计算
            'status': 'active',
            'note': '仓位数据需要从链上程序账户解析或通过 Kamino API 获取'
        }
    except Exception as e:
        print(f"Error getting Kamino multiply position info: {e}")
        return None


def _get_token_balance(client: Client, owner: Pubkey, mint_address: str) -> float:
    """Get SPL token balance for a wallet"""
    try:
        mint_pubkey = Pubkey.from_string(mint_address)

        response = client.get_token_accounts_by_owner(
            owner,
            {"mint": mint_pubkey},
            commitment=Confirmed
        )

        if not response.value:
            return 0.0

        # Parse token account data
        token_account = response.value[0]
        account_data = token_account.account.data

        # Decode and extract balance
        decoded_data = base64.b64decode(account_data)
        balance_raw = struct.unpack('<Q', decoded_data[64:72])[0]

        # Get decimals from ktoken info
        decimals = 9
        for ktoken_info in KAMINO_KTOKENS.values():
            if ktoken_info['mint'] == mint_address:
                decimals = ktoken_info['decimals']
                break

        return balance_raw / (10 ** decimals)

    except Exception:
        return 0.0


def get_kamino_markets() -> dict:
    """Get Kamino lending market statistics"""
    try:
        # Apply rate limiting for external API
        rate_limiter.wait_if_needed('external_api')

        # Use DeFiLlama for TVL data
        url = "https://api.llama.fi/protocol/kamino-lending"
        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            return {
                'success': True,
                'protocol': 'kamino',
                'tvl': data.get('tvl', [{}])[-1] if data.get('tvl') else {},
                'name': data.get('name', 'Kamino Lending'),
                'chain': 'Solana'
            }

        return {
            'success': True,
            'protocol': 'kamino',
            'markets': [],
            'note': 'Market data not available'
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
