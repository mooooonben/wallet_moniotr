"""
多链钱包监控配置文件
"""
import os
from dotenv import load_dotenv

load_dotenv()

# RPC 节点配置
ETH_RPC_URL = os.getenv('ETH_RPC_URL', 'https://eth.llamarpc.com')
SOL_RPC_URL = os.getenv('SOL_RPC_URL', 'https://api.mainnet-beta.solana.com')
APT_RPC_URL = os.getenv('APT_RPC_URL', 'https://fullnode.mainnet.aptoslabs.com/v1')
COSMOS_LCD_URL = os.getenv('COSMOS_LCD_URL', 'https://lcd.osmosis.zone')
COSMOS_RPC_URL = os.getenv('COSMOS_RPC_URL', 'https://rpc.osmosis.zone')

# Flask 配置
HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', 5000))
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'

# 支持的链
SUPPORTED_CHAINS = {
    'ETH': 'Ethereum',
    'SOL': 'Solana',
    'APT': 'Aptos',
    'COSMOS': 'Cosmos (Auto-detect)',
    'OSMOSIS': 'Osmosis',
    'DYDX': 'dYdX'
}

# Cosmos 生态网络配置
COSMOS_NETWORKS = {
    'osmosis': {
        'name': 'Osmosis',
        'lcd_url': 'https://lcd.osmosis.zone',
        'address_prefix': 'osmo1',
        'native_denom': 'uosmo',
        'native_symbol': 'OSMO'
    },
    'dydx': {
        'name': 'dYdX',
        'lcd_url': 'https://dydx-lcd.publicnode.com',
        'address_prefix': 'dydx1',
        'native_denom': 'adydx',
        'native_symbol': 'DYDX'
    },
    'cosmos': {
        'name': 'Cosmos Hub',
        'lcd_url': 'https://lcd.cosmos.network',
        'address_prefix': 'cosmos1',
        'native_denom': 'uatom',
        'native_symbol': 'ATOM'
    }
}

# API 频率限制配置
# 注意：频率限制的详细配置在 rate_limiter.py 中管理
# 可以通过 Web 界面的设置页面进行调整
