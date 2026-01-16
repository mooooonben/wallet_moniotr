"""
测试修复后的 JLP 价格计算
"""
from protocols.sol.jupiter import _get_jlp_price

def test_jlp_price():
    """测试 JLP 价格获取"""

    print("="*60)
    print("测试修复后的 JLP 价格获取")
    print("="*60)

    # 获取价格
    price = _get_jlp_price()

    print(f"\n当前 JLP 价格: ${price}")

    # 验证用户的数据
    user_jlp_amount = 5453
    user_total_value = 27000
    expected_price = user_total_value / user_jlp_amount

    print(f"\n用户数据验证:")
    print(f"  JLP 数量: {user_jlp_amount}")
    print(f"  总价值: ${user_total_value:,}")
    print(f"  预期单价: ${expected_price:.2f}")

    # 使用获取的价格计算
    calculated_value = user_jlp_amount * price
    print(f"\n使用获取的价格计算:")
    print(f"  {user_jlp_amount} JLP × ${price} = ${calculated_value:,.2f}")

    # 误差检查
    error_percentage = abs(calculated_value - user_total_value) / user_total_value * 100
    print(f"\n误差: {error_percentage:.2f}%")

    if error_percentage < 5:
        print("✅ 价格准确!")
    else:
        print("⚠️  价格可能有偏差")

    print("="*60)

if __name__ == '__main__':
    test_jlp_price()
