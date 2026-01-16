"""
测试API频率限制功能
"""
import time
from rate_limiter import rate_limiter


def test_rate_limiter():
    """测试频率限制器"""
    print("=" * 60)
    print("测试 API 频率限制功能")
    print("=" * 60)

    # 测试1: 检查默认配置
    print("\n[测试1] 检查默认配置...")
    config = rate_limiter.get_config()
    print(f"配置的API数量: {len(config)}")
    for api_type, api_config in list(config.items())[:3]:
        print(f"  - {api_config['name']}: 启用={api_config['enabled']}, 最小间隔={api_config['min_interval']}秒")

    # 测试2: 测试频率限制是否生效
    print("\n[测试2] 测试频率限制是否生效...")
    print("连续调用3次 eth_rpc (最小间隔 0.1秒)...")

    start_time = time.time()
    for i in range(3):
        call_start = time.time()
        rate_limiter.wait_if_needed('eth_rpc')
        elapsed = time.time() - call_start
        print(f"  第 {i+1} 次调用: 等待了 {elapsed:.3f} 秒")

    total_time = time.time() - start_time
    print(f"总耗时: {total_time:.3f} 秒")
    print(f"预期时间: >= 0.2 秒 (2个间隔)")
    print(f"测试结果: {'✅ 通过' if total_time >= 0.2 else '❌ 失败'}")

    # 测试3: 测试禁用的API
    print("\n[测试3] 测试禁用状态...")
    # 临时禁用一个API
    original_enabled = config['eth_rpc']['enabled']
    rate_limiter.update_config('eth_rpc', enabled=False)

    start_time = time.time()
    for i in range(3):
        rate_limiter.wait_if_needed('eth_rpc')
    elapsed = time.time() - start_time

    print(f"禁用后连续3次调用耗时: {elapsed:.3f} 秒")
    print(f"测试结果: {'✅ 通过 (应该几乎没有延迟)' if elapsed < 0.1 else '❌ 失败'}")

    # 恢复原始设置
    rate_limiter.update_config('eth_rpc', enabled=original_enabled)

    # 测试4: 测试更新配置
    print("\n[测试4] 测试更新配置...")
    success = rate_limiter.update_config('test_api', enabled=True, min_interval=0.5)
    if not success:
        print("  创建新API配置... (这是预期的，因为test_api不在默认配置中)")

    # 更新现有配置
    success = rate_limiter.update_config('eth_rpc', min_interval=0.05)
    print(f"  更新 eth_rpc 的最小间隔: {'✅ 成功' if success else '❌ 失败'}")

    # 测试5: 测试不同API类型
    print("\n[测试5] 测试不同API类型...")
    api_types = ['eth_rpc', 'sol_rpc', 'kamino_api']

    for api_type in api_types:
        api_config = config.get(api_type, {})
        min_interval = api_config.get('min_interval', 0)
        print(f"  {api_config.get('name', api_type)}: 最小间隔 {min_interval}秒")

        start_time = time.time()
        rate_limiter.wait_if_needed(api_type)
        rate_limiter.wait_if_needed(api_type)
        elapsed = time.time() - start_time

        expected = min_interval if api_config.get('enabled', True) else 0
        status = '✅' if elapsed >= expected else '❌'
        print(f"    实际间隔: {elapsed:.3f}秒, 预期: >={expected:.3f}秒 {status}")

    print("\n" + "=" * 60)
    print("测试完成!")
    print("=" * 60)


if __name__ == '__main__':
    test_rate_limiter()
