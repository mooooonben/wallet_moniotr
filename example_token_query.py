#!/usr/bin/env python3
"""
多链钱包余额监控工具 - DeFi 代币查询示例
"""
import requests
import json


# API 基础 URL
BASE_URL = "http://localhost:5000"


def query_token_balance(chain: str, address: str, token: str):
    """
    查询代币余额

    Args:
        chain: 链类型 (ETH/SOL/APT)
        address: 钱包地址
        token: 代币符号 (如 USDT, AAVE, JUP 等)
    """
    url = f"{BASE_URL}/api/balance"
    payload = {
        "chain": chain,
        "address": address,
        "token": token
    }

    print(f"\n查询 {chain} 链上的 {token} 代币余额...")
    print(f"地址: {address[:20]}...")

    try:
        response = requests.post(url, json=payload)
        data = response.json()

        if data.get('success'):
            print(f"✓ 代币: {data.get('token_name', 'Unknown')} ({data['token_symbol']})")
            print(f"  余额: {data['balance']} {data['unit']}")
            if 'token_address' in data:
                print(f"  合约: {data['token_address'][:20]}...")
            if 'mint_address' in data:
                print(f"  Mint: {data['mint_address'][:20]}...")
        else:
            print(f"✗ 错误: {data.get('error')}")

        return data

    except Exception as e:
        print(f"✗ 请求失败: {e}")
        return None


def get_supported_tokens(chain: str = None):
    """
    获取支持的代币列表

    Args:
        chain: 可选，指定链类型
    """
    url = f"{BASE_URL}/api/supported_tokens"
    if chain:
        url += f"?chain={chain}"

    try:
        response = requests.get(url)
        data = response.json()

        if data.get('success'):
            if chain:
                print(f"\n{chain} 链支持的代币:")
                tokens = data.get('tokens', {})
                for symbol, info in tokens.items():
                    print(f"  - {symbol}: {info['name']}")
            else:
                print("\n所有支持的代币:")
                all_tokens = data.get('tokens', {})
                for chain_name, token_list in all_tokens.items():
                    print(f"\n  {chain_name} 链: {', '.join(token_list)}")

        return data

    except Exception as e:
        print(f"✗ 请求失败: {e}")
        return None


def query_batch_tokens(wallets: list):
    """
    批量查询多个代币余额

    Args:
        wallets: 钱包列表，包含 chain, address, token
    """
    url = f"{BASE_URL}/api/batch"
    payload = {"wallets": wallets}

    print(f"\n批量查询 {len(wallets)} 个代币...")

    try:
        response = requests.post(url, json=payload)
        data = response.json()

        if data.get('success'):
            print(f"✓ 成功查询 {data['total']} 个钱包\n")

            for i, result in enumerate(data['results'], 1):
                if result.get('success'):
                    token_name = result.get('token_symbol', result.get('unit', '?'))
                    print(f"{i}. [{result['chain']}] {token_name}")
                    print(f"   余额: {result['balance']} {result.get('unit', '')}")
                else:
                    print(f"{i}. [{result.get('chain', '?')}] 查询失败")
                    print(f"   错误: {result.get('error')}")
        else:
            print(f"✗ 错误: {data.get('error')}")

        return data

    except Exception as e:
        print(f"✗ 请求失败: {e}")
        return None


if __name__ == "__main__":
    print("=" * 60)
    print("多链钱包余额监控工具 - DeFi 代币查询示例")
    print("=" * 60)

    # 1. 查看支持的代币
    get_supported_tokens()

    # 2. 查询 Ethereum 上的 USDT
    # 使用 Vitalik 的地址作为示例
    query_token_balance(
        chain="ETH",
        address="0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
        token="USDT"
    )

    # 3. 查询 Ethereum 上的 AAVE
    query_token_balance(
        chain="ETH",
        address="0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
        token="AAVE"
    )

    # 4. 查询 Solana 上的 USDC
    query_token_balance(
        chain="SOL",
        address="SysvarC1ock11111111111111111111111111111111",
        token="USDC"
    )

    # 5. 查询 Solana 上的 JUP (Jupiter)
    # 注意：这是一个示例地址，可能没有余额
    query_token_balance(
        chain="SOL",
        address="DYw8jCTfwHNRJhhmFcbXvVDTqWMEVFBX6ZKUmG5CNSKK",
        token="JUP"
    )

    # 6. 批量查询多个 DeFi 代币
    print("\n" + "=" * 60)
    print("批量查询示例")
    print("=" * 60)

    wallets = [
        # Ethereum DeFi 代币
        {
            "chain": "ETH",
            "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "token": "USDT"
        },
        {
            "chain": "ETH",
            "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "token": "USDC"
        },
        {
            "chain": "ETH",
            "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
            "token": "AAVE"
        },
        # Solana DeFi 代币
        {
            "chain": "SOL",
            "address": "DYw8jCTfwHNRJhhmFcbXvVDTqWMEVFBX6ZKUmG5CNSKK",
            "token": "USDC"
        },
        {
            "chain": "SOL",
            "address": "DYw8jCTfwHNRJhhmFcbXvVDTqWMEVFBX6ZKUmG5CNSKK",
            "token": "JUP"
        },
        # 原生代币（不指定 token）
        {
            "chain": "ETH",
            "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
        },
        {
            "chain": "SOL",
            "address": "DYw8jCTfwHNRJhhmFcbXvVDTqWMEVFBX6ZKUmG5CNSKK"
        }
    ]

    query_batch_tokens(wallets)

    print("\n" + "=" * 60)
    print("示例完成！")
    print("=" * 60)
    print("\n提示：")
    print("- 支持的 Ethereum DeFi 代币: AAVE, UNI, COMP, MKR, CRV, SNX 等")
    print("- 支持的 Solana DeFi 代币: JUP, KMNO, ORCA, RAY, BONK 等")
    print("- 支持的稳定币: USDT, USDC, DAI")
    print("- 可以在 tokens_config.py 中添加更多代币配置")
