"""
API频率限制管理模块
"""
import time
import json
import os
from threading import Lock
from typing import Dict, Optional


class RateLimiter:
    """API频率限制器"""

    def __init__(self):
        self.config_file = 'rate_limit_config.json'
        self.locks: Dict[str, Lock] = {}
        self.last_call_times: Dict[str, float] = {}
        self.config: Dict[str, dict] = self.load_config()

    def load_config(self) -> Dict[str, dict]:
        """从配置文件加载频率限制配置"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"加载频率限制配置失败: {e}")

        # 返回默认配置
        return self.get_default_config()

    def save_config(self, config: Dict[str, dict]) -> bool:
        """保存频率限制配置到文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, indent=2, ensure_ascii=False)
            self.config = config
            return True
        except Exception as e:
            print(f"保存频率限制配置失败: {e}")
            return False

    @staticmethod
    def get_default_config() -> Dict[str, dict]:
        """获取默认频率限制配置"""
        return {
            'eth_rpc': {
                'name': 'Ethereum RPC',
                'enabled': True,
                'min_interval': 0.1,  # 最小请求间隔（秒）
                'description': 'ETH链RPC节点请求限制'
            },
            'sol_rpc': {
                'name': 'Solana RPC',
                'enabled': True,
                'min_interval': 0.1,
                'description': 'SOL链RPC节点请求限制'
            },
            'apt_rpc': {
                'name': 'Aptos RPC',
                'enabled': True,
                'min_interval': 0.1,
                'description': 'APT链RPC节点请求限制'
            },
            'kamino_api': {
                'name': 'Kamino API',
                'enabled': True,
                'min_interval': 0.5,
                'description': 'Kamino Finance API请求限制'
            },
            'jupiter_api': {
                'name': 'Jupiter API',
                'enabled': True,
                'min_interval': 0.5,
                'description': 'Jupiter API请求限制'
            },
            'coingecko_api': {
                'name': 'CoinGecko API',
                'enabled': True,
                'min_interval': 1.0,
                'description': 'CoinGecko价格API请求限制'
            },
            'etherscan_api': {
                'name': 'Etherscan API',
                'enabled': True,
                'min_interval': 0.2,
                'description': 'Etherscan API请求限制'
            },
            'external_api': {
                'name': '其他外部API',
                'enabled': True,
                'min_interval': 0.5,
                'description': '其他外部API的通用限制'
            },
            'cosmos_api': {
                'name': 'Cosmos/Osmosis API',
                'enabled': True,
                'min_interval': 0.3,
                'description': 'Cosmos生态(Osmosis)API请求限制'
            }
        }

    def get_lock(self, api_type: str) -> Lock:
        """获取指定API类型的锁"""
        if api_type not in self.locks:
            self.locks[api_type] = Lock()
        return self.locks[api_type]

    def wait_if_needed(self, api_type: str) -> None:
        """如果需要，等待直到可以进行下一次API调用"""
        # 如果API类型不在配置中，使用默认配置
        if api_type not in self.config:
            api_type = 'external_api'

        api_config = self.config.get(api_type, {})

        # 如果未启用频率限制，直接返回
        if not api_config.get('enabled', True):
            return

        min_interval = api_config.get('min_interval', 0.5)

        # 获取该API的锁
        lock = self.get_lock(api_type)

        with lock:
            # 获取上次调用时间
            last_call = self.last_call_times.get(api_type, 0)
            current_time = time.time()
            elapsed = current_time - last_call

            # 如果距离上次调用时间不足最小间隔，则等待
            if elapsed < min_interval:
                wait_time = min_interval - elapsed
                time.sleep(wait_time)

            # 更新最后调用时间
            self.last_call_times[api_type] = time.time()

    def get_config(self) -> Dict[str, dict]:
        """获取当前配置"""
        return self.config

    def update_config(self, api_type: str, enabled: bool = None, min_interval: float = None) -> bool:
        """更新特定API的配置"""
        if api_type not in self.config:
            return False

        if enabled is not None:
            self.config[api_type]['enabled'] = enabled

        if min_interval is not None:
            self.config[api_type]['min_interval'] = max(0, min_interval)

        return self.save_config(self.config)


# 全局频率限制器实例
rate_limiter = RateLimiter()


def rate_limit(api_type: str):
    """
    装饰器：为函数添加频率限制

    Args:
        api_type: API类型（如 'eth_rpc', 'sol_rpc', 'kamino_api' 等）

    Example:
        @rate_limit('eth_rpc')
        def get_eth_balance(address):
            ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            rate_limiter.wait_if_needed(api_type)
            return func(*args, **kwargs)
        return wrapper
    return decorator
