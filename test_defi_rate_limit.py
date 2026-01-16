"""
测试DeFi协议的API频率限制功能
"""
import time
from rate_limiter import rate_limiter


def test_defi_rate_limits():
    """测试各个DeFi协议使用的API类型的频率限制"""
    print("=" * 70)
    print("测试 DeFi 协议 API 频率限制")
    print("=" * 70)

    # 获取配置
    config = rate_limiter.get_config()

    # 测试各个协议使用的API类型
    api_types_to_test = [
        ('eth_rpc', 'Aave V3 & Lido (ETH RPC)'),
        ('sol_rpc', 'Kamino & Jupiter (SOL RPC)'),
        ('coingecko_api', '所有协议的价格查询 (CoinGecko)'),
        ('jupiter_api', 'Jupiter 协议专用API'),
        ('kamino_api', 'Kamino 协议专用API'),
        ('external_api', '其他外部API (如DeFiLlama)'),
    ]

    for api_type, description in api_types_to_test:
        api_config = config.get(api_type, {})

        if not api_config:
            print(f"\n⚠️  {api_type} 未找到配置")
            continue

        enabled = api_config.get('enabled', True)
        min_interval = api_config.get('min_interval', 0)

        print(f"\n[测试] {description}")
        print(f"  API类型: {api_type}")
        print(f"  启用状态: {'✅ 已启用' if enabled else '❌ 已禁用'}")
        print(f"  最小间隔: {min_interval}秒")

        if not enabled:
            print(f"  跳过测试 (已禁用)")
            continue

        # 测试3次连续调用
        print(f"  连续调用3次测试...")

        start_time = time.time()
        intervals = []

        for i in range(3):
            call_start = time.time()
            rate_limiter.wait_if_needed(api_type)
            elapsed = time.time() - call_start
            intervals.append(elapsed)

            if i > 0:  # 第一次调用通常不需要等待
                status = "✅" if elapsed >= min_interval * 0.95 else "❌"
                print(f"    第 {i+1} 次: 等待 {elapsed:.3f}s {status}")

        total_time = time.time() - start_time
        expected_min_time = min_interval * 2  # 2个间隔（3次调用需要2个等待）

        print(f"  总耗时: {total_time:.3f}s")
        print(f"  预期最小耗时: {expected_min_time:.3f}s")

        if total_time >= expected_min_time * 0.95:  # 允许5%误差
            print(f"  结果: ✅ 通过")
        else:
            print(f"  结果: ❌ 失败 (耗时不足)")

    # 测试协议组合场景
    print("\n" + "=" * 70)
    print("测试协议组合场景")
    print("=" * 70)

    print("\n[场景1] 查询Aave V3仓位 (需要 ETH RPC + CoinGecko)")
    print("  模拟调用顺序:")
    print("    1. ETH RPC 查询合约数据")
    print("    2. CoinGecko 获取代币价格")

    start = time.time()
    rate_limiter.wait_if_needed('eth_rpc')
    eth_time = time.time() - start
    print(f"    ETH RPC 调用: {eth_time:.3f}s")

    start = time.time()
    rate_limiter.wait_if_needed('coingecko_api')
    cg_time = time.time() - start
    print(f"    CoinGecko 调用: {cg_time:.3f}s")

    print(f"  ✅ 场景完成")

    print("\n[场景2] 查询Jupiter仓位 (需要 SOL RPC + Jupiter API + CoinGecko)")
    print("  模拟调用顺序:")
    print("    1. SOL RPC 查询代币余额")
    print("    2. Jupiter API 查询交换率")
    print("    3. CoinGecko 获取价格")

    start = time.time()
    rate_limiter.wait_if_needed('sol_rpc')
    sol_time = time.time() - start
    print(f"    SOL RPC 调用: {sol_time:.3f}s")

    start = time.time()
    rate_limiter.wait_if_needed('jupiter_api')
    jup_time = time.time() - start
    print(f"    Jupiter API 调用: {jup_time:.3f}s")

    start = time.time()
    rate_limiter.wait_if_needed('coingecko_api')
    cg_time = time.time() - start
    print(f"    CoinGecko 调用: {cg_time:.3f}s")

    print(f"  ✅ 场景完成")

    print("\n" + "=" * 70)
    print("测试完成!")
    print("=" * 70)
    print("\n💡 提示:")
    print("  - 可以通过Web界面调整各API的频率限制")
    print("  - 访问主页点击 '⏱️ 频率限制' 按钮进行配置")
    print("  - 配置会自动保存到 rate_limit_config.json")


if __name__ == '__main__':
    test_defi_rate_limits()
