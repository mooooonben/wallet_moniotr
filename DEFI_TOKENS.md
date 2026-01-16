# DeFi 代币查询指南

本工具支持查询多条链上的 DeFi 资产和代币余额。

## 支持的代币

### Ethereum (ETH)

#### DeFi 协议代币
- **AAVE** - Aave 借贷协议代币
- **UNI** - Uniswap 去中心化交易所
- **COMP** - Compound 借贷协议
- **MKR** - MakerDAO 稳定币协议
- **SNX** - Synthetix 合成资产协议
- **CRV** - Curve Finance 稳定币交易

#### 稳定币
- **USDT** - Tether USD
- **USDC** - USD Coin
- **DAI** - Dai 稳定币

#### Wrapped 代币
- **WETH** - Wrapped Ether
- **WBTC** - Wrapped Bitcoin

### Solana (SOL)

#### DeFi 协议代币
- **JUP** - Jupiter 聚合交易协议
- **KMNO** - Kamino Finance 借贷协议
- **ORCA** - Orca 去中心化交易所
- **RAY** - Raydium 自动做市商
- **BONK** - Bonk 社区代币

#### 稳定币
- **USDC** - USD Coin (SPL)
- **USDT** - Tether USD (SPL)

### Aptos (APT)

#### Wrapped 代币（通过 Wormhole 桥接）
- **USDC** - USD Coin (Wormhole)
- **USDT** - Tether USD (Wormhole)
- **WETH** - Wrapped Ether (Wormhole)

## API 使用方法

### 1. 查询单个代币余额

```bash
curl -X POST http://localhost:5000/api/balance \
  -H "Content-Type: application/json" \
  -d '{
    "chain": "ETH",
    "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
    "token": "AAVE"
  }'
```

**响应示例：**
```json
{
  "success": true,
  "chain": "ETH",
  "token_type": "ERC-20",
  "token_name": "Aave Token",
  "token_symbol": "AAVE",
  "token_address": "0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9",
  "decimals": 18,
  "address": "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
  "balance": 123.456789,
  "balance_raw": "123456789000000000000",
  "unit": "AAVE",
  "block_height": 18500000
}
```

### 2. 批量查询多个代币

```bash
curl -X POST http://localhost:5000/api/batch \
  -H "Content-Type: application/json" \
  -d '{
    "wallets": [
      {"chain": "ETH", "address": "0x...", "token": "USDT"},
      {"chain": "SOL", "address": "...", "token": "JUP"},
      {"chain": "ETH", "address": "0x...", "token": "AAVE"}
    ]
  }'
```

### 3. 查看支持的代币列表

```bash
# 查看所有链的代币
curl http://localhost:5000/api/supported_tokens

# 查看特定链的代币
curl http://localhost:5000/api/supported_tokens?chain=ETH
```

## Python 示例

```python
import requests

# 查询 Ethereum 上的 AAVE 代币余额
response = requests.post('http://localhost:5000/api/balance', json={
    'chain': 'ETH',
    'address': '0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045',
    'token': 'AAVE'
})

data = response.json()
if data['success']:
    print(f"AAVE 余额: {data['balance']} {data['unit']}")

# 查询 Solana 上的 JUP 代币余额
response = requests.post('http://localhost:5000/api/balance', json={
    'chain': 'SOL',
    'address': 'DYw8jCTfwHNRJhhmFcbXvVDTqWMEVFBX6ZKUmG5CNSKK',
    'token': 'JUP'
})

data = response.json()
if data['success']:
    print(f"JUP 余额: {data['balance']} {data['unit']}")
```

## 添加自定义代币

你可以在 `tokens_config.py` 文件中添加自定义代币配置。

### Ethereum ERC-20 代币

```python
# 在 ETH_TOKENS 字典中添加
"YOUR_TOKEN": {
    "name": "Your Token Name",
    "symbol": "YOUR",
    "decimals": 18,
    "address": "0x合约地址",
    "type": "erc20"
}
```

### Solana SPL 代币

```python
# 在 SOL_TOKENS 字典中添加
"YOUR_TOKEN": {
    "name": "Your Token Name",
    "symbol": "YOUR",
    "decimals": 9,
    "mint": "Mint地址",
    "type": "spl"
}
```

### Aptos Coin

```python
# 在 APT_TOKENS 字典中添加
"YOUR_TOKEN": {
    "name": "Your Token Name",
    "symbol": "YOUR",
    "decimals": 8,
    "type_tag": "0x...::module::Type",
    "type": "coin"
}
```

## 注意事项

1. **代币地址准确性**：确保使用正确的代币合约地址，错误的地址可能导致查询失败
2. **代币精度**：不同代币的 decimals 不同，查询结果已自动转换为可读格式
3. **余额为 0**：如果钱包未持有该代币或未创建代币账户，余额将显示为 0
4. **RPC 限制**：使用公共 RPC 节点可能有请求频率限制，建议使用付费节点

## 常见 DeFi 使用场景

### 1. 监控借贷协议资产
```python
# 查询 Aave 代币余额
query_balance(chain="ETH", address="0x...", token="AAVE")

# 查询 Compound 代币余额
query_balance(chain="ETH", address="0x...", token="COMP")

# 查询 Kamino 代币余额
query_balance(chain="SOL", address="...", token="KMNO")
```

### 2. 监控 DEX 代币
```python
# Uniswap
query_balance(chain="ETH", address="0x...", token="UNI")

# Jupiter (Solana)
query_balance(chain="SOL", address="...", token="JUP")

# Orca (Solana)
query_balance(chain="SOL", address="...", token="ORCA")
```

### 3. 监控稳定币
```python
# 查询多个稳定币余额
wallets = [
    {"chain": "ETH", "address": "0x...", "token": "USDT"},
    {"chain": "ETH", "address": "0x...", "token": "USDC"},
    {"chain": "ETH", "address": "0x...", "token": "DAI"},
    {"chain": "SOL", "address": "...", "token": "USDC"},
]
batch_query(wallets)
```

## 获取最新代币信息

- **Ethereum**: [Etherscan](https://etherscan.io/tokens)
- **Solana**: [Solscan](https://solscan.io/tokens)
- **Aptos**: [Aptos Explorer](https://explorer.aptoslabs.com/)

## 支持

如有问题或需要添加更多代币支持，请创建 Issue。
