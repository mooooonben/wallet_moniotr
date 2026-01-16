"""
Aptos (APT) 链余额查询
"""
import requests
from config import APT_RPC_URL
from tokens_config import get_token_info


def get_apt_balance(address: str) -> dict:
    """
    查询 Aptos 地址余额

    Args:
        address: Aptos 地址

    Returns:
        dict: 包含余额信息的字典
    """
    try:
        # 标准化地址格式（Aptos 地址需要 0x 前缀）
        if not address.startswith('0x'):
            address = f'0x{address}'

        # 验证地址长度（应该是 66 个字符: 0x + 64 位十六进制）
        if len(address) < 3:
            return {
                'success': False,
                'error': '无效的 Aptos 地址格式',
                'chain': 'APT'
            }

        # 补齐地址到 66 位（如果不足）
        if len(address) < 66:
            address = '0x' + address[2:].zfill(64)

        # 构建 API 请求 URL
        url = f"{APT_RPC_URL}/accounts/{address}/resource/0x1::coin::CoinStore<0x1::aptos_coin::AptosCoin>"

        # 发送请求
        response = requests.get(url, timeout=10)

        if response.status_code == 404:
            # 账户不存在或余额为 0
            return {
                'success': True,
                'chain': 'APT',
                'address': address,
                'balance': 0.0,
                'balance_raw': '0',
                'unit': 'APT',
                'rpc_url': APT_RPC_URL,
                'note': '账户不存在或未激活'
            }

        if response.status_code != 200:
            return {
                'success': False,
                'error': f'API 请求失败: {response.status_code}',
                'chain': 'APT'
            }

        data = response.json()

        # 提取余额信息
        balance_octas = int(data['data']['coin']['value'])

        # 转换为 APT (1 APT = 10^8 octas)
        balance_apt = balance_octas / 100_000_000

        # 获取区块信息
        ledger_url = f"{APT_RPC_URL}/"
        ledger_response = requests.get(ledger_url, timeout=10)
        block_height = 0
        if ledger_response.status_code == 200:
            ledger_data = ledger_response.json()
            block_height = int(ledger_data.get('block_height', 0))

        return {
            'success': True,
            'chain': 'APT',
            'address': address,
            'balance': balance_apt,
            'balance_raw': str(balance_octas),
            'unit': 'APT',
            'block_height': block_height,
            'rpc_url': APT_RPC_URL
        }

    except requests.exceptions.RequestException as e:
        return {
            'success': False,
            'error': f'网络请求错误: {str(e)}',
            'chain': 'APT'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'APT'
        }


def get_aptos_coin_balance(address: str, token_symbol: str = None, type_tag: str = None) -> dict:
    """
    查询 Aptos Coin 资源余额

    Args:
        address: 钱包地址
        token_symbol: 代币符号（如 USDC, USDT 等），与 type_tag 二选一
        type_tag: Coin 类型标签（如 0x1::aptos_coin::AptosCoin），与 token_symbol 二选一

    Returns:
        dict: 包含余额信息的字典
    """
    try:
        # 标准化地址格式
        if not address.startswith('0x'):
            address = f'0x{address}'

        if len(address) < 3:
            return {
                'success': False,
                'error': '无效的 Aptos 地址格式',
                'chain': 'APT'
            }

        # 补齐地址到 66 位
        if len(address) < 66:
            address = '0x' + address[2:].zfill(64)

        # 获取代币信息
        token_info = None
        if token_symbol:
            token_info = get_token_info('APT', token_symbol.upper())
            if not token_info:
                return {
                    'success': False,
                    'error': f'不支持的代币: {token_symbol}',
                    'chain': 'APT'
                }

            # 如果是原生代币，调用原生余额查询
            if token_info.get('type') == 'native':
                return get_apt_balance(address)

            type_tag = token_info['type_tag']

        if not type_tag:
            return {
                'success': False,
                'error': '必须提供 token_symbol 或 type_tag',
                'chain': 'APT'
            }

        # 构建 API 请求 URL
        url = f"{APT_RPC_URL}/accounts/{address}/resource/0x1::coin::CoinStore<{type_tag}>"

        # 发送请求
        response = requests.get(url, timeout=10)

        if response.status_code == 404:
            # 账户不存在或余额为 0
            decimals = token_info['decimals'] if token_info else 8
            symbol = token_info['symbol'] if token_info else 'Unknown'

            return {
                'success': True,
                'chain': 'APT',
                'token_type': 'Coin',
                'token_symbol': symbol,
                'type_tag': type_tag,
                'decimals': decimals,
                'address': address,
                'balance': 0.0,
                'balance_raw': '0',
                'unit': symbol,
                'rpc_url': APT_RPC_URL,
                'note': '账户不存在或未激活'
            }

        if response.status_code != 200:
            return {
                'success': False,
                'error': f'API 请求失败: {response.status_code}',
                'chain': 'APT'
            }

        data = response.json()

        # 提取余额信息
        balance_raw = int(data['data']['coin']['value'])

        # 获取代币信息
        if token_info:
            decimals = token_info['decimals']
            symbol = token_info['symbol']
            name = token_info['name']
        else:
            # 使用默认值
            decimals = 8
            symbol = 'Unknown'
            name = 'Unknown Coin'

        # 转换为可读格式
        balance = balance_raw / (10 ** decimals)

        # 获取区块信息
        ledger_url = f"{APT_RPC_URL}/"
        ledger_response = requests.get(ledger_url, timeout=10)
        block_height = 0
        if ledger_response.status_code == 200:
            ledger_data = ledger_response.json()
            block_height = int(ledger_data.get('block_height', 0))

        return {
            'success': True,
            'chain': 'APT',
            'token_type': 'Coin',
            'token_name': name,
            'token_symbol': symbol,
            'type_tag': type_tag,
            'decimals': decimals,
            'address': address,
            'balance': float(balance),
            'balance_raw': str(balance_raw),
            'unit': symbol,
            'block_height': block_height,
            'rpc_url': APT_RPC_URL
        }

    except requests.exceptions.RequestException as e:
        return {
            'success': False,
            'error': f'网络请求错误: {str(e)}',
            'chain': 'APT'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'APT'
        }
