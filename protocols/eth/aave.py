"""
Aave V3 Position Query Module
Query lending positions including supplies, borrows, and health factor
"""

from web3 import Web3
from config import ETH_RPC_URL
from protocols_config import AAVE_V3_ETH
from utils.price import get_token_prices, get_token_price

# Aave V3 Pool ABI (simplified - only methods we need)
AAVE_V3_POOL_ABI = [
    {
        "inputs": [{"name": "user", "type": "address"}],
        "name": "getUserAccountData",
        "outputs": [
            {"name": "totalCollateralBase", "type": "uint256"},
            {"name": "totalDebtBase", "type": "uint256"},
            {"name": "availableBorrowsBase", "type": "uint256"},
            {"name": "currentLiquidationThreshold", "type": "uint256"},
            {"name": "ltv", "type": "uint256"},
            {"name": "healthFactor", "type": "uint256"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

# Aave V3 Pool Data Provider ABI
AAVE_V3_DATA_PROVIDER_ABI = [
    {
        "inputs": [{"name": "user", "type": "address"}],
        "name": "getUserReservesData",
        "outputs": [
            {
                "components": [
                    {"name": "underlyingAsset", "type": "address"},
                    {"name": "scaledATokenBalance", "type": "uint256"},
                    {"name": "usageAsCollateralEnabledOnUser", "type": "bool"},
                    {"name": "scaledVariableDebt", "type": "uint256"}
                ],
                "name": "",
                "type": "tuple[]"
            }
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "getAllReservesTokens",
        "outputs": [
            {
                "components": [
                    {"name": "symbol", "type": "string"},
                    {"name": "tokenAddress", "type": "address"}
                ],
                "name": "",
                "type": "tuple[]"
            }
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"name": "asset", "type": "address"}],
        "name": "getReserveData",
        "outputs": [
            {"name": "unbacked", "type": "uint256"},
            {"name": "accruedToTreasuryScaled", "type": "uint256"},
            {"name": "totalAToken", "type": "uint256"},
            {"name": "totalStableDebt", "type": "uint256"},
            {"name": "totalVariableDebt", "type": "uint256"},
            {"name": "liquidityRate", "type": "uint256"},
            {"name": "variableBorrowRate", "type": "uint256"},
            {"name": "stableBorrowRate", "type": "uint256"},
            {"name": "averageStableBorrowRate", "type": "uint256"},
            {"name": "liquidityIndex", "type": "uint256"},
            {"name": "variableBorrowIndex", "type": "uint256"},
            {"name": "lastUpdateTimestamp", "type": "uint40"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"name": "asset", "type": "address"}],
        "name": "getReserveConfigurationData",
        "outputs": [
            {"name": "decimals", "type": "uint256"},
            {"name": "ltv", "type": "uint256"},
            {"name": "liquidationThreshold", "type": "uint256"},
            {"name": "liquidationBonus", "type": "uint256"},
            {"name": "reserveFactor", "type": "uint256"},
            {"name": "usageAsCollateralEnabled", "type": "bool"},
            {"name": "borrowingEnabled", "type": "bool"},
            {"name": "stableBorrowRateEnabled", "type": "bool"},
            {"name": "isActive", "type": "bool"},
            {"name": "isFrozen", "type": "bool"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [
            {"name": "asset", "type": "address"},
            {"name": "user", "type": "address"}
        ],
        "name": "getUserReserveData",
        "outputs": [
            {"name": "currentATokenBalance", "type": "uint256"},
            {"name": "currentStableDebt", "type": "uint256"},
            {"name": "currentVariableDebt", "type": "uint256"},
            {"name": "principalStableDebt", "type": "uint256"},
            {"name": "scaledVariableDebt", "type": "uint256"},
            {"name": "stableBorrowRate", "type": "uint256"},
            {"name": "liquidityRate", "type": "uint256"},
            {"name": "stableRateLastUpdated", "type": "uint40"},
            {"name": "usageAsCollateralEnabled", "type": "bool"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]

# ERC-20 ABI for token info
ERC20_ABI = [
    {
        "constant": True,
        "inputs": [],
        "name": "symbol",
        "outputs": [{"name": "", "type": "string"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [],
        "name": "decimals",
        "outputs": [{"name": "", "type": "uint8"}],
        "type": "function"
    }
]

# Token address to symbol mapping (for quick lookup)
TOKEN_SYMBOLS = {
    "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2": ("WETH", "ETH", 18),
    "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48": ("USDC", "USDC", 6),
    "0xdAC17F958D2ee523a2206206994597C13D831ec7": ("USDT", "USDT", 6),
    "0x6B175474E89094C44Da98b954EescdeCB5a6A9906": ("DAI", "DAI", 18),
    "0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599": ("WBTC", "WBTC", 8),
    "0x514910771AF9Ca656af840dff83E8264EcF986CA": ("LINK", "LINK", 18),
    "0x7Fc66500c84A76Ad7e9c93437bFc5Ac33E2DDaE9": ("AAVE", "AAVE", 18),
    "0x7f39C581F595B53c5cb19bD0b3f8dA6c935E2Ca0": ("wstETH", "wstETH", 18),
    "0xBe9895146f7AF43049ca1c1AE358B0541Ea49704": ("cbETH", "cbETH", 18),
    "0xae78736Cd615f374D3085123A210448E74Fc6393": ("rETH", "rETH", 18),
    "0xae7ab96520DE3A18E5e111B5EaAb095312D7fE84": ("stETH", "stETH", 18),
}


def _get_token_info(w3: Web3, token_address: str) -> tuple:
    """Get token symbol, price symbol, and decimals"""
    checksum = w3.to_checksum_address(token_address)

    # Try cache first
    if checksum in TOKEN_SYMBOLS:
        return TOKEN_SYMBOLS[checksum]

    # Fetch from contract
    try:
        contract = w3.eth.contract(address=checksum, abi=ERC20_ABI)
        symbol = contract.functions.symbol().call()
        decimals = contract.functions.decimals().call()
        # Price symbol is same as token symbol for most cases
        price_symbol = symbol
        if symbol == "WETH":
            price_symbol = "ETH"
        return (symbol, price_symbol, decimals)
    except Exception:
        return ("UNKNOWN", "UNKNOWN", 18)


def _ray_to_percent(ray_value: int) -> float:
    """Convert RAY (27 decimals) to percentage"""
    return (ray_value / 1e27) * 100


def get_aave_v3_positions(address: str, include_prices: bool = True) -> dict:
    """
    Query Aave V3 lending positions for a wallet address

    Args:
        address: Ethereum wallet address
        include_prices: Whether to fetch USD prices (default True)

    Returns:
        dict: Position data including supplies, borrows, health factor
    """
    try:
        # Connect to Ethereum
        w3 = Web3(Web3.HTTPProvider(ETH_RPC_URL))

        if not w3.is_connected():
            return {
                'success': False,
                'error': 'Cannot connect to Ethereum node',
                'chain': 'ETH',
                'protocol': 'aave_v3'
            }

        # Validate address
        if not w3.is_address(address):
            return {
                'success': False,
                'error': 'Invalid Ethereum address format',
                'chain': 'ETH',
                'protocol': 'aave_v3'
            }

        checksum_address = w3.to_checksum_address(address)

        # Contract addresses
        pool_address = w3.to_checksum_address(AAVE_V3_ETH["contracts"]["pool"])
        data_provider_address = w3.to_checksum_address(
            AAVE_V3_ETH["contracts"]["pool_data_provider"]
        )

        # Create contract instances
        pool = w3.eth.contract(address=pool_address, abi=AAVE_V3_POOL_ABI)
        data_provider = w3.eth.contract(
            address=data_provider_address,
            abi=AAVE_V3_DATA_PROVIDER_ABI
        )

        # Get user account data (overall position)
        account_data = pool.functions.getUserAccountData(checksum_address).call()
        (
            total_collateral_base,
            total_debt_base,
            available_borrows_base,
            liquidation_threshold,
            ltv,
            health_factor
        ) = account_data

        # Base currency is USD with 8 decimals in Aave V3
        total_collateral_usd = total_collateral_base / 1e8
        total_debt_usd = total_debt_base / 1e8
        available_borrows_usd = available_borrows_base / 1e8

        # Health factor (1e18 = 1.0, type(uint256).max means no debt)
        if health_factor == 2**256 - 1:
            health_factor_float = float('inf')
        else:
            health_factor_float = health_factor / 1e18

        # Get all reserves
        reserves_list = data_provider.functions.getAllReservesTokens().call()

        supplies = []
        borrows = []
        tokens_for_price = set()

        # Query each reserve for user positions
        for reserve in reserves_list:
            symbol, underlying_address = reserve
            checksum_underlying = w3.to_checksum_address(underlying_address)

            # Get user's position in this reserve
            user_reserve_data = data_provider.functions.getUserReserveData(
                checksum_underlying,
                checksum_address
            ).call()

            (
                atoken_balance,
                stable_debt,
                variable_debt,
                principal_stable_debt,
                scaled_variable_debt,
                stable_borrow_rate,
                liquidity_rate,
                stable_rate_last_updated,
                usage_as_collateral
            ) = user_reserve_data

            # Skip if no position
            if atoken_balance == 0 and variable_debt == 0 and stable_debt == 0:
                continue

            # Get reserve config for decimals
            reserve_config = data_provider.functions.getReserveConfigurationData(
                checksum_underlying
            ).call()
            decimals = reserve_config[0]

            # Get reserve data for APY
            reserve_data = data_provider.functions.getReserveData(
                checksum_underlying
            ).call()
            supply_rate = reserve_data[5]  # liquidityRate
            borrow_rate = reserve_data[6]  # variableBorrowRate

            # Get token info for price lookup
            token_symbol, price_symbol, _ = _get_token_info(w3, underlying_address)
            tokens_for_price.add(price_symbol)

            # Process supply position
            if atoken_balance > 0:
                amount = atoken_balance / (10 ** decimals)
                supply_apy = _ray_to_percent(supply_rate)

                supplies.append({
                    "asset": token_symbol,
                    "asset_address": checksum_underlying,
                    "amount": amount,
                    "amount_raw": str(atoken_balance),
                    "decimals": decimals,
                    "apy": round(supply_apy, 2),
                    "is_collateral": usage_as_collateral,
                    "price_symbol": price_symbol,
                })

            # Process borrow position
            total_debt = variable_debt + stable_debt
            if total_debt > 0:
                amount = total_debt / (10 ** decimals)
                borrow_apy = _ray_to_percent(borrow_rate)

                borrows.append({
                    "asset": token_symbol,
                    "asset_address": checksum_underlying,
                    "amount": amount,
                    "amount_raw": str(total_debt),
                    "decimals": decimals,
                    "apy": round(borrow_apy, 2),
                    "debt_type": "variable" if variable_debt > stable_debt else "stable",
                    "price_symbol": price_symbol,
                })

        # Fetch USD prices if requested
        total_supplied_usd = 0.0
        total_borrowed_usd = 0.0

        if include_prices and tokens_for_price:
            prices = get_token_prices(list(tokens_for_price))

            for supply in supplies:
                price = prices.get(supply["price_symbol"])
                if price:
                    supply["price_usd"] = price
                    supply["value_usd"] = round(supply["amount"] * price, 2)
                    total_supplied_usd += supply["value_usd"]
                del supply["price_symbol"]

            for borrow in borrows:
                price = prices.get(borrow["price_symbol"])
                if price:
                    borrow["price_usd"] = price
                    borrow["value_usd"] = round(borrow["amount"] * price, 2)
                    total_borrowed_usd += borrow["value_usd"]
                del borrow["price_symbol"]
        else:
            # Remove price_symbol if not fetching prices
            for supply in supplies:
                del supply["price_symbol"]
            for borrow in borrows:
                del borrow["price_symbol"]

        # Get current block
        block_number = w3.eth.block_number

        result = {
            "success": True,
            "chain": "ETH",
            "address": checksum_address,
            "protocol": "aave_v3",
            "protocol_name": "Aave V3",
            "position_type": "lending",
            "positions": {
                "supplies": supplies,
                "borrows": borrows,
            },
            "health_factor": round(health_factor_float, 4) if health_factor_float != float('inf') else None,
            "ltv": ltv / 100,  # Convert basis points to percentage
            "liquidation_threshold": liquidation_threshold / 100,
            "block_height": block_number,
            "rpc_url": ETH_RPC_URL,
        }

        # Add USD totals if prices were fetched
        if include_prices:
            result["total_supplied_usd"] = round(total_supplied_usd, 2)
            result["total_borrowed_usd"] = round(total_borrowed_usd, 2)
            result["net_worth_usd"] = round(total_supplied_usd - total_borrowed_usd, 2)
            # Also include Aave's own USD calculation (from oracle)
            result["aave_collateral_usd"] = round(total_collateral_usd, 2)
            result["aave_debt_usd"] = round(total_debt_usd, 2)
            result["available_borrows_usd"] = round(available_borrows_usd, 2)

        return result

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'ETH',
            'protocol': 'aave_v3'
        }


def get_aave_v3_reserves() -> dict:
    """
    Get all Aave V3 reserve tokens and their current rates

    Returns:
        dict: List of reserves with supply/borrow rates
    """
    try:
        w3 = Web3(Web3.HTTPProvider(ETH_RPC_URL))

        if not w3.is_connected():
            return {
                'success': False,
                'error': 'Cannot connect to Ethereum node',
                'chain': 'ETH',
                'protocol': 'aave_v3'
            }

        data_provider_address = w3.to_checksum_address(
            AAVE_V3_ETH["contracts"]["pool_data_provider"]
        )
        data_provider = w3.eth.contract(
            address=data_provider_address,
            abi=AAVE_V3_DATA_PROVIDER_ABI
        )

        reserves_list = data_provider.functions.getAllReservesTokens().call()
        reserves = []

        for symbol, underlying_address in reserves_list:
            checksum_underlying = w3.to_checksum_address(underlying_address)

            reserve_data = data_provider.functions.getReserveData(
                checksum_underlying
            ).call()

            reserve_config = data_provider.functions.getReserveConfigurationData(
                checksum_underlying
            ).call()

            supply_apy = _ray_to_percent(reserve_data[5])
            borrow_apy = _ray_to_percent(reserve_data[6])

            reserves.append({
                "symbol": symbol,
                "address": checksum_underlying,
                "decimals": reserve_config[0],
                "supply_apy": round(supply_apy, 2),
                "borrow_apy": round(borrow_apy, 2),
                "ltv": reserve_config[1] / 100,
                "liquidation_threshold": reserve_config[2] / 100,
                "is_active": reserve_config[8],
                "is_frozen": reserve_config[9],
            })

        return {
            "success": True,
            "chain": "ETH",
            "protocol": "aave_v3",
            "reserves": reserves,
            "block_height": w3.eth.block_number,
        }

    except Exception as e:
        return {
            'success': False,
            'error': str(e),
            'chain': 'ETH',
            'protocol': 'aave_v3'
        }
