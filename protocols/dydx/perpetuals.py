"""
dYdX v4 永续合约仓位查询
支持子账户、仓位、挂单等信息
"""
import requests
from utils.price import get_token_price
from rate_limiter import rate_limiter


# dYdX API 端点
DYDX_LCD_URL = "https://dydx-lcd.publicnode.com"
DYDX_INDEXER_URL = "https://indexer.dydx.trade"

# dYdX 市场配置
DYDX_MARKETS = {
    'BTC-USD': {'base_asset': 'BTC', 'quote_asset': 'USD', 'ticker': 0},
    'ETH-USD': {'base_asset': 'ETH', 'quote_asset': 'USD', 'ticker': 1},
    'SOL-USD': {'base_asset': 'SOL', 'quote_asset': 'USD', 'ticker': 2},
    'AVAX-USD': {'base_asset': 'AVAX', 'quote_asset': 'USD', 'ticker': 3},
    'DOGE-USD': {'base_asset': 'DOGE', 'quote_asset': 'USD', 'ticker': 4},
    'LINK-USD': {'base_asset': 'LINK', 'quote_asset': 'USD', 'ticker': 5},
    'MATIC-USD': {'base_asset': 'MATIC', 'quote_asset': 'USD', 'ticker': 6},
    'ARB-USD': {'base_asset': 'ARB', 'quote_asset': 'USD', 'ticker': 7},
    'OP-USD': {'base_asset': 'OP', 'quote_asset': 'USD', 'ticker': 8},
    'ATOM-USD': {'base_asset': 'ATOM', 'quote_asset': 'USD', 'ticker': 9},
    'APT-USD': {'base_asset': 'APT', 'quote_asset': 'USD', 'ticker': 10},
    'NEAR-USD': {'base_asset': 'NEAR', 'quote_asset': 'USD', 'ticker': 11},
    'XRP-USD': {'base_asset': 'XRP', 'quote_asset': 'USD', 'ticker': 12},
    'SUI-USD': {'base_asset': 'SUI', 'quote_asset': 'USD', 'ticker': 13},
    'SEI-USD': {'base_asset': 'SEI', 'quote_asset': 'USD', 'ticker': 14},
    'INJ-USD': {'base_asset': 'INJ', 'quote_asset': 'USD', 'ticker': 15},
    'TIA-USD': {'base_asset': 'TIA', 'quote_asset': 'USD', 'ticker': 16},
    'DYDX-USD': {'base_asset': 'DYDX', 'quote_asset': 'USD', 'ticker': 17},
}


def get_dydx_positions(address: str) -> dict:
    """
    查询 dYdX 永续合约仓位

    Args:
        address: dYdX 地址 (dydx1...)

    Returns:
        dict: 仓位信息
    """
    try:
        if not address.startswith('dydx1'):
            return {
                'success': False,
                'error': 'Invalid dYdX address (must start with dydx1)',
                'chain': 'COSMOS',
                'network': 'dydx',
                'protocol': 'dydx_perpetuals'
            }

        result = {
            'success': True,
            'chain': 'COSMOS',
            'network': 'dydx',
            'address': address,
            'protocol': 'dydx_perpetuals',
            'protocol_name': 'dYdX Perpetuals',
            'subaccounts': [],
            'total_equity_usd': 0,
            'total_pnl_usd': 0,
            'total_positions': 0
        }

        # 查询子账户信息 (通过 Indexer API)
        subaccounts = _get_subaccounts(address)
        if subaccounts:
            result['subaccounts'] = subaccounts
            for subaccount in subaccounts:
                result['total_equity_usd'] += subaccount.get('equity_usd', 0)
                result['total_pnl_usd'] += subaccount.get('total_unrealized_pnl', 0)
                result['total_positions'] += len(subaccount.get('positions', []))

        result['total_equity_usd'] = round(result['total_equity_usd'], 2)
        result['total_pnl_usd'] = round(result['total_pnl_usd'], 2)

        return result

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'COSMOS',
            'network': 'dydx',
            'protocol': 'dydx_perpetuals'
        }


def _get_subaccounts(address: str) -> list:
    """通过 Indexer API 获取子账户信息"""
    try:
        rate_limiter.wait_if_needed('cosmos_api')

        # 使用 dYdX Indexer API
        url = f"{DYDX_INDEXER_URL}/v4/addresses/{address}"
        headers = {'Accept': 'application/json'}
        response = requests.get(url, headers=headers, timeout=15)

        if response.status_code != 200:
            # 如果 Indexer 不可用，尝试使用 LCD API
            return _get_subaccounts_from_lcd(address)

        data = response.json()
        subaccounts_data = data.get('subaccounts', [])
        subaccounts = []

        for sa in subaccounts_data:
            subaccount_info = {
                'subaccount_number': sa.get('subaccountNumber', 0),
                'equity_usd': float(sa.get('equity', 0)),
                'free_collateral_usd': float(sa.get('freeCollateral', 0)),
                'margin_enabled': sa.get('marginEnabled', False),
                'positions': [],
                'open_perpetual_positions': sa.get('openPerpetualPositions', {}),
                'total_unrealized_pnl': 0
            }

            # 解析仓位
            open_positions = sa.get('openPerpetualPositions', {})
            for market, position in open_positions.items():
                size = float(position.get('size', 0))
                entry_price = float(position.get('entryPrice', 0))
                unrealized_pnl = float(position.get('unrealizedPnl', 0))

                pos_info = {
                    'market': market,
                    'side': 'LONG' if size > 0 else 'SHORT',
                    'size': abs(size),
                    'entry_price': entry_price,
                    'unrealized_pnl': unrealized_pnl,
                    'leverage': _calculate_leverage(abs(size), entry_price, subaccount_info['equity_usd'])
                }
                subaccount_info['positions'].append(pos_info)
                subaccount_info['total_unrealized_pnl'] += unrealized_pnl

            # 获取资产信息
            asset_positions = sa.get('assetPositions', {})
            subaccount_info['assets'] = {}
            for asset_id, asset_info in asset_positions.items():
                subaccount_info['assets'][asset_id] = {
                    'size': float(asset_info.get('size', 0)),
                    'symbol': asset_info.get('symbol', 'USDC')
                }

            subaccounts.append(subaccount_info)

        return subaccounts

    except Exception as e:
        print(f"Error getting subaccounts from Indexer: {e}")
        return _get_subaccounts_from_lcd(address)


def _get_subaccounts_from_lcd(address: str) -> list:
    """通过 LCD API 获取子账户信息（备用方案）"""
    try:
        rate_limiter.wait_if_needed('cosmos_api')

        # 查询子账户 (最多查询 128 个子账户)
        url = f"{DYDX_LCD_URL}/dydxprotocol/subaccounts/subaccount"
        params = {'pagination.limit': '128'}
        response = requests.get(url, params=params, timeout=15)

        if response.status_code != 200:
            return []

        data = response.json()
        all_subaccounts = data.get('subaccount', [])

        # 过滤属于该地址的子账户
        user_subaccounts = []
        for sa in all_subaccounts:
            owner = sa.get('id', {}).get('owner', '')
            if owner.lower() == address.lower():
                subaccount_number = sa.get('id', {}).get('number', 0)

                # 解析资产余额
                asset_positions = sa.get('asset_positions', [])
                usdc_balance = 0
                for asset in asset_positions:
                    # dYdX 主要资产是 USDC (asset_id = 0)
                    if asset.get('asset_id') == 0:
                        # 量化值需要除以 10^6 (USDC decimals)
                        quantums = int(asset.get('quantums', 0))
                        usdc_balance = quantums / 1e6

                # 解析永续仓位
                perpetual_positions = sa.get('perpetual_positions', [])
                positions = []
                total_pnl = 0

                for perp in perpetual_positions:
                    perp_id = perp.get('perpetual_id', 0)
                    quantums = int(perp.get('quantums', 0))
                    funding_index = perp.get('funding_index', '0')

                    # 获取市场信息
                    market_name = _get_market_name(perp_id)

                    positions.append({
                        'market': market_name,
                        'perpetual_id': perp_id,
                        'size_quantums': quantums,
                        'funding_index': funding_index
                    })

                user_subaccounts.append({
                    'subaccount_number': subaccount_number,
                    'equity_usd': usdc_balance,
                    'positions': positions,
                    'total_unrealized_pnl': total_pnl,
                    'assets': {'USDC': {'size': usdc_balance, 'symbol': 'USDC'}}
                })

        return user_subaccounts

    except Exception as e:
        print(f"Error getting subaccounts from LCD: {e}")
        return []


def _get_market_name(perpetual_id: int) -> str:
    """根据 perpetual_id 获取市场名称"""
    for market_name, config in DYDX_MARKETS.items():
        if config.get('ticker') == perpetual_id:
            return market_name
    return f"PERP-{perpetual_id}"


def _calculate_leverage(size: float, entry_price: float, equity: float) -> float:
    """计算杠杆倍数"""
    if equity <= 0:
        return 0
    notional = size * entry_price
    return round(notional / equity, 2)


def get_dydx_orders(address: str, subaccount_number: int = 0) -> dict:
    """
    查询 dYdX 挂单信息

    Args:
        address: dYdX 地址
        subaccount_number: 子账户编号

    Returns:
        dict: 挂单信息
    """
    try:
        if not address.startswith('dydx1'):
            return {
                'success': False,
                'error': 'Invalid dYdX address',
                'chain': 'COSMOS',
                'network': 'dydx'
            }

        rate_limiter.wait_if_needed('cosmos_api')

        # 使用 Indexer API 获取挂单
        url = f"{DYDX_INDEXER_URL}/v4/orders"
        params = {
            'address': address,
            'subaccountNumber': subaccount_number,
            'status': 'OPEN'
        }
        headers = {'Accept': 'application/json'}
        response = requests.get(url, params=params, headers=headers, timeout=15)

        if response.status_code != 200:
            return {
                'success': False,
                'error': f'API request failed: {response.status_code}',
                'chain': 'COSMOS',
                'network': 'dydx'
            }

        data = response.json()
        orders = []

        for order in data:
            orders.append({
                'order_id': order.get('id', ''),
                'market': order.get('ticker', ''),
                'side': order.get('side', ''),
                'type': order.get('type', ''),
                'size': float(order.get('size', 0)),
                'price': float(order.get('price', 0)),
                'status': order.get('status', ''),
                'created_at': order.get('createdAtHeight', '')
            })

        return {
            'success': True,
            'chain': 'COSMOS',
            'network': 'dydx',
            'address': address,
            'subaccount_number': subaccount_number,
            'orders': orders,
            'order_count': len(orders)
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'COSMOS',
            'network': 'dydx'
        }


def get_dydx_funding_payments(address: str, subaccount_number: int = 0, limit: int = 10) -> dict:
    """
    查询 dYdX 资金费支付历史

    Args:
        address: dYdX 地址
        subaccount_number: 子账户编号
        limit: 返回数量限制

    Returns:
        dict: 资金费信息
    """
    try:
        if not address.startswith('dydx1'):
            return {
                'success': False,
                'error': 'Invalid dYdX address',
                'chain': 'COSMOS',
                'network': 'dydx'
            }

        rate_limiter.wait_if_needed('cosmos_api')

        # 使用 Indexer API
        url = f"{DYDX_INDEXER_URL}/v4/funding"
        params = {
            'address': address,
            'subaccountNumber': subaccount_number,
            'limit': limit
        }
        headers = {'Accept': 'application/json'}
        response = requests.get(url, params=params, headers=headers, timeout=15)

        if response.status_code != 200:
            return {
                'success': True,
                'chain': 'COSMOS',
                'network': 'dydx',
                'address': address,
                'funding_payments': [],
                'note': 'Funding data not available'
            }

        data = response.json()
        funding_payments = data.get('fundingPayments', [])

        payments = []
        total_funding = 0

        for payment in funding_payments:
            amount = float(payment.get('payment', 0))
            payments.append({
                'market': payment.get('ticker', ''),
                'payment': amount,
                'rate': payment.get('rate', ''),
                'position_size': float(payment.get('positionSize', 0)),
                'created_at': payment.get('createdAt', '')
            })
            total_funding += amount

        return {
            'success': True,
            'chain': 'COSMOS',
            'network': 'dydx',
            'address': address,
            'subaccount_number': subaccount_number,
            'funding_payments': payments,
            'total_funding': round(total_funding, 4)
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'COSMOS',
            'network': 'dydx'
        }


def get_dydx_markets() -> dict:
    """
    获取 dYdX 市场信息

    Returns:
        dict: 市场信息
    """
    try:
        rate_limiter.wait_if_needed('cosmos_api')

        url = f"{DYDX_INDEXER_URL}/v4/perpetualMarkets"
        headers = {'Accept': 'application/json'}
        response = requests.get(url, headers=headers, timeout=15)

        if response.status_code != 200:
            return {
                'success': False,
                'error': f'API request failed: {response.status_code}'
            }

        data = response.json()
        markets = data.get('markets', {})

        market_list = []
        for ticker, info in markets.items():
            market_list.append({
                'ticker': ticker,
                'status': info.get('status', ''),
                'oracle_price': float(info.get('oraclePrice', 0)),
                'price_change_24h': float(info.get('priceChange24H', 0)),
                'volume_24h': float(info.get('volume24H', 0)),
                'open_interest': float(info.get('openInterest', 0)),
                'next_funding_rate': float(info.get('nextFundingRate', 0)),
                'initial_margin_fraction': float(info.get('initialMarginFraction', 0)),
                'maintenance_margin_fraction': float(info.get('maintenanceMarginFraction', 0))
            })

        return {
            'success': True,
            'markets': market_list,
            'market_count': len(market_list)
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }


def get_dydx_full_info(address: str) -> dict:
    """
    获取 dYdX 地址的完整信息（余额 + 仓位 + 挂单）

    Args:
        address: dYdX 地址

    Returns:
        dict: 完整信息
    """
    try:
        from chains.cosmos import get_cosmos_balance, get_staking_info

        result = {
            'success': True,
            'chain': 'COSMOS',
            'network': 'dydx',
            'address': address,
            'wallet': {},
            'perpetuals': {},
            'staking': {},
            'total_value_usd': 0
        }

        # 获取钱包余额
        wallet_result = get_cosmos_balance(address, 'dydx')
        if wallet_result.get('success'):
            result['wallet'] = {
                'balances': wallet_result.get('balances', {}),
                'total_value_usd': wallet_result.get('total_value_usd', 0)
            }
            result['total_value_usd'] += wallet_result.get('total_value_usd', 0)

        # 获取永续仓位
        positions_result = get_dydx_positions(address)
        if positions_result.get('success'):
            result['perpetuals'] = {
                'subaccounts': positions_result.get('subaccounts', []),
                'total_equity_usd': positions_result.get('total_equity_usd', 0),
                'total_pnl_usd': positions_result.get('total_pnl_usd', 0),
                'total_positions': positions_result.get('total_positions', 0)
            }
            result['total_value_usd'] += positions_result.get('total_equity_usd', 0)

        # 获取质押信息
        staking_result = get_staking_info(address, 'dydx')
        if staking_result.get('success'):
            result['staking'] = staking_result.get('staking', {})
            result['total_value_usd'] += staking_result.get('staking', {}).get('total_staked_usd', 0)

        result['total_value_usd'] = round(result['total_value_usd'], 2)

        return result

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'COSMOS',
            'network': 'dydx',
            'address': address
        }
