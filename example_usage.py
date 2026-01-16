#!/usr/bin/env python3
"""
多链钱包余额监控工具 - API 使用示例
"""
import requests
import json


# API 基础 URL
BASE_URL = "http://localhost:5000"


def query_single_balance(chain: str, address: str):
    """
    查询单个钱包余额

    Args:
        chain: 链类型 (ETH/SOL/APT)
        address: 钱包地址
    """
    url = f"{BASE_URL}/api/balance"
    payload = {
        "chain": chain,
        "address": address
    }

    print(f"\n查询 {chain} 链地址余额...")
    print(f"地址: {address}")

    try:
        response = requests.post(url, json=payload)
        data = response.json()

        if data.get('success'):
            print(f"✓ 余额: {data['balance']} {data['unit']}")
            print(f"  区块高度: {data.get('block_height', data.get('slot', 'N/A'))}")
        else:
            print(f"✗ 错误: {data.get('error')}")

        return data

    except Exception as e:
        print(f"✗ 请求失败: {e}")
        return None


def query_batch_balance(wallets: list):
    """
    批量查询钱包余额

    Args:
        wallets: 钱包列表，格式 [{"chain": "ETH", "address": "0x..."}, ...]
    """
    url = f"{BASE_URL}/api/batch"
    payload = {"wallets": wallets}

    print(f"\n批量查询 {len(wallets)} 个钱包...")

    try:
        response = requests.post(url, json=payload)
        data = response.json()

        if data.get('success'):
            print(f"✓ 成功查询 {data['total']} 个钱包\n")

            for i, result in enumerate(data['results'], 1):
                if result.get('success'):
                    print(f"{i}. [{result['chain']}] {result['address'][:20]}...")
                    print(f"   余额: {result['balance']} {result['unit']}")
                else:
                    print(f"{i}. [{result.get('chain', '?')}] 查询失败")
                    print(f"   错误: {result.get('error')}")
        else:
            print(f"✗ 错误: {data.get('error')}")

        return data

    except Exception as e:
        print(f"✗ 请求失败: {e}")
        return None


def get_supported_chains():
    """获取支持的链列表"""
    url = f"{BASE_URL}/api/supported_chains"

    try:
        response = requests.get(url)
        data = response.json()

        if data.get('success'):
            print("\n支持的区块链:")
            for code, name in data['chains'].items():
                print(f"  - {code}: {name}")

        return data

    except Exception as e:
        print(f"✗ 请求失败: {e}")
        return None


if __name__ == "__main__":
    print("=" * 50)
    print("多链钱包余额监控工具 - API 使用示例")
    print("=" * 50)

    # 1. 获取支持的链
    get_supported_chains()

    # 2. 查询单个钱包 - Ethereum
    # 这是 Vitalik 的地址作为示例
    query_single_balance(
        chain="ETH",
        address="0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
    )

    # 3. 查询单个钱包 - Solana
    # Solana Foundation 地址示例
    query_single_balance(
        chain="SOL",
        address="SysvarC1ock11111111111111111111111111111111"
    )

    # 4. 查询单个钱包 - Aptos
    query_single_balance(
        chain="APT",
        address="0x1"
    )

    # 5. 批量查询多个钱包
    wallets = [
        {"chain": "ETH", "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"},
        {"chain": "SOL", "address": "SysvarC1ock11111111111111111111111111111111"},
        {"chain": "APT", "address": "0x1"}
    ]

    query_batch_balance(wallets)

    print("\n" + "=" * 50)
    print("示例完成！")
    print("=" * 50)
