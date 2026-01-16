# 多链钱包余额监控工具

一个支持 Ethereum (ETH)、Solana (SOL)、Aptos (APT) 三条主流区块链的钱包余额查询工具，**支持 DeFi 资产和代币查询**，提供友好的 Web 界面和 REST API。

## 功能特性

- ✅ 支持三条主流区块链：ETH、SOL、APT
- ✅ **支持 DeFi 代币查询**：AAVE、UNI、JUP、KAMINO、USDT、USDC 等
- ✅ **ERC-20 代币余额查询**（Ethereum）
- ✅ **SPL 代币余额查询**（Solana）
- ✅ **Coin 资源余额查询**（Aptos）
- ✅ 友好的 Web 用户界面
- ✅ RESTful API 支持
- ✅ 单个查询和批量查询两种模式
- ✅ 实时余额显示
- ✅ 区块高度信息
- ✅ 响应式设计，支持移动端
- ✅ 可扩展的代币配置

## 技术栈

- **后端**: Python 3.8+, Flask
- **区块链库**:
  - Ethereum: web3.py
  - Solana: solana-py
  - Aptos: aptos-sdk
- **前端**: HTML5, CSS3, JavaScript (原生)

## 安装步骤

### 1. 克隆或进入项目目录

```bash
cd wallet_monitor
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

或使用虚拟环境（推荐）：

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

### 3. 配置环境变量（可选）

复制环境变量示例文件：

```bash
cp .env.example .env
```

编辑 `.env` 文件来配置自定义 RPC 节点：

```env
# RPC 节点配置（可选，使用默认公共节点）
ETH_RPC_URL=https://eth.llamarpc.com
SOL_RPC_URL=https://api.mainnet-beta.solana.com
APT_RPC_URL=https://fullnode.mainnet.aptoslabs.com/v1

# Web 服务配置
HOST=0.0.0.0
PORT=5000
DEBUG=False
```

## 使用方法

### 启动 Web 服务

```bash
python3 app.py
```

服务启动后，访问：http://localhost:5000

### Web 界面使用

1. **单个查询模式**
   - 选择区块链类型（ETH/SOL/APT）
   - 输入钱包地址
   - 点击"查询余额"按钮

2. **批量查询模式**
   - 点击"批量查询"标签
   - 为每个钱包选择链类型并输入地址
   - 点击 "+" 添加更多钱包
   - 点击"批量查询"按钮

### DeFi 代币查询

本工具支持查询链上的 DeFi 资产，包括但不限于：

- **Ethereum**: AAVE, UNI, COMP, MKR, CRV, SNX, USDT, USDC, DAI, WETH, WBTC
- **Solana**: JUP, KMNO (Kamino), ORCA, RAY, BONK, USDC, USDT
- **Aptos**: USDC, USDT, WETH (通过 Wormhole 桥接)

运行示例脚本查看 DeFi 代币查询：

```bash
python3 example_token_query.py
```

查看完整的代币列表和配置：

```bash
# 查看所有支持的代币
curl http://localhost:5000/api/supported_tokens

# 查看特定链的代币
curl http://localhost:5000/api/supported_tokens?chain=ETH
```

详细的 DeFi 代币查询文档请参考：[DEFI_TOKENS.md](DEFI_TOKENS.md)

## API 文档

### 1. 查询单个钱包余额（原生代币）

**请求**

```http
POST /api/balance
Content-Type: application/json

{
  "chain": "ETH",
  "address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
}
```

**响应**

```json
{
  "success": true,
  "chain": "ETH",
  "address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "balance": 1.234567,
  "balance_raw": "1234567000000000000",
  "unit": "ETH",
  "block_height": 18500000,
  "rpc_url": "https://eth.llamarpc.com"
}
```

### 2. 查询 DeFi 代币余额

**查询 Ethereum ERC-20 代币（AAVE）**

```http
POST /api/balance
Content-Type: application/json

{
  "chain": "ETH",
  "address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "token": "AAVE"
}
```

**响应**

```json
{
  "success": true,
  "chain": "ETH",
  "token_type": "ERC-20",
  "token_name": "Aave Token",
  "token_symbol": "AAVE",
  "token_address": "0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9",
  "decimals": 18,
  "address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "balance": 123.456789,
  "balance_raw": "123456789000000000000",
  "unit": "AAVE",
  "block_height": 18500000
}
```

**查询 Solana SPL 代币（JUP）**

```http
POST /api/balance
Content-Type: application/json

{
  "chain": "SOL",
  "address": "DYw8jCTfwHNRJhhmFcbXvVDTqWMEVFBX6ZKUmG5CNSKK",
  "token": "JUP"
}
```

**响应**

```json
{
  "success": true,
  "chain": "SOL",
  "token_type": "SPL",
  "token_name": "Jupiter",
  "token_symbol": "JUP",
  "mint_address": "JUPyiwrYJFskUPiHa7hkeR8VUtAeFoSYbKedZNsDvCN",
  "decimals": 6,
  "address": "DYw8jCTfwHNRJhhmFcbXvVDTqWMEVFBX6ZKUmG5CNSKK",
  "balance": 1000.5,
  "balance_raw": "1000500000",
  "unit": "JUP",
  "slot": 250000000
}
```

### 3. 批量查询钱包余额（支持混合查询）

**请求**

```http
POST /api/batch
Content-Type: application/json

{
  "wallets": [
    {"chain": "ETH", "address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"},
    {"chain": "SOL", "address": "DYw8jCTfwHNRJhhmFcbXvVDTqWMEVFBX6ZKUmG5CNSKK"},
    {"chain": "APT", "address": "0x1"}
  ]
}
```

**响应**

```json
{
  "success": true,
  "total": 3,
  "results": [
    {
      "success": true,
      "chain": "ETH",
      "address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
      "balance": 1.234567,
      "unit": "ETH",
      ...
    },
    ...
  ]
}
```

### 3. 获取支持的链列表

**请求**

```http
GET /api/supported_chains
```

**响应**

```json
{
  "success": true,
  "chains": {
    "ETH": "Ethereum",
    "SOL": "Solana",
    "APT": "Aptos"
  }
}
```

## 项目结构

```
wallet_monitor/
├── app.py                 # Flask Web 服务主程序
├── config.py              # 配置文件
├── requirements.txt       # Python 依赖
├── .env.example          # 环境变量示例
├── README.md             # 项目说明文档
├── chains/               # 区块链查询模块
│   ├── __init__.py
│   ├── eth.py           # Ethereum 查询
│   ├── sol.py           # Solana 查询
│   └── apt.py           # Aptos 查询
├── templates/            # HTML 模板
│   └── index.html       # 主页面
└── static/               # 静态资源（可选）
```

## 地址格式说明

### Ethereum (ETH)
- 格式: `0x` 开头的 42 位十六进制字符串
- 示例: `0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb`

### Solana (SOL)
- 格式: Base58 编码的公钥，32-44 个字符
- 示例: `DYw8jCTfwHNRJhhmFcbXvVDTqWMEVFBX6ZKUmG5CNSKK`

### Aptos (APT)
- 格式: `0x` 开头的十六进制字符串（会自动补齐到 66 位）
- 示例: `0x1` 或 `0x0000000000000000000000000000000000000000000000000000000000000001`

## 常见问题

### Q: 为什么查询失败？

A: 可能的原因：
1. 地址格式不正确
2. RPC 节点连接失败（尝试更换节点）
3. 网络连接问题

### Q: 如何使用自己的 RPC 节点？

A: 编辑 `.env` 文件，修改对应的 RPC URL：

```env
ETH_RPC_URL=https://your-eth-node.com
SOL_RPC_URL=https://your-sol-node.com
APT_RPC_URL=https://your-apt-node.com
```

### Q: 支持测试网吗？

A: 当前版本使用主网 RPC。要使用测试网，请在 `.env` 文件中配置测试网的 RPC URL。

### Q: 查询速度慢怎么办？

A: 可以：
1. 使用付费的 RPC 节点服务（如 Infura, Alchemy, QuickNode）
2. 部署自己的节点
3. 使用地理位置更近的 RPC 节点

## 注意事项

1. **公共 RPC 限制**: 默认使用的公共 RPC 节点可能有请求频率限制
2. **隐私**: 本工具只查询余额，不涉及私钥，完全安全
3. **精度**: 余额显示保留 6 位小数
4. **生产环境**: 建议使用付费 RPC 服务以获得更好的稳定性

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题，请创建 Issue 或联系开发者。
