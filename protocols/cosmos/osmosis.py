"""
Osmosis DEX Protocol
查询 LP 仓位、质押等
"""
import requests
from utils.price import get_token_price
from rate_limiter import rate_limiter


# Osmosis API 端点
OSMOSIS_LCD_URL = "https://lcd.osmosis.zone"
IMPERATOR_API_URL = "https://api-osmosis.imperator.co"


def get_osmosis_positions(address: str) -> dict:
    """
    查询 Osmosis DeFi 仓位（LP + Staking）

    Args:
        address: Osmosis 地址 (osmo1...)

    Returns:
        dict: 仓位信息
    """
    try:
        if not address.startswith('osmo1'):
            return {
                'success': False,
                'error': 'Invalid Osmosis address',
                'chain': 'COSMOS',
                'protocol': 'osmosis'
            }

        result = {
            'success': True,
            'chain': 'COSMOS',
            'network': 'osmosis',
            'address': address,
            'protocol': 'osmosis',
            'protocol_name': 'Osmosis DEX',
            'positions': {
                'lp_pools': [],
                'staking': []
            },
            'total_lp_value_usd': 0,
            'total_staked_usd': 0,
            'total_value_usd': 0
        }

        # 查询 LP 仓位
        lp_positions = _get_lp_positions(address)
        if lp_positions:
            result['positions']['lp_pools'] = lp_positions
            result['total_lp_value_usd'] = sum(p.get('value_usd', 0) for p in lp_positions)

        # 查询质押
        staking_positions = _get_staking_positions(address)
        if staking_positions:
            result['positions']['staking'] = staking_positions
            result['total_staked_usd'] = sum(p.get('value_usd', 0) for p in staking_positions)

        result['total_value_usd'] = round(
            result['total_lp_value_usd'] + result['total_staked_usd'],
            2
        )

        return result

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'COSMOS',
            'protocol': 'osmosis'
        }


def _get_lp_positions(address: str) -> list:
    """查询 LP 仓位"""
    try:
        # 应用频率限制
        rate_limiter.wait_if_needed('cosmos_api')

        # 使用 Imperator API 获取 LP 仓位（更简单）
        url = f"{IMPERATOR_API_URL}/liquidity/v1/positions/{address}"
        response = requests.get(url, timeout=15)

        if response.status_code == 200:
            data = response.json()
            lp_positions = []

            for position in data:
                pool_id = position.get('pool_id')
                liquidity = position.get('liquidity', 0)

                if liquidity > 0:
                    lp_positions.append({
                        'type': 'liquidity_pool',
                        'pool_id': pool_id,
                        'pool_name': f"Pool #{pool_id}",
                        'shares': position.get('shares', 0),
                        'value_usd': liquidity,
                        'assets': position.get('assets', [])
                    })

            return lp_positions

        # 备用方案：直接查询余额中的 gamm/pool 代币
        return _get_lp_from_balance(address)

    except Exception as e:
        print(f"Error getting LP positions: {e}")
        return _get_lp_from_balance(address)


def _get_lp_from_balance(address: str) -> list:
    """从余额中查找 LP 代币（备用方案）"""
    try:
        url = f"{OSMOSIS_LCD_URL}/cosmos/bank/v1beta1/balances/{address}"
        response = requests.get(url, timeout=15)

        if response.status_code != 200:
            return []

        data = response.json()
        balances = data.get('balances', [])
        lp_positions = []

        for balance in balances:
            denom = balance.get('denom', '')
            amount = float(balance.get('amount', 0))

            # 查找 LP 代币
            if denom.startswith('gamm/pool/') and amount > 0:
                pool_id = denom.split('/')[-1]

                # 尝试获取池子信息来计算价值
                pool_info = _get_pool_info(pool_id)

                lp_positions.append({
                    'type': 'liquidity_pool',
                    'pool_id': int(pool_id),
                    'pool_name': f"Pool #{pool_id}",
                    'shares': amount / 1e18,  # gamm tokens 是 18 decimals
                    'value_usd': pool_info.get('estimated_value', 0) if pool_info else 0,
                    'pool_info': pool_info
                })

        return lp_positions

    except Exception as e:
        print(f"Error getting LP from balance: {e}")
        return []


def _get_pool_info(pool_id: str) -> dict:
    """获取池子信息"""
    try:
        # 应用频率限制
        rate_limiter.wait_if_needed('cosmos_api')

        url = f"{OSMOSIS_LCD_URL}/osmosis/gamm/v1beta1/pools/{pool_id}"
        response = requests.get(url, timeout=15)

        if response.status_code == 200:
            data = response.json()
            pool = data.get('pool', {})

            pool_assets = pool.get('pool_assets', [])
            total_shares = float(pool.get('total_shares', {}).get('amount', 1))

            # 提取池子资产
            assets = []
            for asset in pool_assets:
                token = asset.get('token', {})
                denom = token.get('denom', '')
                amount = float(token.get('amount', 0))
                weight = asset.get('weight', '0')

                assets.append({
                    'denom': denom,
                    'amount': amount,
                    'weight': weight
                })

            return {
                'pool_id': pool_id,
                'assets': assets,
                'total_shares': total_shares,
                'estimated_value': 0  # 需要根据资产计算
            }

        return {}

    except Exception:
        return {}


def _get_staking_positions(address: str) -> list:
    """查询质押仓位"""
    try:
        # 应用频率限制
        rate_limiter.wait_if_needed('cosmos_api')

        # 查询委托
        url = f"{OSMOSIS_LCD_URL}/cosmos/staking/v1beta1/delegations/{address}"
        response = requests.get(url, timeout=15)

        if response.status_code != 200:
            return []

        data = response.json()
        delegations = data.get('delegation_responses', [])
        staking_positions = []

        # OSMO 价格
        osmo_price = get_token_price('osmosis') or 0

        for delegation in delegations:
            balance = delegation.get('balance', {})
            denom = balance.get('denom', '')
            amount = float(balance.get('amount', 0))

            if denom == 'uosmo' and amount > 0:
                actual_amount = amount / 1e6  # OSMO 是 6 decimals
                value_usd = actual_amount * osmo_price

                validator = delegation.get('delegation', {}).get('validator_address', '')

                staking_positions.append({
                    'type': 'staking',
                    'asset': 'OSMO',
                    'amount': actual_amount,
                    'value_usd': value_usd,
                    'validator': validator,
                    'validator_name': _get_validator_name(validator)
                })

        # 查询质押奖励
        staking_positions = _add_staking_rewards(address, staking_positions)

        return staking_positions

    except Exception as e:
        print(f"Error getting staking positions: {e}")
        return []


def _add_staking_rewards(address: str, staking_positions: list) -> list:
    """添加质押奖励信息"""
    try:
        # 应用频率限制
        rate_limiter.wait_if_needed('cosmos_api')

        url = f"{OSMOSIS_LCD_URL}/cosmos/distribution/v1beta1/delegators/{address}/rewards"
        response = requests.get(url, timeout=15)

        if response.status_code != 200:
            return staking_positions

        data = response.json()
        total_rewards = data.get('total', [])

        osmo_price = get_token_price('osmosis') or 0
        total_rewards_osmo = 0

        for reward in total_rewards:
            if reward.get('denom') == 'uosmo':
                total_rewards_osmo = float(reward.get('amount', 0)) / 1e6

        # 添加总奖励到质押仓位
        if staking_positions and total_rewards_osmo > 0:
            staking_positions[0]['rewards'] = total_rewards_osmo
            staking_positions[0]['rewards_usd'] = total_rewards_osmo * osmo_price

        return staking_positions

    except Exception:
        return staking_positions


def _get_validator_name(validator_address: str) -> str:
    """获取验证人名称（简化版本）"""
    # 这里可以维护一个验证人映射表，或者调用 API 查询
    # 简化处理，只返回地址缩写
    if len(validator_address) > 20:
        return f"{validator_address[:10]}...{validator_address[-8:]}"
    return validator_address


def get_osmosis_stats() -> dict:
    """获取 Osmosis 协议统计数据"""
    try:
        return {
            'success': True,
            'protocol': 'osmosis',
            'note': 'Stats not implemented yet'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }
