"""
Cosmos 生态链余额查询
支持 Osmosis, dYdX 等 Cosmos SDK 链
"""
import time
import requests
from utils.price import get_token_price
from tokens_config import COSMOS_TOKENS
from rate_limiter import rate_limiter


# Cosmos 链 LCD 端点配置
COSMOS_LCD_ENDPOINTS = {
    'osmosis': 'https://lcd.osmosis.zone',
    'dydx': 'https://dydx-lcd.publicnode.com',
    'cosmos': 'https://cosmos-rest.publicnode.com',
    'injective': 'https://lcd.injective.network',
    'sei': 'https://sei-rest.publicnode.com',
    'neutron': 'https://rest.neutron.quokkastake.io',
    'celestia': 'https://celestia-rest.publicnode.com',
    'stride': 'https://stride-api.polkachu.com',
    'kujira': 'https://kujira-api.polkachu.com',
    'akash': 'https://akash-rest.publicnode.com',
    'stargaze': 'https://stargaze-api.polkachu.com',
    'juno': 'https://juno-api.polkachu.com',
    'atomone': 'https://atomone-api.polkachu.com',
}

# 地址前缀到网络的映射
ADDRESS_PREFIX_MAP = {
    'osmo1': 'osmosis',
    'dydx1': 'dydx',
    'cosmos1': 'cosmos',
    'inj1': 'injective',
    'sei1': 'sei',
    'neutron1': 'neutron',
    'celestia1': 'celestia',
    'stride1': 'stride',
    'kujira1': 'kujira',
    'akash1': 'akash',
    'stars1': 'stargaze',
    'juno1': 'juno',
    'atone1': 'atomone',
}

# 扩展的 IBC Denom 映射表 (Osmosis 上的 IBC 资产)
IBC_DENOM_MAP = {}
for symbol, config in COSMOS_TOKENS.items():
    if 'ibc_denom' in config:
        IBC_DENOM_MAP[config['ibc_denom']] = symbol

# 额外的 IBC denom 映射 (未在 tokens_config 中的常见资产)
EXTRA_IBC_DENOMS = {
    # INJ on Osmosis
    'ibc/64BA6E31FE887D66C6F8F31C7B1A80C7CA179239677B4088BB55F5EA07DBE273': {
        'symbol': 'INJ',
        'name': 'Injective',
        'decimals': 18,
        'coingecko_id': 'injective-protocol'
    },
    # USDC.axl (Axelar USDC) on Osmosis
    'ibc/D189335C6E4A68B513C10AB227BF1C1D38C746766278BA3EEB4FB14124F1D858': {
        'symbol': 'USDC.axl',
        'name': 'Axelar USDC',
        'decimals': 6,
        'coingecko_id': 'usd-coin'
    },
    # WBTC.axl on Osmosis
    'ibc/D1542AA8762DB13087D8364F3EA6509FD6F009A34F00426AF9E4F9FA85CBBF1F': {
        'symbol': 'WBTC.axl',
        'name': 'Axelar Wrapped BTC',
        'decimals': 8,
        'coingecko_id': 'wrapped-bitcoin'
    },
    # WETH.axl on Osmosis
    'ibc/EA1D43981D5C9A1C4AAEA9C23BB1D4FA126BA9BC7020A25E0AE4AA841EA25DC5': {
        'symbol': 'WETH.axl',
        'name': 'Axelar Wrapped ETH',
        'decimals': 18,
        'coingecko_id': 'ethereum'
    },
    # stATOM on Osmosis
    'ibc/C140AFD542AE77BD7DCC83F13FDD8C5E5BB8C4929785E6EC2F4C636F98F17901': {
        'symbol': 'stATOM',
        'name': 'Stride Staked ATOM',
        'decimals': 6,
        'coingecko_id': 'stride-staked-atom'
    },
    # stOSMO on Osmosis
    'ibc/D176154B0C63D1F9C6DCFB4F70349EBF2E2B5A87A05902F57A6AE92B863E9AEC': {
        'symbol': 'stOSMO',
        'name': 'Stride Staked OSMO',
        'decimals': 6,
        'coingecko_id': 'stride-staked-osmo'
    },
    # NTRN on Osmosis
    'ibc/126DA09104B71B164883842B769C0E9EC1486C0887D27A9999E395C2C8FB5682': {
        'symbol': 'NTRN',
        'name': 'Neutron',
        'decimals': 6,
        'coingecko_id': 'neutron-3'
    },
    # STARS on Osmosis
    'ibc/987C17B11ABC2B20019178ACE62929FE9840202CE79498E29FE8E5CB02B7C0A4': {
        'symbol': 'STARS',
        'name': 'Stargaze',
        'decimals': 6,
        'coingecko_id': 'stargaze'
    },
    # JUNO on Osmosis
    'ibc/46B44899322F3CD854D2D46DEEF881958467CDD4B3B10086DA49296BBED94BED': {
        'symbol': 'JUNO',
        'name': 'Juno',
        'decimals': 6,
        'coingecko_id': 'juno-network'
    },
    # AKT on Osmosis
    'ibc/1480B8FD20AD5FCAE81EA87584D269547DD4D436843C1D20F15E00EB64743EF4': {
        'symbol': 'AKT',
        'name': 'Akash Network',
        'decimals': 6,
        'coingecko_id': 'akash-network'
    },
    # stDYDX (Stride Staked DYDX) on Osmosis
    'ibc/980E82A9F8E7CA8CD480F4577E73682A6D3855A267D1831485D7EBEF0E7A6C2C': {
        'symbol': 'stDYDX',
        'name': 'Stride Staked DYDX',
        'decimals': 18,
        'coingecko_id': 'stride-staked-dydx'
    },
    # USDC (Noble) on Osmosis
    'ibc/498A0751C798A0D9A389AA3691123DADA57DAA4FE165D5C75894505B876BA6E4': {
        'symbol': 'USDC',
        'name': 'Noble USDC',
        'decimals': 6,
        'coingecko_id': 'usd-coin'
    },
    # PICA on Osmosis
    'ibc/56D7C03B8F6A07AD322EEE1BEF3AE996E09D1C1E34C27CF37E0D4A0AC5972516': {
        'symbol': 'PICA',
        'name': 'Picasso',
        'decimals': 12,
        'coingecko_id': 'picasso'
    },
    # KUJI on Osmosis
    'ibc/BB6BCDB515050BAE97516111873CCD7BCF1FD0CCB723CC12F3C4F704D6C646CE': {
        'symbol': 'KUJI',
        'name': 'Kujira',
        'decimals': 6,
        'coingecko_id': 'kujira'
    },
}


# dYdX 原生 denom 配置
DYDX_DENOMS = {
    'adydx': {
        'symbol': 'DYDX',
        'name': 'dYdX',
        'decimals': 18,
        'coingecko_id': 'dydx-chain'
    },
    'ibc/8E27BA2D5493AF5636760E354E46004562C46AB7EC0CC4C1CA14E9E20E2545B5': {
        'symbol': 'USDC',
        'name': 'Noble USDC',
        'decimals': 6,
        'coingecko_id': 'usd-coin'
    }
}


def get_osmosis_balance(address: str) -> dict:
    """
    查询 Osmosis 地址余额

    Args:
        address: Osmosis 地址 (osmo1...)

    Returns:
        dict: 余额信息
    """
    return get_cosmos_balance(address, 'osmosis')


def get_dydx_balance(address: str) -> dict:
    """
    查询 dYdX 地址余额

    Args:
        address: dYdX 地址 (dydx1...)

    Returns:
        dict: 余额信息
    """
    return get_cosmos_balance(address, 'dydx')


# 价格缓存
_price_cache = {}
_PRICE_CACHE_TTL = 60  # 缓存60秒


def _batch_get_prices(coingecko_ids: list) -> dict:
    """
    批量获取代币价格（单次 API 请求，带缓存）

    Args:
        coingecko_ids: CoinGecko ID 列表

    Returns:
        dict: {coingecko_id: price} 映射
    """
    if not coingecko_ids:
        return {}

    current_time = time.time()
    prices = {}
    ids_to_fetch = []

    # 检查缓存
    for cg_id in coingecko_ids:
        cache_key = f"{cg_id}_usd"
        if cache_key in _price_cache:
            cached = _price_cache[cache_key]
            if current_time - cached['timestamp'] < _PRICE_CACHE_TTL:
                prices[cg_id] = cached['price']
                continue
        ids_to_fetch.append(cg_id)

    # 如果所有价格都在缓存中，直接返回
    if not ids_to_fetch:
        return prices

    try:
        rate_limiter.wait_if_needed('coingecko_api')

        ids_str = ','.join(ids_to_fetch)
        url = f"https://api.coingecko.com/api/v3/simple/price?ids={ids_str}&vs_currencies=usd"

        # 尝试最多3次
        for attempt in range(3):
            response = requests.get(url, timeout=15)

            if response.status_code == 429:
                if attempt < 2:
                    time.sleep(2)  # 等待2秒后重试
                    continue
                print("CoinGecko API rate limited, prices will be 0")
                return prices  # 返回已缓存的价格
            break

        if response.status_code != 200:
            print(f"CoinGecko API error: {response.status_code}")
            return prices

        data = response.json()
        for cg_id in ids_to_fetch:
            if cg_id in data and 'usd' in data[cg_id]:
                price = data[cg_id]['usd']
                prices[cg_id] = price
                # 更新缓存
                _price_cache[f"{cg_id}_usd"] = {
                    'price': price,
                    'timestamp': current_time
                }

        return prices

    except Exception as e:
        print(f"Error batch fetching prices: {e}")
        return prices  # 返回已缓存的价格


def get_cosmos_balance(address: str, network: str = None) -> dict:
    """
    通用 Cosmos 链余额查询接口

    Args:
        address: Cosmos 地址
        network: 网络名称 (osmosis, dydx, cosmos)，可选，会自动根据地址前缀判断

    Returns:
        dict: 余额信息
    """
    try:
        # 自动检测网络
        if network is None:
            for prefix, net in ADDRESS_PREFIX_MAP.items():
                if address.startswith(prefix):
                    network = net
                    break

        if network is None:
            return {
                'success': False,
                'error': f'Cannot determine network from address prefix. Address: {address}',
                'chain': 'COSMOS',
                'address': address
            }

        # 验证地址格式
        expected_prefix = None
        for prefix, net in ADDRESS_PREFIX_MAP.items():
            if net == network:
                expected_prefix = prefix
                break

        if expected_prefix and not address.startswith(expected_prefix):
            return {
                'success': False,
                'error': f'Invalid {network} address (must start with {expected_prefix})',
                'chain': 'COSMOS',
                'network': network,
                'address': address
            }

        # 获取 LCD 端点
        lcd_url = COSMOS_LCD_ENDPOINTS.get(network)
        if not lcd_url:
            return {
                'success': False,
                'error': f'Network {network} not configured',
                'chain': 'COSMOS',
                'address': address
            }

        # 应用频率限制
        rate_limiter.wait_if_needed('cosmos_api')

        # 查询所有余额
        url = f"{lcd_url}/cosmos/bank/v1beta1/balances/{address}"
        response = requests.get(url, timeout=15)

        if response.status_code != 200:
            return {
                'success': False,
                'error': f'API request failed: {response.status_code}',
                'chain': 'COSMOS',
                'network': network,
                'address': address
            }

        data = response.json()
        balances = data.get('balances', [])

        # 解析余额 - 第一遍：解析所有代币信息，收集 coingecko_ids
        parsed_tokens = []
        unknown_assets = []
        coingecko_ids_to_fetch = set()

        for balance in balances:
            denom = balance.get('denom', '')
            amount = float(balance.get('amount', 0))

            if amount == 0:
                continue

            # 解析 denom
            token_info = _parse_denom(denom, network)
            if not token_info:
                unknown_assets.append({
                    'denom': denom,
                    'amount_raw': amount
                })
                continue

            symbol = token_info['symbol']
            decimals = token_info['decimals']
            actual_amount = amount / (10 ** decimals)
            coingecko_id = token_info.get('coingecko_id')

            if coingecko_id:
                coingecko_ids_to_fetch.add(coingecko_id)

            parsed_tokens.append({
                'denom': denom,
                'symbol': symbol,
                'name': token_info.get('name', symbol),
                'amount': actual_amount,
                'decimals': decimals,
                'coingecko_id': coingecko_id,
                'is_lp': token_info.get('is_lp', False),
                'is_factory': token_info.get('is_factory', False)
            })

        # 批量获取价格（一次 API 请求）
        prices = {}
        if coingecko_ids_to_fetch:
            prices = _batch_get_prices(list(coingecko_ids_to_fetch))

        # 第二遍：计算价值
        parsed_balances = {}
        total_value_usd = 0

        for token in parsed_tokens:
            symbol = token['symbol']
            coingecko_id = token.get('coingecko_id')
            price = prices.get(coingecko_id, 0) if coingecko_id else 0
            value_usd = token['amount'] * price

            # 如果已存在相同 symbol，使用更详细的名称
            display_symbol = symbol
            if symbol in parsed_balances:
                display_symbol = f"{symbol}-{token['denom'][-6:]}"

            parsed_balances[display_symbol] = {
                'symbol': symbol,
                'name': token['name'],
                'amount': token['amount'],
                'decimals': token['decimals'],
                'price_usd': price,
                'value_usd': round(value_usd, 2),
                'denom': token['denom'],
                'is_lp': token.get('is_lp', False),
                'is_factory': token.get('is_factory', False)
            }

            total_value_usd += value_usd

        result = {
            'success': True,
            'chain': 'COSMOS',
            'network': network,
            'address': address,
            'balances': parsed_balances,
            'total_value_usd': round(total_value_usd, 2),
            'balance_count': len(parsed_balances)
        }

        # 如果有未知资产，添加到结果中
        if unknown_assets:
            result['unknown_assets'] = unknown_assets

        return result

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'COSMOS',
            'network': network,
            'address': address
        }


def _parse_denom(denom: str, network: str = 'osmosis') -> dict:
    """
    解析 Cosmos denom 为代币信息

    Args:
        denom: 链上 denom (uosmo, adydx, ibc/xxx, gamm/pool/xxx, factory/xxx)
        network: 网络名称

    Returns:
        dict: 代币信息，如果无法识别返回 None
    """
    # dYdX 网络特定处理
    if network == 'dydx':
        if denom in DYDX_DENOMS:
            return DYDX_DENOMS[denom]
        # dYdX 上的 IBC 资产
        if denom.startswith('ibc/') and denom in DYDX_DENOMS:
            return DYDX_DENOMS[denom]

    # Osmosis 原生 OSMO
    if denom == 'uosmo':
        return {
            'symbol': 'OSMO',
            'name': 'Osmosis',
            'decimals': 6,
            'coingecko_id': 'osmosis'
        }

    # Cosmos Hub 原生 ATOM
    if denom == 'uatom':
        return {
            'symbol': 'ATOM',
            'name': 'Cosmos Hub',
            'decimals': 6,
            'coingecko_id': 'cosmos'
        }

    # dYdX 原生 DYDX
    if denom == 'adydx':
        return {
            'symbol': 'DYDX',
            'name': 'dYdX',
            'decimals': 18,
            'coingecko_id': 'dydx-chain'
        }

    # AtomOne 原生 ATONE
    if denom == 'uatone':
        return {
            'symbol': 'ATONE',
            'name': 'AtomOne',
            'decimals': 6,
            'coingecko_id': 'atomone'
        }

    # 其他 Cosmos 生态原生代币
    NATIVE_DENOMS = {
        'inj': ('INJ', 'Injective', 18, 'injective-protocol'),
        'usei': ('SEI', 'Sei', 6, 'sei-network'),
        'untrn': ('NTRN', 'Neutron', 6, 'neutron-3'),
        'utia': ('TIA', 'Celestia', 6, 'celestia'),
        'ustrd': ('STRD', 'Stride', 6, 'stride'),
        'ukuji': ('KUJI', 'Kujira', 6, 'kujira'),
        'uakt': ('AKT', 'Akash', 6, 'akash-network'),
        'ustars': ('STARS', 'Stargaze', 6, 'stargaze'),
        'ujuno': ('JUNO', 'Juno', 6, 'juno-network'),
    }
    if denom in NATIVE_DENOMS:
        symbol, name, decimals, coingecko_id = NATIVE_DENOMS[denom]
        return {
            'symbol': symbol,
            'name': name,
            'decimals': decimals,
            'coingecko_id': coingecko_id
        }

    # IBC 资产
    if denom.startswith('ibc/'):
        # 先检查 COSMOS_TOKENS 中的映射
        symbol = IBC_DENOM_MAP.get(denom)
        if symbol and symbol in COSMOS_TOKENS:
            token_config = COSMOS_TOKENS[symbol]
            return {
                'symbol': symbol,
                'name': token_config.get('name', symbol),
                'decimals': token_config.get('decimals', 6),
                'coingecko_id': token_config.get('coingecko_id')
            }

        # 检查扩展 IBC 映射
        if denom in EXTRA_IBC_DENOMS:
            return EXTRA_IBC_DENOMS[denom]

        # dYdX 网络的 IBC 资产
        if network == 'dydx' and denom in DYDX_DENOMS:
            return DYDX_DENOMS[denom]

        # 未知 IBC 资产，返回基本信息
        return {
            'symbol': f'IBC-{denom[4:12]}',
            'name': f'Unknown IBC Token ({denom[4:12]}...)',
            'decimals': 6,
            'coingecko_id': None
        }

    # LP 代币 (gamm/pool/xxx)
    if denom.startswith('gamm/pool/'):
        pool_id = denom.split('/')[-1]
        return {
            'symbol': f'GAMM-{pool_id}',
            'name': f'Osmosis LP Pool #{pool_id}',
            'decimals': 18,
            'coingecko_id': None,
            'is_lp': True,
            'pool_id': pool_id
        }

    # Concentrated Liquidity 代币 (cl/pool/xxx)
    if denom.startswith('cl/pool/'):
        pool_id = denom.split('/')[-1]
        return {
            'symbol': f'CL-{pool_id}',
            'name': f'Osmosis CL Pool #{pool_id}',
            'decimals': 18,
            'coingecko_id': None,
            'is_lp': True,
            'pool_id': pool_id
        }

    # Factory 代币 (factory/xxx/yyy)
    if denom.startswith('factory/'):
        parts = denom.split('/')
        if len(parts) >= 3:
            token_name = parts[-1]
            # 一些已知的 factory 代币
            known_factory_tokens = {
                'WOSMO': {'name': 'Wrapped OSMO', 'decimals': 6, 'coingecko_id': None},
                'sqOSMO': {'name': 'Squid OSMO', 'decimals': 6, 'coingecko_id': None},
                'sqATOM': {'name': 'Squid ATOM', 'decimals': 6, 'coingecko_id': None},
                'sqTIA': {'name': 'Squid TIA', 'decimals': 6, 'coingecko_id': None},
                'ampOSMO': {'name': 'Amplified OSMO', 'decimals': 6, 'coingecko_id': None},
                'bOSMO': {'name': 'Bonded OSMO', 'decimals': 6, 'coingecko_id': None},
            }

            if token_name in known_factory_tokens:
                info = known_factory_tokens[token_name]
                return {
                    'symbol': token_name,
                    'name': info['name'],
                    'decimals': info['decimals'],
                    'coingecko_id': info.get('coingecko_id'),
                    'is_factory': True
                }

            return {
                'symbol': token_name[:12],
                'name': f'Factory Token: {token_name}',
                'decimals': 6,
                'coingecko_id': None,
                'is_factory': True
            }

    # 其他带斜杠的代币
    if '/' in denom:
        parts = denom.split('/')
        return {
            'symbol': parts[-1][:10].upper(),
            'name': f'Unknown Token ({parts[-1][:10]})',
            'decimals': 6,
            'coingecko_id': None
        }

    return None


def get_staking_info(address: str, network: str = None) -> dict:
    """
    查询质押信息

    Args:
        address: Cosmos 地址
        network: 网络名称

    Returns:
        dict: 质押信息
    """
    try:
        # 自动检测网络
        if network is None:
            for prefix, net in ADDRESS_PREFIX_MAP.items():
                if address.startswith(prefix):
                    network = net
                    break

        if network is None:
            return {
                'success': False,
                'error': 'Cannot determine network from address',
                'chain': 'COSMOS',
                'address': address
            }

        lcd_url = COSMOS_LCD_ENDPOINTS.get(network)
        if not lcd_url:
            return {
                'success': False,
                'error': f'Network {network} not configured',
                'chain': 'COSMOS',
                'address': address
            }

        # 应用频率限制
        rate_limiter.wait_if_needed('cosmos_api')

        # 查询委托
        url = f"{lcd_url}/cosmos/staking/v1beta1/delegations/{address}"
        response = requests.get(url, timeout=15)

        if response.status_code != 200:
            return {
                'success': False,
                'error': f'API request failed: {response.status_code}',
                'chain': 'COSMOS',
                'network': network,
                'address': address
            }

        data = response.json()
        delegations = data.get('delegation_responses', [])

        # 确定原生代币
        native_denom, native_symbol, native_decimals, native_coingecko = _get_native_token_info(network)

        # 获取价格（使用本地缓存）
        prices = _batch_get_prices([native_coingecko]) if native_coingecko else {}
        native_price = prices.get(native_coingecko, 0)

        staking_positions = []
        total_staked = 0
        total_staked_usd = 0

        for delegation in delegations:
            balance = delegation.get('balance', {})
            denom = balance.get('denom', '')
            amount = float(balance.get('amount', 0))

            if denom == native_denom and amount > 0:
                actual_amount = amount / (10 ** native_decimals)
                value_usd = actual_amount * native_price

                validator_address = delegation.get('delegation', {}).get('validator_address', '')

                staking_positions.append({
                    'type': 'delegation',
                    'asset': native_symbol,
                    'amount': actual_amount,
                    'value_usd': round(value_usd, 2),
                    'validator': validator_address,
                    'validator_name': _get_validator_name(validator_address)
                })

                total_staked += actual_amount
                total_staked_usd += value_usd

        # 查询质押奖励
        rewards_info = _get_staking_rewards(address, network, lcd_url, native_denom, native_symbol, native_decimals, native_price)

        return {
            'success': True,
            'chain': 'COSMOS',
            'network': network,
            'address': address,
            'staking': {
                'delegations': staking_positions,
                'total_staked': total_staked,
                'total_staked_usd': round(total_staked_usd, 2),
                'rewards': rewards_info.get('rewards', []),
                'total_rewards': rewards_info.get('total_rewards', 0),
                'total_rewards_usd': rewards_info.get('total_rewards_usd', 0)
            }
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'COSMOS',
            'network': network,
            'address': address
        }


def _get_native_token_info(network: str) -> tuple:
    """获取网络原生代币信息 (denom, symbol, decimals, coingecko_id)"""
    network_tokens = {
        'osmosis': ('uosmo', 'OSMO', 6, 'osmosis'),
        'dydx': ('adydx', 'DYDX', 18, 'dydx-chain'),
        'cosmos': ('uatom', 'ATOM', 6, 'cosmos'),
        'injective': ('inj', 'INJ', 18, 'injective-protocol'),
        'sei': ('usei', 'SEI', 6, 'sei-network'),
        'neutron': ('untrn', 'NTRN', 6, 'neutron-3'),
        'celestia': ('utia', 'TIA', 6, 'celestia'),
        'stride': ('ustrd', 'STRD', 6, 'stride'),
        'kujira': ('ukuji', 'KUJI', 6, 'kujira'),
        'akash': ('uakt', 'AKT', 6, 'akash-network'),
        'stargaze': ('ustars', 'STARS', 6, 'stargaze'),
        'juno': ('ujuno', 'JUNO', 6, 'juno-network'),
        'atomone': ('uatone', 'ATONE', 6, 'atomone'),
    }
    return network_tokens.get(network, ('uatom', 'ATOM', 6, 'cosmos'))


def _get_staking_rewards(address: str, network: str, lcd_url: str,
                         native_denom: str, native_symbol: str,
                         native_decimals: int, native_price: float) -> dict:
    """查询质押奖励"""
    try:
        rate_limiter.wait_if_needed('cosmos_api')

        url = f"{lcd_url}/cosmos/distribution/v1beta1/delegators/{address}/rewards"
        response = requests.get(url, timeout=15)

        if response.status_code != 200:
            return {'rewards': [], 'total_rewards': 0, 'total_rewards_usd': 0}

        data = response.json()
        total_rewards = data.get('total', [])

        rewards = []
        total_amount = 0
        total_usd = 0

        for reward in total_rewards:
            denom = reward.get('denom', '')
            amount = float(reward.get('amount', 0))

            if denom == native_denom and amount > 0:
                actual_amount = amount / (10 ** native_decimals)
                value_usd = actual_amount * native_price

                rewards.append({
                    'asset': native_symbol,
                    'amount': actual_amount,
                    'value_usd': round(value_usd, 2)
                })

                total_amount += actual_amount
                total_usd += value_usd

        return {
            'rewards': rewards,
            'total_rewards': total_amount,
            'total_rewards_usd': round(total_usd, 2)
        }

    except Exception:
        return {'rewards': [], 'total_rewards': 0, 'total_rewards_usd': 0}


def _get_validator_name(validator_address: str) -> str:
    """获取验证人名称（简化版本）"""
    if len(validator_address) > 20:
        return f"{validator_address[:12]}...{validator_address[-6:]}"
    return validator_address


def get_all_cosmos_balances(address: str, network: str = None) -> dict:
    """
    获取 Cosmos 地址的完整资产信息（余额 + 质押）

    Args:
        address: Cosmos 地址
        network: 网络名称

    Returns:
        dict: 完整资产信息
    """
    # 获取余额
    balance_result = get_cosmos_balance(address, network)
    if not balance_result.get('success'):
        return balance_result

    # 获取质押信息
    staking_result = get_staking_info(address, network or balance_result.get('network'))

    # 合并结果
    result = balance_result.copy()
    if staking_result.get('success'):
        result['staking'] = staking_result.get('staking', {})
        result['total_value_usd'] = round(
            result.get('total_value_usd', 0) +
            staking_result.get('staking', {}).get('total_staked_usd', 0) +
            staking_result.get('staking', {}).get('total_rewards_usd', 0),
            2
        )

    return result
