"""
以太坊 (Ethereum) 链余额查询
"""
from web3 import Web3
from config import ETH_RPC_URL
from tokens_config import get_token_info
from rate_limiter import rate_limiter

# ERC-20 标准 ABI（只包含 balanceOf 和 decimals 方法）
ERC20_ABI = [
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
        "name": "name",
        "outputs": [{"name": "", "type": "string"}],
        "type": "function"
    }
]


def get_eth_balance(address: str) -> dict:
    """
    查询以太坊地址余额

    Args:
        address: 以太坊地址

    Returns:
        dict: 包含余额信息的字典
    """
    try:
        # 应用频率限制
        rate_limiter.wait_if_needed('eth_rpc')

        # 连接到以太坊节点
        w3 = Web3(Web3.HTTPProvider(ETH_RPC_URL))

        # 验证连接
        if not w3.is_connected():
            return {
                'success': False,
                'error': '无法连接到以太坊节点',
                'chain': 'ETH'
            }

        # 验证地址格式
        if not w3.is_address(address):
            return {
                'success': False,
                'error': '无效的以太坊地址格式',
                'chain': 'ETH'
            }

        # 转换为校验和地址
        checksum_address = w3.to_checksum_address(address)

        # 获取余额（单位：Wei）
        balance_wei = w3.eth.get_balance(checksum_address)

        # 转换为 ETH
        balance_eth = w3.from_wei(balance_wei, 'ether')

        # 获取当前区块高度
        block_number = w3.eth.block_number

        return {
            'success': True,
            'chain': 'ETH',
            'address': checksum_address,
            'balance': float(balance_eth),
            'balance_raw': str(balance_wei),
            'unit': 'ETH',
            'block_height': block_number,
            'rpc_url': ETH_RPC_URL
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'ETH'
        }


def get_erc20_balance(address: str, token_symbol: str = None, token_address: str = None) -> dict:
    """
    查询 ERC-20 代币余额

    Args:
        address: 钱包地址
        token_symbol: 代币符号（如 USDT, AAVE 等），与 token_address 二选一
        token_address: 代币合约地址，与 token_symbol 二选一

    Returns:
        dict: 包含余额信息的字典
    """
    try:
        # 应用频率限制
        rate_limiter.wait_if_needed('eth_rpc')

        # 连接到以太坊节点
        w3 = Web3(Web3.HTTPProvider(ETH_RPC_URL))

        # 验证连接
        if not w3.is_connected():
            return {
                'success': False,
                'error': '无法连接到以太坊节点',
                'chain': 'ETH'
            }

        # 验证钱包地址格式
        if not w3.is_address(address):
            return {
                'success': False,
                'error': '无效的以太坊地址格式',
                'chain': 'ETH'
            }

        checksum_address = w3.to_checksum_address(address)

        # 获取代币信息
        token_info = None
        if token_symbol:
            token_info = get_token_info('ETH', token_symbol.upper())
            if not token_info:
                return {
                    'success': False,
                    'error': f'不支持的代币: {token_symbol}',
                    'chain': 'ETH'
                }

            # 如果是原生代币，调用原生余额查询
            if token_info.get('type') == 'native':
                return get_eth_balance(address)

            token_address = token_info['address']

        if not token_address:
            return {
                'success': False,
                'error': '必须提供 token_symbol 或 token_address',
                'chain': 'ETH'
            }

        # 验证代币合约地址
        if not w3.is_address(token_address):
            return {
                'success': False,
                'error': '无效的代币合约地址',
                'chain': 'ETH'
            }

        checksum_token_address = w3.to_checksum_address(token_address)

        # 创建合约实例
        contract = w3.eth.contract(address=checksum_token_address, abi=ERC20_ABI)

        # 获取代币信息
        try:
            decimals = contract.functions.decimals().call()
            symbol = contract.functions.symbol().call()
            name = contract.functions.name().call()
        except Exception as e:
            # 如果无法获取代币信息，使用配置中的信息或默认值
            if token_info:
                decimals = token_info['decimals']
                symbol = token_info['symbol']
                name = token_info['name']
            else:
                return {
                    'success': False,
                    'error': f'无法读取代币合约信息: {str(e)}',
                    'chain': 'ETH'
                }

        # 获取余额
        balance_raw = contract.functions.balanceOf(checksum_address).call()

        # 转换为可读格式
        balance = balance_raw / (10 ** decimals)

        # 获取当前区块高度
        block_number = w3.eth.block_number

        return {
            'success': True,
            'chain': 'ETH',
            'token_type': 'ERC-20',
            'token_name': name,
            'token_symbol': symbol,
            'token_address': checksum_token_address,
            'decimals': decimals,
            'address': checksum_address,
            'balance': float(balance),
            'balance_raw': str(balance_raw),
            'unit': symbol,
            'block_height': block_number,
            'rpc_url': ETH_RPC_URL
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'ETH'
        }
