"""
Solana (SOL) 链余额查询
"""
from solana.rpc.api import Client
from solders.pubkey import Pubkey
from solana.rpc.commitment import Confirmed
from config import SOL_RPC_URL
from tokens_config import get_token_info
from rate_limiter import rate_limiter


def get_sol_balance(address: str) -> dict:
    """
    查询 Solana 地址余额

    Args:
        address: Solana 地址

    Returns:
        dict: 包含余额信息的字典
    """
    try:
        # 应用频率限制
        rate_limiter.wait_if_needed('sol_rpc')

        # 连接到 Solana 节点
        client = Client(SOL_RPC_URL)

        # 验证并转换地址
        try:
            pubkey = Pubkey.from_string(address)
        except Exception as e:
            return {
                'success': False,
                'error': f'无效的 Solana 地址格式: {str(e)}',
                'chain': 'SOL'
            }

        # 获取余额（单位：lamports）
        response = client.get_balance(pubkey)

        if response.value is None:
            return {
                'success': False,
                'error': '无法获取余额信息',
                'chain': 'SOL'
            }

        balance_lamports = response.value

        # 转换为 SOL (1 SOL = 10^9 lamports)
        balance_sol = balance_lamports / 1_000_000_000

        # 获取当前 slot (类似区块高度)
        slot_response = client.get_slot()
        current_slot = slot_response.value if slot_response.value else 0

        return {
            'success': True,
            'chain': 'SOL',
            'address': address,
            'balance': balance_sol,
            'balance_raw': str(balance_lamports),
            'unit': 'SOL',
            'slot': current_slot,
            'rpc_url': SOL_RPC_URL
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'SOL'
        }


def get_spl_token_balance(address: str, token_symbol: str = None, mint_address: str = None) -> dict:
    """
    查询 SPL 代币余额

    Args:
        address: 钱包地址
        token_symbol: 代币符号（如 USDC, JUP 等），与 mint_address 二选一
        mint_address: 代币 Mint 地址，与 token_symbol 二选一

    Returns:
        dict: 包含余额信息的字典
    """
    try:
        # 应用频率限制
        rate_limiter.wait_if_needed('sol_rpc')

        # 连接到 Solana 节点
        client = Client(SOL_RPC_URL)

        # 验证并转换钱包地址
        try:
            owner_pubkey = Pubkey.from_string(address)
        except Exception as e:
            return {
                'success': False,
                'error': f'无效的 Solana 地址格式: {str(e)}',
                'chain': 'SOL'
            }

        # 获取代币信息
        token_info = None
        if token_symbol:
            token_info = get_token_info('SOL', token_symbol.upper())
            if not token_info:
                return {
                    'success': False,
                    'error': f'不支持的代币: {token_symbol}',
                    'chain': 'SOL'
                }

            # 如果是原生代币，调用原生余额查询
            if token_info.get('type') == 'native':
                return get_sol_balance(address)

            mint_address = token_info['mint']

        if not mint_address:
            return {
                'success': False,
                'error': '必须提供 token_symbol 或 mint_address',
                'chain': 'SOL'
            }

        # 验证并转换 Mint 地址
        try:
            mint_pubkey = Pubkey.from_string(mint_address)
        except Exception as e:
            return {
                'success': False,
                'error': f'无效的 Mint 地址格式: {str(e)}',
                'chain': 'SOL'
            }

        # 获取代币账户余额
        try:
            response = client.get_token_accounts_by_owner(
                owner_pubkey,
                {"mint": mint_pubkey},
                commitment=Confirmed
            )

            if not response.value:
                # 没有找到代币账户，余额为 0
                decimals = token_info['decimals'] if token_info else 9
                symbol = token_info['symbol'] if token_info else 'Unknown'

                return {
                    'success': True,
                    'chain': 'SOL',
                    'token_type': 'SPL',
                    'token_symbol': symbol,
                    'mint_address': mint_address,
                    'decimals': decimals,
                    'address': address,
                    'balance': 0.0,
                    'balance_raw': '0',
                    'unit': symbol,
                    'rpc_url': SOL_RPC_URL,
                    'note': '未找到代币账户'
                }

            # 获取第一个代币账户的余额
            token_account = response.value[0]
            account_data = token_account.account.data

            # 解析账户数据
            import base64
            import struct

            # SPL Token 账户数据结构：前 64 字节是 mint 和 owner，65-72 字节是金额
            decoded_data = base64.b64decode(account_data)
            balance_raw = struct.unpack('<Q', decoded_data[64:72])[0]

            # 获取代币信息
            if token_info:
                decimals = token_info['decimals']
                symbol = token_info['symbol']
                name = token_info['name']
            else:
                # 尝试从链上获取代币信息（需要额外的 RPC 调用）
                decimals = 9  # 默认值
                symbol = 'Unknown'
                name = 'Unknown Token'

            # 转换为可读格式
            balance = balance_raw / (10 ** decimals)

            # 获取当前 slot
            slot_response = client.get_slot()
            current_slot = slot_response.value if slot_response.value else 0

            return {
                'success': True,
                'chain': 'SOL',
                'token_type': 'SPL',
                'token_name': name,
                'token_symbol': symbol,
                'mint_address': mint_address,
                'decimals': decimals,
                'address': address,
                'balance': float(balance),
                'balance_raw': str(balance_raw),
                'unit': symbol,
                'slot': current_slot,
                'rpc_url': SOL_RPC_URL
            }

        except Exception as e:
            return {
                'success': False,
                'error': f'查询代币账户失败: {str(e)}',
                'chain': 'SOL'
            }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'SOL'
        }
