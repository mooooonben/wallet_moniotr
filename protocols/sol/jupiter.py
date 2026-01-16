
"""
Jupiter Protocol - Solana
Query jupSOL staking, JLP positions, and Multiply positions
"""
import requests
import struct
import base64
import json
from solana.rpc.api import Client
from solders.pubkey import Pubkey
from config import SOL_RPC_URL
from utils.price import get_token_price
from rate_limiter import rate_limiter

# Jupiter token addresses
JUPSOL_MINT = "jupSoLaHXQiZZTSfEWMTRRgpnyFm8f6sZdosWBjx93v"
JUP_MINT = "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN"
JLP_MINT = "27G8MtK7VtTcCHkpASjSDdkWWYfoqT6ggEuKidVJidD4"

# Jupiter Multiply Program
JUPITER_PERP_PROGRAM = "PERPHjGBqRHArX4DySjwM6UJHiR3sWAatqfdBS2verq"
JUPITER_LEND_PROGRAM = "jupr81YtYssSyPt8jbnGuiWon5f6x9TcDEFxYe3Bdzi"

# 利率账户 (存储累积借款利率)
# 这个账户存储了 debt_shares 到实际债务的转换比率
RATE_ACCOUNT = "9WoJAcLA7jcFRFTmLwYsGDJRg7FM8SL1bsqWEg9oyBXh"
BORROW_RATE_OFFSET = 86  # 累积借款利率在账户中的偏移


def get_jupiter_positions(address: str) -> dict:
    """
    Query Jupiter positions for an address
    Includes: jupSOL staking, JLP positions, Multiply positions
    """
    try:
        user_pubkey = Pubkey.from_string(address)
    except Exception as e:
        return {
            'success': False,
            'error': f'Invalid Solana address: {str(e)}',
            'chain': 'SOL',
            'protocol': 'jupiter'
        }

    positions = {
        'jupSOL': None,
        'JLP': None,
        'JUP': None,
        'multiply': [],
    }
    total_value_usd = 0
    debug_info = {}

    try:
        # 使用 RPC 直接查询所有代币账户
        token_balances = _get_all_token_balances(address)
        debug_info['token_count'] = len(token_balances)

        sol_price = get_token_price('SOL') or 180

        for token in token_balances:
            mint = token['mint']
            balance = token['balance']
            decimals = token['decimals']

            if balance <= 0:
                continue

            # jupSOL
            if mint == JUPSOL_MINT:
                jupsol_ratio = _get_jupsol_exchange_rate() or 1.05
                jupsol_value = balance * sol_price * jupsol_ratio
                positions['jupSOL'] = {
                    'balance': balance,
                    'value_usd': round(jupsol_value, 2),
                    'underlying': 'SOL',
                    'underlying_amount': round(balance * jupsol_ratio, 6),
                    'exchange_rate': jupsol_ratio,
                    'apy': 7.5,
                }
                total_value_usd += jupsol_value

            # JLP
            elif mint == JLP_MINT:
                jlp_price = _get_jlp_price() or 3.0
                jlp_value = balance * jlp_price
                positions['JLP'] = {
                    'balance': balance,
                    'value_usd': round(jlp_value, 2),
                    'description': 'Jupiter Perpetuals LP',
                    'apy': 25.0,
                }
                total_value_usd += jlp_value

            # JUP token
            elif mint == JUP_MINT:
                jup_price = get_token_price('JUP') or 0.8
                jup_value = balance * jup_price
                positions['JUP'] = {
                    'balance': balance,
                    'value_usd': round(jup_value, 2),
                }
                total_value_usd += jup_value

            # 检查是否是 Multiply NFT (decimals=0, amount=1)
            elif decimals == 0 and balance == 1:
                # 这可能是一个 Multiply 仓位 NFT
                multiply_info = _get_multiply_position_info(mint)
                if multiply_info:
                    positions['multiply'].append(multiply_info)
                    total_value_usd += multiply_info.get('net_value_usd', 0) or multiply_info.get('value_usd', 0)

        # Get current slot
        try:
            # Apply rate limiting for SOL RPC
            rate_limiter.wait_if_needed('sol_rpc')

            payload = {"jsonrpc": "2.0", "id": 1, "method": "getSlot"}
            response = requests.post(SOL_RPC_URL, json=payload, timeout=10)
            if response.status_code == 200:
                current_slot = response.json().get('result', 0)
            else:
                current_slot = 0
        except Exception:
            current_slot = 0

        return {
            'success': True,
            'chain': 'SOL',
            'address': address,
            'protocol': 'jupiter',
            'protocol_name': 'Jupiter',
            'position_type': 'staking',
            'positions': positions,
            'total_value_usd': round(total_value_usd, 2),
            'slot': current_slot,
            'rpc_url': SOL_RPC_URL,
            'debug': debug_info
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'SOL',
            'protocol': 'jupiter',
            'debug': debug_info
        }


def _get_all_token_balances(address: str) -> list:
    """使用 RPC 直接查询所有代币余额"""
    try:
        # Apply rate limiting for SOL RPC
        rate_limiter.wait_if_needed('sol_rpc')

        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getTokenAccountsByOwner",
            "params": [
                address,
                {"programId": "TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA"},
                {"encoding": "jsonParsed"}
            ]
        }

        response = requests.post(SOL_RPC_URL, json=payload, timeout=30)
        data = response.json()

        tokens = []
        accounts = data.get('result', {}).get('value', [])

        for acc in accounts:
            info = acc.get('account', {}).get('data', {}).get('parsed', {}).get('info', {})
            mint = info.get('mint', '')
            amount_info = info.get('tokenAmount', {})
            ui_amount = amount_info.get('uiAmount', 0)
            decimals = amount_info.get('decimals', 0)

            tokens.append({
                'mint': mint,
                'balance': ui_amount or 0,
                'decimals': decimals
            })

        return tokens

    except Exception as e:
        print(f"Error getting token balances: {e}")
        return []


def _get_multiply_position_info(nft_mint: str) -> dict:
    """
    获取 Multiply 仓位 NFT 的详细信息
    通过链上数据解析仓位信息
    
    数据结构 (仓位账户 71 bytes):
    - [0-7]   Discriminator
    - [8]     market_id (u8)
    - [9]     version (u8)
    - [10-11] position_id (u16)
    - [12-13] flag (u16)
    - [14-45] nft_mint (Pubkey, 32 bytes)
    - [46-53] debt_shares (u64, /1e9)
    - [55-62] collateral_amount (u64, /1e9)
    
    债务计算: debt = debt_shares × 累积借款利率 (从利率账户读取)
    """
    try:
        # 基础仓位信息
        multiply_info = {
            'type': 'multiply',
            'nft_mint': nft_mint,
            'description': 'Jupiter Multiply Position',
            'protocol': 'Jupiter',
            'status': 'active',
            'view_url': f'https://jup.ag/lend/multiply/4/nfts/{nft_mint}',
            'explorer_url': f'https://solscan.io/token/{nft_mint}',
        }
        
        # 初始化仓位数据字段
        multiply_info.update({
            'position_id': None,
            'market_id': None,
            'collateral_asset': 'JupSOL',
            'debt_asset': 'SOL',
            'collateral_amount': None,
            'debt_amount': None,
            'debt_shares': None,
            'borrow_rate': None,
            'collateral_value_usd': 0,
            'debt_value_usd': 0,
            'net_value_usd': 0,
            'multiplier': None,
            'max_multiplier': 16.65,
            'ltv': None,
            'liquidation_threshold': 95,
            'liquidation_penalty': 0.1,
            'health_factor': None,
            'supply_apy': None,
            'borrow_apy': None,
            'final_apy': None,
        })
        
        # 查找与NFT关联的仓位账户
        position_account = _find_position_account(nft_mint)
        
        if not position_account:
            # 尝试通过交易历史查找
            position_account = _find_position_account_via_tx(nft_mint)
        
        if position_account:
            # 解析仓位账户数据
            position_data = _parse_position_account(position_account)
            
            if position_data:
                multiply_info['position_id'] = position_data.get('position_id')
                multiply_info['market_id'] = position_data.get('market_id')
                multiply_info['collateral_amount'] = position_data.get('collateral_amount')
                multiply_info['debt_shares'] = position_data.get('debt_shares')
                multiply_info['position_account'] = position_account
                
                # 获取累积借款利率
                borrow_rate = _get_borrow_rate()
                multiply_info['borrow_rate'] = borrow_rate
                
                # 计算实际债务: debt = debt_shares × 累积借款利率
                debt_shares = position_data.get('debt_shares', 0)
                debt_amount = debt_shares * borrow_rate
                multiply_info['debt_amount'] = round(debt_amount, 6)
                
                collateral_amount = position_data.get('collateral_amount', 0)
                
                # 获取价格
                sol_price, jupsol_price = _get_sol_jupsol_prices()
                
                # 计算价值
                collateral_value_usd = collateral_amount * jupsol_price
                debt_value_usd = debt_amount * sol_price
                net_value_usd = collateral_value_usd - debt_value_usd
                
                multiply_info['collateral_value_usd'] = round(collateral_value_usd, 2)
                multiply_info['debt_value_usd'] = round(debt_value_usd, 2)
                multiply_info['net_value_usd'] = round(net_value_usd, 2)
                
                # 计算杠杆
                if net_value_usd > 0:
                    multiplier = collateral_value_usd / net_value_usd
                    multiply_info['multiplier'] = round(multiplier, 2)
                
                # 计算LTV
                if sol_price > 0 and jupsol_price > 0:
                    jupsol_sol_ratio = jupsol_price / sol_price
                    collateral_in_sol = collateral_amount * jupsol_sol_ratio
                    
                    if collateral_in_sol > 0:
                        ltv = (debt_amount / collateral_in_sol) * 100
                        multiply_info['ltv'] = round(ltv, 2)
                        
                        # 健康度
                        liquidation_threshold = 95
                        health_factor = ((liquidation_threshold - ltv) / liquidation_threshold) * 100 + 90
                        multiply_info['health_factor'] = round(health_factor, 2)

                multiply_info['description'] = f'Jupiter Multiply Position #{position_data.get("position_id")}'

                # 只有成功解析了仓位数据才返回
                return multiply_info
        else:
            # 未找到仓位账户，说明这不是 Jupiter Multiply NFT，返回 None
            return None
        
    except Exception as e:
        print(f"Error getting multiply position info: {e}")
        import traceback
        traceback.print_exc()
        return None


def _get_borrow_rate() -> float:
    """
    从利率账户读取累积借款利率

    利率账户: 9WoJAcLA7jcFRFTmLwYsGDJRg7FM8SL1bsqWEg9oyBXh
    偏移86: 累积借款利率 (u64, /1e18)
    """
    try:
        # Apply rate limiting for SOL RPC
        rate_limiter.wait_if_needed('sol_rpc')

        payload = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'getAccountInfo',
            'params': [RATE_ACCOUNT, {'encoding': 'base64'}]
        }

        response = requests.post(SOL_RPC_URL, json=payload, timeout=30)
        if response.status_code != 200:
            return 5.567  # 默认值
        
        data = response.json()
        account_info = data.get('result', {}).get('value')
        
        if not account_info:
            return 5.567
        
        account_data = account_info.get('data', [])
        if not isinstance(account_data, list) or len(account_data) == 0:
            return 5.567
        
        data_bytes = base64.b64decode(account_data[0])
        
        if len(data_bytes) < BORROW_RATE_OFFSET + 8:
            return 5.567
        
        # 读取累积借款利率 (偏移86, u64, 精度1e18)
        rate_raw = struct.unpack('<Q', data_bytes[BORROW_RATE_OFFSET:BORROW_RATE_OFFSET+8])[0]
        rate = rate_raw / 1e18
        
        return rate
        
    except Exception as e:
        print(f"Error getting borrow rate: {e}")
        return 5.567  # 默认值


def _find_position_account(nft_mint: str) -> str:
    """
    通过NFT mint地址查找仓位账户
    """
    try:
        # Apply rate limiting for SOL RPC
        rate_limiter.wait_if_needed('sol_rpc')

        payload = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "getProgramAccounts",
            "params": [
                JUPITER_LEND_PROGRAM,
                {
                    "encoding": "base64",
                    "filters": [
                        {"dataSize": 71},
                        {
                            "memcmp": {
                                "offset": 14,
                                "bytes": nft_mint
                            }
                        }
                    ]
                }
            ]
        }

        response = requests.post(SOL_RPC_URL, json=payload, timeout=30)
        if response.status_code == 200:
            data = response.json()
            accounts = data.get('result', [])
            if accounts:
                return accounts[0].get('pubkey')
        
        return None
    except Exception as e:
        print(f"Error finding position account: {e}")
        return None


def _find_position_account_via_tx(nft_mint: str) -> str:
    """
    通过交易历史查找仓位账户
    """
    try:
        # Apply rate limiting for SOL RPC
        rate_limiter.wait_if_needed('sol_rpc')

        # 获取NFT的交易历史
        payload = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'getSignaturesForAddress',
            'params': [nft_mint, {'limit': 5}]
        }

        response = requests.post(SOL_RPC_URL, json=payload, timeout=30)
        if response.status_code != 200:
            return None
            
        data = response.json()
        signatures = data.get('result', [])
        
        if not signatures:
            return None
        
        # 获取第一笔交易的详细信息
        sig = signatures[0].get('signature')

        # Apply rate limiting for SOL RPC
        rate_limiter.wait_if_needed('sol_rpc')

        payload = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'getTransaction',
            'params': [sig, {'encoding': 'jsonParsed', 'maxSupportedTransactionVersion': 0}]
        }

        response = requests.post(SOL_RPC_URL, json=payload, timeout=30)
        if response.status_code != 200:
            return None
            
        data = response.json()
        tx = data.get('result', {})
        
        if not tx:
            return None
        
        account_keys = tx.get('transaction', {}).get('message', {}).get('accountKeys', [])
        
        # 查找Jupiter程序的账户
        for acc in account_keys:
            pubkey = acc.get('pubkey', acc) if isinstance(acc, dict) else acc
            
            try:
                # Apply rate limiting for SOL RPC
                rate_limiter.wait_if_needed('sol_rpc')

                payload = {
                    'jsonrpc': '2.0',
                    'id': 1,
                    'method': 'getAccountInfo',
                    'params': [pubkey, {'encoding': 'base64'}]
                }

                response = requests.post(SOL_RPC_URL, json=payload, timeout=10)
                if response.status_code == 200:
                    data = response.json()
                    account_info = data.get('result', {}).get('value')
                    if account_info:
                        owner = account_info.get('owner', '')
                        space = account_info.get('space', 0)
                        
                        # 查找71字节的Jupiter程序账户
                        if owner == JUPITER_LEND_PROGRAM and space == 71:
                            return pubkey
            except:
                continue
        
        return None
    except Exception as e:
        print(f"Error finding position account via tx: {e}")
        return None


def _parse_position_account(account_pubkey: str) -> dict:
    """
    解析仓位账户数据

    数据结构 (71 bytes):
    - [0-7]   Discriminator
    - [8]     market_id (u8)
    - [9]     version (u8)
    - [10-11] position_id (u16)
    - [12-13] flag (u16)
    - [14-45] nft_mint (Pubkey, 32 bytes)
    - [46-53] debt_shares (u64, /1e9)
    - [55-62] collateral_amount (u64, /1e9)
    """
    try:
        # Apply rate limiting for SOL RPC
        rate_limiter.wait_if_needed('sol_rpc')

        payload = {
            'jsonrpc': '2.0',
            'id': 1,
            'method': 'getAccountInfo',
            'params': [account_pubkey, {'encoding': 'base64'}]
        }

        response = requests.post(SOL_RPC_URL, json=payload, timeout=30)
        if response.status_code != 200:
            return None
            
        data = response.json()
        account_info = data.get('result', {}).get('value')
        
        if not account_info:
            return None
        
        account_data = account_info.get('data', [])
        if not isinstance(account_data, list) or len(account_data) == 0:
            return None
        
        data_bytes = base64.b64decode(account_data[0])
        
        if len(data_bytes) < 71:
            return None
        
        # 解析数据
        result = {}
        
        result['discriminator'] = data_bytes[:8].hex()
        result['market_id'] = data_bytes[8]
        result['version'] = data_bytes[9]
        result['position_id'] = struct.unpack('<H', data_bytes[10:12])[0]
        result['flag'] = struct.unpack('<H', data_bytes[12:14])[0]
        
        nft_mint_bytes = data_bytes[14:46]
        result['nft_mint'] = str(Pubkey(nft_mint_bytes))
        
        # debt_shares (偏移46-53)
        debt_shares_raw = struct.unpack('<Q', data_bytes[46:54])[0]
        result['debt_shares'] = debt_shares_raw / 1e9
        
        # collateral_amount (偏移55-62)
        collateral_raw = struct.unpack('<Q', data_bytes[55:63])[0]
        result['collateral_amount'] = collateral_raw / 1e9
        
        return result
        
    except Exception as e:
        print(f"Error parsing position account: {e}")
        return None


def _get_jupsol_exchange_rate() -> float:
    """Get jupSOL to SOL exchange rate"""
    try:
        # Apply rate limiting for Jupiter API
        rate_limiter.wait_if_needed('jupiter_api')

        url = "https://stake.jup.ag/api/stats"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return float(data.get('exchangeRate', 1.16))
        return 1.16
    except Exception:
        return 1.16


def _get_sol_jupsol_prices() -> tuple:
    """
    获取SOL和jupSOL的USD价格
    返回: (sol_price, jupsol_price)
    """
    try:
        # Apply rate limiting for CoinGecko API
        rate_limiter.wait_if_needed('coingecko_api')

        response = requests.get(
            'https://api.coingecko.com/api/v3/simple/price?ids=jupiter-staked-sol,solana&vs_currencies=usd',
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            sol_price = data.get('solana', {}).get('usd', 145)
            jupsol_price = data.get('jupiter-staked-sol', {}).get('usd', 169)
            return (sol_price, jupsol_price)
    except Exception:
        pass
    
    # 备用方案
    sol_price = get_token_price('SOL') or 145
    jupsol_ratio = _get_jupsol_exchange_rate() or 1.16
    jupsol_price = sol_price * jupsol_ratio
    
    return (sol_price, jupsol_price)


def _get_jlp_price() -> float:
    """Get JLP token price in USD"""
    try:
        # 方法1: 使用 CoinGecko API
        rate_limiter.wait_if_needed('coingecko_api')

        url = "https://api.coingecko.com/api/v3/simple/price?ids=jupiter-perpetuals-liquidity-provider-token&vs_currencies=usd"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            if 'jupiter-perpetuals-liquidity-provider-token' in data:
                price = data['jupiter-perpetuals-liquidity-provider-token'].get('usd')
                if price:
                    return float(price)

        # 方法2: 使用 Jupiter Price API v2 (备用)
        rate_limiter.wait_if_needed('jupiter_api')

        url = "https://api.jup.ag/price/v2?ids=27G8MtK7VtTcCHkpASjSDdkWWYfoqT6ggEuKidVJidD4"
        response = requests.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            jlp_data = data.get('data', {}).get('27G8MtK7VtTcCHkpASjSDdkWWYfoqT6ggEuKidVJidD4')
            if jlp_data and 'price' in jlp_data:
                return float(jlp_data['price'])

        return 4.9  # 更新的默认值
    except Exception:
        return 4.9  # 更新的默认值


def get_jupiter_stats() -> dict:
    """Get Jupiter protocol statistics"""
    try:
        stats = {}

        # jupSOL stats
        try:
            # Apply rate limiting for Jupiter API
            rate_limiter.wait_if_needed('jupiter_api')

            url = "https://stake.jup.ag/api/stats"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                stats['jupSOL'] = {
                    'tvl': data.get('tvl', 0),
                    'apy': data.get('apy', 7.5),
                    'exchange_rate': data.get('exchangeRate', 1.05),
                    'total_staked': data.get('totalStaked', 0),
                }
        except Exception:
            pass

        # Perpetuals/JLP stats
        try:
            # Apply rate limiting for Jupiter API
            rate_limiter.wait_if_needed('jupiter_api')

            url = "https://perps-api.jup.ag/v1/pool-info"
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                stats['JLP'] = {
                    'pool_value': data.get('poolValue', 0),
                    'jlp_supply': data.get('jlpSupply', 0),
                    'jlp_price': data.get('jlpPrice', 0),
                }
        except Exception:
            pass

        return {
            'success': True,
            'protocol': 'jupiter',
            'stats': stats
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
