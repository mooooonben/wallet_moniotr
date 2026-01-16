"""
测试 JLP 价格获取
"""
import requests

def test_jlp_price_apis():
    """测试各种可能的 JLP 价格 API"""

    print("="*60)
    print("测试 JLP 价格 API")
    print("="*60)

    # 测试1: Jupiter Perps API
    print("\n1. 测试 Jupiter Perps API (原代码使用的)")
    try:
        url = "https://perps-api.jup.ag/v1/pool-info"
        response = requests.get(url, timeout=10)
        print(f"   状态码: {response.status_code}")
        print(f"   响应: {response.text[:200]}")
        if response.status_code == 200:
            data = response.json()
            print(f"   完整数据: {data}")
    except Exception as e:
        print(f"   错误: {e}")

    # 测试2: Jupiter Stats API
    print("\n2. 测试 Jupiter Stats API")
    try:
        url = "https://stats.jup.ag/stats/token"
        response = requests.get(url, timeout=10)
        print(f"   状态码: {response.status_code}")
        print(f"   响应: {response.text[:200]}")
    except Exception as e:
        print(f"   错误: {e}")

    # 测试3: Jupiter Price API v6
    print("\n3. 测试 Jupiter Price API v6")
    try:
        url = "https://api.jup.ag/price/v2?ids=27G8MtK7VtTcCHkpASjSDdkWWYfoqT6ggEuKidVJidD4"
        response = requests.get(url, timeout=10)
        print(f"   状态码: {response.status_code}")
        print(f"   响应: {response.text[:500]}")
        if response.status_code == 200:
            data = response.json()
            print(f"   完整数据: {data}")
            if 'data' in data:
                jlp_data = data['data'].get('27G8MtK7VtTcCHkpASjSDdkWWYfoqT6ggEuKidVJidD4')
                if jlp_data:
                    price = jlp_data.get('price')
                    print(f"   ✅ JLP 价格: ${price}")
    except Exception as e:
        print(f"   错误: {e}")

    # 测试4: CoinGecko API
    print("\n4. 测试 CoinGecko API")
    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=jupiter-perpetuals-liquidity-provider-token&vs_currencies=usd"
        response = requests.get(url, timeout=10)
        print(f"   状态码: {response.status_code}")
        print(f"   响应: {response.text}")
        if response.status_code == 200:
            data = response.json()
            if 'jupiter-perpetuals-liquidity-provider-token' in data:
                price = data['jupiter-perpetuals-liquidity-provider-token']['usd']
                print(f"   ✅ JLP 价格: ${price}")
    except Exception as e:
        print(f"   错误: {e}")

    # 测试5: Birdeye API
    print("\n5. 测试 Birdeye API")
    try:
        url = "https://public-api.birdeye.so/public/price?address=27G8MtK7VtTcCHkpASjSDdkWWYfoqT6ggEuKidVJidD4"
        response = requests.get(url, timeout=10)
        print(f"   状态码: {response.status_code}")
        print(f"   响应: {response.text[:200]}")
        if response.status_code == 200:
            data = response.json()
            if 'data' in data:
                price = data['data'].get('value')
                print(f"   ✅ JLP 价格: ${price}")
    except Exception as e:
        print(f"   错误: {e}")

    # 测试6: 手动计算验证
    print("\n6. 手动计算验证")
    print(f"   用户数据: 5453 JLP ≈ $27,000")
    expected_price = 27000 / 5453
    print(f"   预期单价: ${expected_price:.2f}")

    print("\n" + "="*60)

if __name__ == '__main__':
    test_jlp_price_apis()
