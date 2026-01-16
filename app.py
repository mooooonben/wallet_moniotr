"""
多链钱包余额监控 Web 服务
"""
from flask import Flask, render_template, request, jsonify
from chains import (
    get_eth_balance, get_erc20_balance,
    get_sol_balance, get_spl_token_balance,
    get_apt_balance, get_aptos_coin_balance
)
from chains.cosmos import (
    get_cosmos_balance, get_osmosis_balance, get_dydx_balance,
    get_staking_info, get_all_cosmos_balances
)
from tokens_config import get_supported_tokens, list_all_tokens
from protocols.eth.aave import get_aave_v3_positions, get_aave_v3_reserves
from protocols.eth.lido import get_lido_positions, get_lido_stats
from protocols.sol.kamino import get_kamino_positions, get_kamino_markets
from protocols.sol.jupiter import get_jupiter_positions, get_jupiter_stats
from protocols.cosmos.osmosis import get_osmosis_positions
from protocols.dydx.perpetuals import (
    get_dydx_positions, get_dydx_orders, get_dydx_funding_payments,
    get_dydx_markets, get_dydx_full_info
)
from protocols_config import get_supported_protocols, get_protocols_by_type
from rate_limiter import rate_limiter
import config

app = Flask(__name__)


@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/sol-defi-test')
def sol_defi_test():
    """Solana DeFi 测试页面"""
    return render_template('sol_defi_test.html')


@app.route('/kamino-lending')
def kamino_lending():
    """Kamino 借贷仓位测试页面"""
    return render_template('kamino_lending.html')


@app.route('/cosmos-test')
def cosmos_test():
    """Cosmos 生态资产监控测试页面"""
    return render_template('cosmos_test.html')


@app.route('/api/balance', methods=['POST'])
def get_balance():
    """
    获取钱包余额 API（支持原生代币和自定义代币）

    请求体格式:
    {
        "chain": "ETH" | "SOL" | "APT",
        "address": "钱包地址",
        "token": "代币符号（可选，如 USDT, AAVE, JUP 等）"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        chain = data.get('chain', '').upper()
        address = data.get('address', '').strip()
        token = data.get('token', '').strip().upper() if data.get('token') else None

        # 验证参数
        if not chain:
            return jsonify({
                'success': False,
                'error': '请指定区块链类型 (chain)'
            }), 400

        if not address:
            return jsonify({
                'success': False,
                'error': '请提供钱包地址 (address)'
            }), 400

        if chain not in config.SUPPORTED_CHAINS:
            return jsonify({
                'success': False,
                'error': f'不支持的链类型: {chain}。支持的链: {", ".join(config.SUPPORTED_CHAINS.keys())}'
            }), 400

        # 根据链类型和代币类型查询余额
        if chain == 'ETH':
            if token and token != 'ETH':
                result = get_erc20_balance(address, token_symbol=token)
            else:
                result = get_eth_balance(address)

        elif chain == 'SOL':
            if token and token != 'SOL':
                result = get_spl_token_balance(address, token_symbol=token)
            else:
                result = get_sol_balance(address)

        elif chain == 'APT':
            if token and token != 'APT':
                result = get_aptos_coin_balance(address, token_symbol=token)
            else:
                result = get_apt_balance(address)

        elif chain == 'COSMOS':
            # 自动检测网络 (Osmosis, dYdX, Cosmos Hub)
            result = get_cosmos_balance(address)

        elif chain == 'OSMOSIS':
            result = get_osmosis_balance(address)

        elif chain == 'DYDX':
            result = get_dydx_balance(address)

        else:
            return jsonify({
                'success': False,
                'error': f'不支持的链: {chain}'
            }), 400

        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/batch', methods=['POST'])
def get_batch_balance():
    """
    批量查询钱包余额 API

    请求体格式:
    {
        "wallets": [
            {"chain": "ETH", "address": "0x...", "token": "USDT"},
            {"chain": "SOL", "address": "...", "token": "JUP"},
            {"chain": "APT", "address": "0x..."}
        ]
    }
    """
    try:
        data = request.get_json()

        if not data or 'wallets' not in data:
            return jsonify({
                'success': False,
                'error': '请求体必须包含 wallets 数组'
            }), 400

        wallets = data['wallets']

        if not isinstance(wallets, list):
            return jsonify({
                'success': False,
                'error': 'wallets 必须是数组'
            }), 400

        results = []

        for wallet in wallets:
            chain = wallet.get('chain', '').upper()
            address = wallet.get('address', '').strip()
            token = wallet.get('token', '').strip().upper() if wallet.get('token') else None

            if not chain or not address:
                results.append({
                    'success': False,
                    'error': '缺少 chain 或 address 参数',
                    'input': wallet
                })
                continue

            if chain not in config.SUPPORTED_CHAINS:
                results.append({
                    'success': False,
                    'error': f'不支持的链类型: {chain}',
                    'input': wallet
                })
                continue

            # 查询余额
            try:
                if chain == 'ETH':
                    if token and token != 'ETH':
                        result = get_erc20_balance(address, token_symbol=token)
                    else:
                        result = get_eth_balance(address)

                elif chain == 'SOL':
                    if token and token != 'SOL':
                        result = get_spl_token_balance(address, token_symbol=token)
                    else:
                        result = get_sol_balance(address)

                elif chain == 'APT':
                    if token and token != 'APT':
                        result = get_aptos_coin_balance(address, token_symbol=token)
                    else:
                        result = get_apt_balance(address)

                elif chain in ['COSMOS', 'OSMOSIS', 'DYDX']:
                    result = get_cosmos_balance(address)

                results.append(result)
            except Exception as e:
                results.append({
                    'success': False,
                    'error': f'查询失败: {str(e)}',
                    'chain': chain,
                    'input': wallet
                })

        return jsonify({
            'success': True,
            'results': results,
            'total': len(results)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/supported_chains', methods=['GET'])
def get_supported_chains():
    """获取支持的链列表"""
    return jsonify({
        'success': True,
        'chains': config.SUPPORTED_CHAINS
    })


@app.route('/api/supported_tokens', methods=['GET'])
def get_supported_tokens_api():
    """
    获取支持的代币列表

    可选参数:
    - chain: 指定链类型（ETH/SOL/APT），不指定则返回所有链的代币
    """
    chain = request.args.get('chain', '').upper()

    if chain:
        if chain not in config.SUPPORTED_CHAINS:
            return jsonify({
                'success': False,
                'error': f'不支持的链类型: {chain}'
            }), 400

        tokens = get_supported_tokens(chain)
        return jsonify({
            'success': True,
            'chain': chain,
            'tokens': tokens
        })
    else:
        all_tokens = list_all_tokens()
        return jsonify({
            'success': True,
            'tokens': all_tokens
        })


# =============================================================================
# DeFi Position API Endpoints
# =============================================================================

@app.route('/api/defi/position', methods=['POST'])
def get_defi_position():
    """
    Query DeFi protocol position for a wallet

    Request body:
    {
        "chain": "ETH",
        "address": "0x...",
        "protocol": "aave_v3"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body cannot be empty'
            }), 400

        chain = data.get('chain', '').upper()
        address = data.get('address', '').strip()
        protocol = data.get('protocol', '').lower()

        if not chain:
            return jsonify({
                'success': False,
                'error': 'Please specify chain type (chain)'
            }), 400

        if not address:
            return jsonify({
                'success': False,
                'error': 'Please provide wallet address (address)'
            }), 400

        if not protocol:
            return jsonify({
                'success': False,
                'error': 'Please specify protocol (protocol)'
            }), 400

        # Route to appropriate protocol handler
        if chain == 'ETH':
            if protocol == 'aave_v3':
                result = get_aave_v3_positions(address)
            elif protocol == 'lido':
                result = get_lido_positions(address)
            else:
                return jsonify({
                    'success': False,
                    'error': f'Unsupported ETH protocol: {protocol}. Supported: aave_v3, lido'
                }), 400

        elif chain == 'SOL':
            if protocol == 'kamino':
                result = get_kamino_positions(address)
            elif protocol == 'jupiter':
                result = get_jupiter_positions(address)
            else:
                return jsonify({
                    'success': False,
                    'error': f'Unsupported SOL protocol: {protocol}. Supported: kamino, jupiter'
                }), 400

        elif chain in ['COSMOS', 'OSMOSIS']:
            if protocol == 'osmosis':
                result = get_osmosis_positions(address)
            else:
                return jsonify({
                    'success': False,
                    'error': f'Unsupported Cosmos protocol: {protocol}. Supported: osmosis'
                }), 400

        elif chain == 'DYDX':
            if protocol in ['dydx', 'dydx_perpetuals']:
                result = get_dydx_positions(address)
            else:
                return jsonify({
                    'success': False,
                    'error': f'Unsupported dYdX protocol: {protocol}. Supported: dydx, dydx_perpetuals'
                }), 400

        else:
            return jsonify({
                'success': False,
                'error': f'Unsupported chain for DeFi: {chain}'
            }), 400

        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


@app.route('/api/defi/positions', methods=['POST'])
def get_defi_positions_by_type():
    """
    Query DeFi positions by type (lending, lp, staking)

    Request body:
    {
        "chain": "ETH",
        "address": "0x...",
        "type": "lending"  // lending | lp | staking
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body cannot be empty'
            }), 400

        chain = data.get('chain', '').upper()
        address = data.get('address', '').strip()
        position_type = data.get('type', '').lower()

        if not address:
            return jsonify({
                'success': False,
                'error': 'Please provide wallet address (address)'
            }), 400

        if position_type and position_type not in ['lending', 'lp', 'staking']:
            return jsonify({
                'success': False,
                'error': 'Invalid type. Supported: lending, lp, staking'
            }), 400

        results = []

        # Get protocols to query
        protocols = get_protocols_by_type(position_type, chain if chain else None)

        for proto in protocols:
            proto_chain = proto['chain']
            proto_id = proto['protocol']

            try:
                if proto_chain == 'ETH' and proto_id == 'aave_v3':
                    result = get_aave_v3_positions(address)
                    if result.get('success') and (
                        result.get('positions', {}).get('supplies') or
                        result.get('positions', {}).get('borrows')
                    ):
                        results.append(result)
                elif proto_chain == 'ETH' and proto_id == 'lido':
                    result = get_lido_positions(address)
                    if result.get('success'):
                        positions = result.get('positions', {})
                        has_balance = (
                            positions.get('stETH', {}).get('balance', 0) > 0 or
                            positions.get('wstETH', {}).get('balance', 0) > 0
                        )
                        if has_balance:
                            results.append(result)
                # Add more protocol handlers here as implemented
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'chain': proto_chain,
                    'protocol': proto_id
                })

        return jsonify({
            'success': True,
            'address': address,
            'type': position_type,
            'results': results,
            'total': len(results)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


@app.route('/api/defi/all', methods=['POST'])
def get_all_defi_positions():
    """
    Query all DeFi positions for a wallet across all protocols

    Request body:
    {
        "chain": "ETH",  // optional, query all chains if not specified
        "address": "0x..."
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body cannot be empty'
            }), 400

        chain = data.get('chain', '').upper() if data.get('chain') else None
        address = data.get('address', '').strip()

        if not address:
            return jsonify({
                'success': False,
                'error': 'Please provide wallet address (address)'
            }), 400

        results = []
        total_value_usd = 0.0

        # Query ETH protocols
        if not chain or chain == 'ETH':
            # Aave V3
            try:
                aave_result = get_aave_v3_positions(address)
                if aave_result.get('success'):
                    if (aave_result.get('positions', {}).get('supplies') or
                        aave_result.get('positions', {}).get('borrows')):
                        results.append(aave_result)
                        if aave_result.get('net_worth_usd'):
                            total_value_usd += aave_result['net_worth_usd']
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'chain': 'ETH',
                    'protocol': 'aave_v3'
                })

            # Lido
            try:
                lido_result = get_lido_positions(address)
                if lido_result.get('success'):
                    positions = lido_result.get('positions', {})
                    has_balance = (
                        positions.get('stETH', {}).get('balance', 0) > 0 or
                        positions.get('wstETH', {}).get('balance', 0) > 0
                    )
                    if has_balance:
                        results.append(lido_result)
                        if lido_result.get('total_value_usd'):
                            total_value_usd += lido_result['total_value_usd']
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'chain': 'ETH',
                    'protocol': 'lido'
                })

        # Query SOL protocols
        if not chain or chain == 'SOL':
            # Kamino
            try:
                kamino_result = get_kamino_positions(address)
                if kamino_result.get('success'):
                    if (kamino_result.get('positions', {}).get('supplies') or
                        kamino_result.get('positions', {}).get('borrows')):
                        results.append(kamino_result)
                        if kamino_result.get('net_worth_usd'):
                            total_value_usd += kamino_result['net_worth_usd']
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'chain': 'SOL',
                    'protocol': 'kamino'
                })

            # Jupiter
            try:
                jupiter_result = get_jupiter_positions(address)
                if jupiter_result.get('success'):
                    positions = jupiter_result.get('positions', {})
                    has_balance = (
                        positions.get('jupSOL') is not None or
                        positions.get('JLP') is not None or
                        positions.get('JUP') is not None or
                        len(positions.get('multiply', [])) > 0
                    )
                    if has_balance and jupiter_result.get('total_value_usd', 0) > 0:
                        results.append(jupiter_result)
                        if jupiter_result.get('total_value_usd'):
                            total_value_usd += jupiter_result['total_value_usd']
            except Exception as e:
                results.append({
                    'success': False,
                    'error': str(e),
                    'chain': 'SOL',
                    'protocol': 'jupiter'
                })

        return jsonify({
            'success': True,
            'address': address,
            'chain': chain,
            'results': results,
            'total_protocols': len(results),
            'total_value_usd': round(total_value_usd, 2)
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


@app.route('/api/defi/supported_protocols', methods=['GET'])
def get_defi_supported_protocols():
    """
    Get list of supported DeFi protocols

    Optional query params:
    - chain: Filter by chain (ETH/SOL)
    - type: Filter by position type (lending/lp/staking)
    """
    chain = request.args.get('chain', '').upper() if request.args.get('chain') else None
    position_type = request.args.get('type', '').lower() if request.args.get('type') else None

    if position_type:
        protocols = get_protocols_by_type(position_type, chain)
        return jsonify({
            'success': True,
            'type': position_type,
            'chain': chain,
            'protocols': protocols
        })
    else:
        protocols = get_supported_protocols(chain)
        return jsonify({
            'success': True,
            'chain': chain,
            'protocols': protocols
        })


@app.route('/api/defi/aave/reserves', methods=['GET'])
def get_aave_reserves():
    """Get Aave V3 reserve tokens and their current rates"""
    result = get_aave_v3_reserves()
    return jsonify(result)


@app.route('/api/defi/lido/stats', methods=['GET'])
def get_lido_protocol_stats():
    """Get Lido protocol statistics (TVL, exchange rate, etc.)"""
    result = get_lido_stats()
    return jsonify(result)


@app.route('/api/defi/kamino/markets', methods=['GET'])
def get_kamino_market_stats():
    """Get Kamino lending market statistics"""
    result = get_kamino_markets()
    return jsonify(result)


@app.route('/api/defi/jupiter/stats', methods=['GET'])
def get_jupiter_protocol_stats():
    """Get Jupiter protocol statistics (jupSOL, JLP, etc.)"""
    result = get_jupiter_stats()
    return jsonify(result)


# =============================================================================
# Kamino Official API Endpoints
# =============================================================================

@app.route('/api/kamino/user-obligations', methods=['POST'])
def get_kamino_user_obligations():
    """
    Get all user obligations from Kamino API with detailed token information

    Request body:
    {
        "address": "Solana wallet address",
        "marketPubkey": "Kamino market address (optional)"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body cannot be empty'
            }), 400

        address = data.get('address', '').strip()
        market_pubkey = data.get('marketPubkey', '7u3HeHxYDLhnCoErrtycNokbQYbWGzLs6JSDqGAv5PfF')  # Default: Main Market

        if not address:
            return jsonify({
                'success': False,
                'error': 'Please provide wallet address'
            }), 400

        # Call Kamino API
        import requests

        # 应用频率限制
        rate_limiter.wait_if_needed('kamino_api')

        url = f"https://api.kamino.finance/kamino-market/{market_pubkey}/users/{address}/obligations"

        response = requests.get(url, timeout=30)

        if response.status_code == 200:
            result = response.json()

            # Enrich with detailed loan information (with timeout and error handling)
            enriched_data = []
            for obligation in result:
                obligation_id = obligation.get('obligationAddress')
                if obligation_id:
                    # Get detailed loan info with shorter timeout
                    try:
                        # 应用频率限制
                        rate_limiter.wait_if_needed('kamino_api')

                        loan_response = requests.get(
                            f"https://api.kamino.finance/klend/loans/{obligation_id}",
                            timeout=10  # Reduced timeout to 10 seconds
                        )
                        if loan_response.status_code == 200:
                            loan_data = loan_response.json()

                            # Extract deposits with token names
                            deposits = []
                            if 'loanInfo' in loan_data and 'collateral' in loan_data['loanInfo']:
                                for dep in loan_data['loanInfo']['collateral'].get('deposits', []):
                                    deposits.append({
                                        'mintSymbol': dep.get('tokenName', 'Unknown'),
                                        'mintAddress': dep.get('tokenMint', ''),
                                        'amount': float(dep.get('tokenAmount', 0)),
                                        'marketValueRefreshed': float(dep.get('tokenValue', 0)),
                                        'price': float(dep.get('tokenPrice', 0)),
                                        'maxLtv': dep.get('maxLtv', 0),
                                        'liquidationLtv': dep.get('liquidationLtv', 0)
                                    })

                            # Extract borrows with token names
                            borrows = []
                            if 'loanInfo' in loan_data and 'debt' in loan_data['loanInfo']:
                                for bor in loan_data['loanInfo']['debt'].get('borrows', []):
                                    borrows.append({
                                        'mintSymbol': bor.get('tokenName', 'Unknown'),
                                        'mintAddress': bor.get('tokenMint', ''),
                                        'amount': float(bor.get('tokenAmount', 0)),
                                        'marketValueRefreshed': float(bor.get('tokenValue', 0)),
                                        'price': float(bor.get('tokenPrice', 0)),
                                        'borrowFactor': bor.get('borrowFactor', 1)
                                    })

                            # Merge with original obligation data
                            enriched_obligation = {
                                **obligation,
                                'deposits': deposits,
                                'borrows': borrows,
                                'detailedLoanInfo': loan_data.get('loanInfo', {})
                            }
                            enriched_data.append(enriched_obligation)
                        else:
                            # If detailed API fails, still return basic data
                            print(f"Kamino loan API returned {loan_response.status_code} for {obligation_id}")
                            enriched_data.append(obligation)
                    except requests.exceptions.Timeout:
                        print(f"Timeout fetching loan details for {obligation_id}")
                        enriched_data.append(obligation)
                    except Exception as e:
                        print(f"Error fetching loan details for {obligation_id}: {e}")
                        enriched_data.append(obligation)
                else:
                    enriched_data.append(obligation)

            return jsonify({
                'success': True,
                'address': address,
                'market': market_pubkey,
                'data': enriched_data
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Kamino API error: {response.status_code}',
                'message': response.text
            }), response.status_code

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


@app.route('/api/kamino/obligation-details', methods=['POST'])
def get_kamino_obligation_details():
    """
    Get specific obligation details from Kamino API

    Request body:
    {
        "obligationPubkey": "Obligation account address"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body cannot be empty'
            }), 400

        obligation_pubkey = data.get('obligationPubkey', '').strip()

        if not obligation_pubkey:
            return jsonify({
                'success': False,
                'error': 'Please provide obligation pubkey'
            }), 400

        # Call Kamino API
        import requests

        # 应用频率限制
        rate_limiter.wait_if_needed('kamino_api')

        url = f"https://api.kamino.finance/klend/loans/{obligation_pubkey}"

        response = requests.get(url, timeout=30)

        if response.status_code == 200:
            result = response.json()
            return jsonify({
                'success': True,
                'obligation': obligation_pubkey,
                'data': result
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Kamino API error: {response.status_code}',
                'message': response.text
            }), response.status_code

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


@app.route('/api/kamino/obligation-pnl', methods=['POST'])
def get_kamino_obligation_pnl():
    """
    Get obligation P&L from Kamino API

    Request body:
    {
        "marketPubkey": "Market address",
        "obligationPubkey": "Obligation account address",
        "positionMode": "obligation_all_time" | "current_obligation"
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': 'Request body cannot be empty'
            }), 400

        market_pubkey = data.get('marketPubkey', '7u3HeHxYDLhnCoErrtycNokbQYbWGzLs6JSDqGAv5PfF')
        obligation_pubkey = data.get('obligationPubkey', '').strip()
        position_mode = data.get('positionMode', 'current_obligation')

        if not obligation_pubkey:
            return jsonify({
                'success': False,
                'error': 'Please provide obligation pubkey'
            }), 400

        # Call Kamino API
        import requests

        # 应用频率限制
        rate_limiter.wait_if_needed('kamino_api')

        url = f"https://api.kamino.finance/v2/kamino-market/{market_pubkey}/obligations/{obligation_pubkey}/pnl"
        params = {'positionMode': position_mode}

        response = requests.get(url, params=params, timeout=30)

        if response.status_code == 200:
            result = response.json()
            return jsonify({
                'success': True,
                'market': market_pubkey,
                'obligation': obligation_pubkey,
                'data': result
            })
        else:
            return jsonify({
                'success': False,
                'error': f'Kamino API error: {response.status_code}',
                'message': response.text
            }), response.status_code

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


@app.route('/api/kamino/available-markets', methods=['GET'])
def get_kamino_available_markets():
    """Get list of available Kamino markets"""
    markets = {
        'Main Market': '7u3HeHxYDLhnCoErrtycNokbQYbWGzLs6JSDqGAv5PfF',
        'JLP Market': 'DxXdAyU3kCjnyggvHmY5nAwg5cRbbmdyX3npfDMjjMek',
        'Altcoin Market': 'ByXB2jAfiVixC7ysNh8HMfonidealNmay1vJ1vJ5yjCn'
    }

    return jsonify({
        'success': True,
        'markets': markets
    })


# =============================================================================
# Cosmos / Osmosis / dYdX API Endpoints
# =============================================================================

@app.route('/api/cosmos/balance', methods=['POST'])
def get_cosmos_balance_api():
    """
    查询 Cosmos 生态链余额（自动识别网络）

    Request body:
    {
        "address": "osmo1... / dydx1... / cosmos1...",
        "network": "osmosis" | "dydx" | "cosmos" (可选，会自动检测)
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        address = data.get('address', '').strip()
        network = data.get('network', '').lower() if data.get('network') else None

        if not address:
            return jsonify({
                'success': False,
                'error': '请提供钱包地址 (address)'
            }), 400

        result = get_cosmos_balance(address, network)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/cosmos/staking', methods=['POST'])
def get_cosmos_staking_api():
    """
    查询 Cosmos 生态链质押信息

    Request body:
    {
        "address": "osmo1... / dydx1... / cosmos1...",
        "network": "osmosis" | "dydx" | "cosmos" (可选)
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        address = data.get('address', '').strip()
        network = data.get('network', '').lower() if data.get('network') else None

        if not address:
            return jsonify({
                'success': False,
                'error': '请提供钱包地址 (address)'
            }), 400

        result = get_staking_info(address, network)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/cosmos/all', methods=['POST'])
def get_cosmos_all_balances_api():
    """
    查询 Cosmos 地址的完整资产信息（余额 + 质押 + 奖励）

    Request body:
    {
        "address": "osmo1... / dydx1... / cosmos1...",
        "network": "osmosis" | "dydx" | "cosmos" (可选)
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        address = data.get('address', '').strip()
        network = data.get('network', '').lower() if data.get('network') else None

        if not address:
            return jsonify({
                'success': False,
                'error': '请提供钱包地址 (address)'
            }), 400

        result = get_all_cosmos_balances(address, network)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/osmosis/positions', methods=['POST'])
def get_osmosis_positions_api():
    """
    查询 Osmosis DeFi 仓位（LP + 质押）

    Request body:
    {
        "address": "osmo1..."
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        address = data.get('address', '').strip()

        if not address:
            return jsonify({
                'success': False,
                'error': '请提供钱包地址 (address)'
            }), 400

        result = get_osmosis_positions(address)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/dydx/positions', methods=['POST'])
def get_dydx_positions_api():
    """
    查询 dYdX 永续合约仓位

    Request body:
    {
        "address": "dydx1..."
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        address = data.get('address', '').strip()

        if not address:
            return jsonify({
                'success': False,
                'error': '请提供钱包地址 (address)'
            }), 400

        result = get_dydx_positions(address)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/dydx/orders', methods=['POST'])
def get_dydx_orders_api():
    """
    查询 dYdX 挂单

    Request body:
    {
        "address": "dydx1...",
        "subaccountNumber": 0  (可选，默认为 0)
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        address = data.get('address', '').strip()
        subaccount_number = data.get('subaccountNumber', 0)

        if not address:
            return jsonify({
                'success': False,
                'error': '请提供钱包地址 (address)'
            }), 400

        result = get_dydx_orders(address, subaccount_number)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/dydx/funding', methods=['POST'])
def get_dydx_funding_api():
    """
    查询 dYdX 资金费支付历史

    Request body:
    {
        "address": "dydx1...",
        "subaccountNumber": 0,  (可选)
        "limit": 10  (可选)
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        address = data.get('address', '').strip()
        subaccount_number = data.get('subaccountNumber', 0)
        limit = data.get('limit', 10)

        if not address:
            return jsonify({
                'success': False,
                'error': '请提供钱包地址 (address)'
            }), 400

        result = get_dydx_funding_payments(address, subaccount_number, limit)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/dydx/full', methods=['POST'])
def get_dydx_full_api():
    """
    查询 dYdX 地址完整信息（余额 + 仓位 + 质押）

    Request body:
    {
        "address": "dydx1..."
    }
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'error': '请求体不能为空'
            }), 400

        address = data.get('address', '').strip()

        if not address:
            return jsonify({
                'success': False,
                'error': '请提供钱包地址 (address)'
            }), 400

        result = get_dydx_full_info(address)
        return jsonify(result)

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/dydx/markets', methods=['GET'])
def get_dydx_markets_api():
    """获取 dYdX 市场信息"""
    result = get_dydx_markets()
    return jsonify(result)


# =============================================================================
# Rate Limit Configuration API Endpoints
# =============================================================================

@app.route('/api/rate-limit/config', methods=['GET'])
def get_rate_limit_config():
    """获取当前API频率限制配置"""
    try:
        config_data = rate_limiter.get_config()
        return jsonify({
            'success': True,
            'config': config_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'获取配置失败: {str(e)}'
        }), 500


@app.route('/api/rate-limit/config', methods=['POST'])
def update_rate_limit_config():
    """
    更新API频率限制配置

    请求体格式:
    {
        "config": {
            "eth_rpc": {
                "enabled": true,
                "min_interval": 0.1
            },
            "kamino_api": {
                "enabled": true,
                "min_interval": 0.5
            },
            ...
        }
    }
    """
    try:
        data = request.get_json()

        if not data or 'config' not in data:
            return jsonify({
                'success': False,
                'error': '请求体必须包含 config 字段'
            }), 400

        new_config = data['config']

        # 验证配置格式
        for api_type, api_config in new_config.items():
            if not isinstance(api_config, dict):
                return jsonify({
                    'success': False,
                    'error': f'配置格式错误: {api_type}'
                }), 400

            if 'min_interval' in api_config:
                try:
                    min_interval = float(api_config['min_interval'])
                    if min_interval < 0:
                        return jsonify({
                            'success': False,
                            'error': f'min_interval 不能为负数: {api_type}'
                        }), 400
                except (ValueError, TypeError):
                    return jsonify({
                        'success': False,
                        'error': f'min_interval 必须是数字: {api_type}'
                    }), 400

        # 保存配置
        if rate_limiter.save_config(new_config):
            return jsonify({
                'success': True,
                'message': '配置已保存',
                'config': new_config
            })
        else:
            return jsonify({
                'success': False,
                'error': '保存配置失败'
            }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


@app.route('/api/rate-limit/config/reset', methods=['POST'])
def reset_rate_limit_config():
    """重置API频率限制配置为默认值"""
    try:
        default_config = rate_limiter.get_default_config()
        if rate_limiter.save_config(default_config):
            return jsonify({
                'success': True,
                'message': '配置已重置为默认值',
                'config': default_config
            })
        else:
            return jsonify({
                'success': False,
                'error': '重置配置失败'
            }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'服务器错误: {str(e)}'
        }), 500


if __name__ == '__main__':
    print(f"🚀 多链钱包余额监控服务启动中...")
    print(f"📊 支持的区块链: {', '.join(config.SUPPORTED_CHAINS.values())}")
    print(f"💰 支持 DeFi 代币查询: AAVE, UNI, JUP, KAMINO, OSMO, DYDX, USDT, USDC 等")
    print(f"📈 支持 DeFi 仓位查询:")
    print(f"   - ETH: Aave V3, Lido")
    print(f"   - SOL: Kamino, Jupiter")
    print(f"   - Cosmos: Osmosis LP/Staking, dYdX Perpetuals")
    print(f"🌐 访问地址: http://{config.HOST}:{config.PORT}")
    print(f"📖 API 文档:")
    print(f"   - 支持的链: http://{config.HOST}:{config.PORT}/api/supported_chains")
    print(f"   - 支持的代币: http://{config.HOST}:{config.PORT}/api/supported_tokens")
    print(f"   - Cosmos 余额: POST /api/cosmos/balance")
    print(f"   - dYdX 仓位: POST /api/dydx/positions")

    app.run(
        host=config.HOST,
        port=config.PORT,
        debug=config.DEBUG
    )
