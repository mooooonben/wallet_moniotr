# API 频率限制配置说明

## 功能概述

本系统实现了一个灵活的API频率限制配置功能，可以通过Web界面控制各种API的请求频率，防止超过API提供商的速率限制。

## 功能特点

- ✅ 支持多种API类型的独立配置
- ✅ 可视化的Web界面配置
- ✅ 配置持久化保存
- ✅ 线程安全的频率控制
- ✅ 可以启用/禁用每个API的频率限制
- ✅ 灵活的最小请求间隔设置（精确到0.1秒）

## 支持的API类型

| API类型 | 默认最小间隔 | 说明 |
|---------|-------------|------|
| ETH RPC | 0.1秒 | Ethereum RPC节点请求 |
| SOL RPC | 0.1秒 | Solana RPC节点请求 |
| APT RPC | 0.1秒 | Aptos RPC节点请求 |
| Kamino API | 0.5秒 | Kamino Finance API |
| Jupiter API | 0.5秒 | Jupiter API |
| CoinGecko API | 1.0秒 | CoinGecko价格API |
| Etherscan API | 0.2秒 | Etherscan API |
| External API | 0.5秒 | 其他外部API的通用限制 |

## 如何使用

### 1. 通过Web界面配置

1. 启动应用后，访问主页
2. 点击页面顶部的 "⏱️ 频率限制" 按钮
3. 在弹出的配置面板中：
   - 使用开关按钮启用/禁用每个API的频率限制
   - 调整最小请求间隔（秒）
4. 点击 "💾 保存配置" 按钮保存更改
5. 如需恢复默认设置，点击 "🔄 恢复默认" 按钮

### 2. 通过API接口配置

#### 获取当前配置
```bash
curl http://localhost:5000/api/rate-limit/config
```

#### 更新配置
```bash
curl -X POST http://localhost:5000/api/rate-limit/config \
  -H "Content-Type: application/json" \
  -d '{
    "config": {
      "eth_rpc": {
        "name": "Ethereum RPC",
        "enabled": true,
        "min_interval": 0.2,
        "description": "ETH链RPC节点请求限制"
      },
      "kamino_api": {
        "name": "Kamino API",
        "enabled": true,
        "min_interval": 1.0,
        "description": "Kamino Finance API请求限制"
      }
    }
  }'
```

#### 重置为默认配置
```bash
curl -X POST http://localhost:5000/api/rate-limit/config/reset
```

### 3. 在代码中使用

如果需要为新的API添加频率限制，可以这样做：

```python
from rate_limiter import rate_limiter

def my_api_function():
    # 应用频率限制
    rate_limiter.wait_if_needed('kamino_api')

    # 执行API调用
    response = requests.get('https://api.example.com/data')
    return response.json()
```

## 配置文件

配置保存在项目根目录的 `rate_limit_config.json` 文件中。该文件会在首次保存配置时自动创建。

## 工作原理

1. **频率控制**: 系统会记录每个API类型的最后一次调用时间
2. **自动等待**: 如果距离上次调用的时间不足最小间隔，系统会自动等待
3. **线程安全**: 使用线程锁确保并发请求时的安全性
4. **持久化**: 配置保存在JSON文件中，重启应用后配置依然有效

## 注意事项

1. **最小间隔设置**: 建议根据API提供商的速率限制文档来设置合理的间隔
2. **性能影响**: 启用频率限制会增加API调用的等待时间，请根据实际需求调整
3. **禁用限制**: 如果某个API没有速率限制，可以将其禁用或设置很小的间隔（如0.01秒）
4. **配置备份**: 建议定期备份 `rate_limit_config.json` 文件

## 常见问题

### Q: 如何知道应该设置多少秒的间隔？
A: 查看API提供商的文档。例如：
- 免费的RPC节点通常限制为 1-10 请求/秒
- Kamino/Jupiter等DeFi API可能限制为 2-5 请求/秒
- CoinGecko免费版限制为 10-50 请求/分钟

### Q: 修改配置后需要重启应用吗？
A: 不需要。配置会立即生效。

### Q: 如果API调用失败，频率限制会重试吗？
A: 频率限制只控制请求间隔，不负责重试逻辑。建议在业务代码中实现重试机制。

### Q: 可以为同一个API设置不同的限制吗？
A: 目前每个API类型只能设置一个统一的限制。如需更细粒度的控制，可以添加新的API类型。

## 技术细节

- **实现文件**: `rate_limiter.py`
- **配置存储**: `rate_limit_config.json`
- **API端点**: `/api/rate-limit/config` (GET/POST)
- **前端界面**: `templates/index.html`
- **应用位置**: `chains/eth.py`, `chains/sol.py`, `app.py`
