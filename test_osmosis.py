"""
测试 Osmosis 地址查询
"""
from chains.cosmos import get_osmosis_balance
from protocols.cosmos.osmosis import get_osmosis_positions
import json


def test_osmosis_address(address: str):
    """测试 Osmosis 地址查询"""
    print(f"="*60)
    print(f"测试 Osmosis 地址: {address}")
    print(f"="*60)

    # 测试余额查询
    print("\n1. 查询余额...")
    balance_result = get_osmosis_balance(address)
    print(json.dumps(balance_result, indent=2, ensure_ascii=False))

    # 测试 DeFi 仓位查询
    print("\n2. 查询 DeFi 仓位 (LP + Staking)...")
    positions_result = get_osmosis_positions(address)
    print(json.dumps(positions_result, indent=2, ensure_ascii=False))

    # 汇总
    print("\n" + "="*60)
    print("汇总:")
    print("="*60)

    if balance_result.get('success'):
        print(f"✅ 代币余额: ${balance_result.get('total_value_usd', 0):,.2f}")
        print(f"   代币数量: {balance_result.get('balance_count', 0)}")

        balances = balance_result.get('balances', {})
        for symbol, info in balances.items():
            print(f"   • {symbol}: {info['amount']:.4f} (${info['value_usd']:.2f})")

    if positions_result.get('success'):
        print(f"\n✅ DeFi 仓位: ${positions_result.get('total_value_usd', 0):,.2f}")

        lp_pools = positions_result.get('positions', {}).get('lp_pools', [])
        if lp_pools:
            print(f"\n   LP 仓位 ({len(lp_pools)} 个):")
            for pool in lp_pools:
                print(f"   • Pool #{pool.get('pool_id')}: ${pool.get('value_usd', 0):.2f}")

        staking = positions_result.get('positions', {}).get('staking', [])
        if staking:
            print(f"\n   质押仓位 ({len(staking)} 个):")
            for stake in staking:
                print(f"   • {stake.get('asset')}: {stake.get('amount'):.4f} (${stake.get('value_usd', 0):.2f})")
                if 'rewards' in stake:
                    print(f"     Rewards: {stake['rewards']:.4f} (${stake.get('rewards_usd', 0):.2f})")


if __name__ == '__main__':
    # 测试用户提供的地址
    test_address = "osmo1jkdrxkcmddrt8p8z4svt3juadlvrz7gnew2mg0"
    test_osmosis_address(test_address)
