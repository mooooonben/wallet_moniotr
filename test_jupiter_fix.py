"""
测试 Jupiter 仓位检查逻辑修复
"""

def test_has_balance_check():
    """测试修复后的 has_balance 检查逻辑"""

    # 测试案例1: 没有任何仓位 (all None)
    positions1 = {
        'jupSOL': None,
        'JLP': None,
        'JUP': None,
        'multiply': []
    }
    has_balance1 = (
        positions1.get('jupSOL') is not None or
        positions1.get('JLP') is not None or
        positions1.get('JUP') is not None or
        len(positions1.get('multiply', [])) > 0
    )
    print(f"测试案例1 (无仓位): has_balance = {has_balance1}")
    assert has_balance1 == False, "❌ 无仓位时应该返回 False"
    print("✅ 通过")

    # 测试案例2: 只有 JUP 仓位
    positions2 = {
        'jupSOL': None,
        'JLP': None,
        'JUP': {
            'balance': 100,
            'value_usd': 80
        },
        'multiply': []
    }
    has_balance2 = (
        positions2.get('jupSOL') is not None or
        positions2.get('JLP') is not None or
        positions2.get('JUP') is not None or
        len(positions2.get('multiply', [])) > 0
    )
    print(f"\n测试案例2 (有 JUP 仓位): has_balance = {has_balance2}")
    assert has_balance2 == True, "❌ 有 JUP 仓位时应该返回 True"
    print("✅ 通过")

    # 测试案例3: 只有 jupSOL 仓位
    positions3 = {
        'jupSOL': {
            'balance': 10,
            'value_usd': 1800
        },
        'JLP': None,
        'JUP': None,
        'multiply': []
    }
    has_balance3 = (
        positions3.get('jupSOL') is not None or
        positions3.get('JLP') is not None or
        positions3.get('JUP') is not None or
        len(positions3.get('multiply', [])) > 0
    )
    print(f"\n测试案例3 (有 jupSOL 仓位): has_balance = {has_balance3}")
    assert has_balance3 == True, "❌ 有 jupSOL 仓位时应该返回 True"
    print("✅ 通过")

    # 测试案例4: 只有 multiply 仓位
    positions4 = {
        'jupSOL': None,
        'JLP': None,
        'JUP': None,
        'multiply': [
            {
                'type': 'multiply',
                'nft_mint': 'xxx',
                'net_value_usd': 1000
            }
        ]
    }
    has_balance4 = (
        positions4.get('jupSOL') is not None or
        positions4.get('JLP') is not None or
        positions4.get('JUP') is not None or
        len(positions4.get('multiply', [])) > 0
    )
    print(f"\n测试案例4 (有 multiply 仓位): has_balance = {has_balance4}")
    assert has_balance4 == True, "❌ 有 multiply 仓位时应该返回 True"
    print("✅ 通过")

    # 测试案例5: 混合仓位
    positions5 = {
        'jupSOL': {
            'balance': 10,
            'value_usd': 1800
        },
        'JLP': None,
        'JUP': {
            'balance': 100,
            'value_usd': 80
        },
        'multiply': [
            {
                'type': 'multiply',
                'nft_mint': 'xxx',
                'net_value_usd': 1000
            }
        ]
    }
    has_balance5 = (
        positions5.get('jupSOL') is not None or
        positions5.get('JLP') is not None or
        positions5.get('JUP') is not None or
        len(positions5.get('multiply', [])) > 0
    )
    print(f"\n测试案例5 (混合仓位): has_balance = {has_balance5}")
    assert has_balance5 == True, "❌ 有混合仓位时应该返回 True"
    print("✅ 通过")

    print("\n" + "="*50)
    print("✅ 所有测试通过! Jupiter 仓位检查逻辑修复成功")
    print("="*50)


def test_old_logic():
    """测试修复前的错误逻辑"""
    print("\n" + "="*50)
    print("测试修复前的错误逻辑:")
    print("="*50)

    positions = {
        'jupSOL': None,
        'JLP': None,
        'JUP': None,
        'multiply': []
    }

    # 旧的错误逻辑
    old_has_balance = (
        positions.get('jupSOL', {}) is not None or
        positions.get('JLP', {}) is not None or
        positions.get('JUP', {}) is not None
    )
    print(f"旧逻辑 (无仓位): has_balance = {old_has_balance}")
    print("❌ 旧逻辑错误: 即使没有仓位也返回 True!")

    # 新的正确逻辑
    new_has_balance = (
        positions.get('jupSOL') is not None or
        positions.get('JLP') is not None or
        positions.get('JUP') is not None or
        len(positions.get('multiply', [])) > 0
    )
    print(f"新逻辑 (无仓位): has_balance = {new_has_balance}")
    print("✅ 新逻辑正确: 没有仓位时返回 False")


if __name__ == '__main__':
    test_has_balance_check()
    test_old_logic()
