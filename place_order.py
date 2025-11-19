import os
import time
import hashlib
import base64
import json
import requests
from datetime import datetime, timezone
from ecdsa import SigningKey, SECP256k1
from ecdsa.util import sigencode_der

# --- CONFIGURATION ---
# To set these in your terminal:
# export DYDX_API_KEY_STRING="the_api_key_string_from_the_ui"
# export DYDX_API_WALLET_ADDRESS="your_dydx_address"
# export DYDX_API_WALLET_PRIVATE_KEY="your_private_key"

API_KEY_STRING = os.getenv("DYDX_API_KEY_STRING")
API_WALLET_ADDRESS = os.getenv("DYDX_API_WALLET_ADDRESS")
API_WALLET_PRIVATE_KEY = os.getenv("DYDX_API_WALLET_PRIVATE_KEY")

# dYdX REST API Endpoints
DYDX_API_BASE = "https://indexer.dydx.trade"
MARKET_ENDPOINT = f"{DYDX_API_BASE}/v4/perpetualMarkets"
ORDER_ENDPOINT = f"{DYDX_API_BASE}/v4/orders"

# The market we are trading
MARKET = "SOL-USD"

def get_iso_timestamp():
    """Returns the current ISO 8601 timestamp with microseconds."""
    return datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')

def sign_message_ecdsa(message: str, private_key_str: str):
    """Signs a message using the ECDSA library. Handles hex keys with a '0x' prefix."""
    clean_key_str = private_key_str[2:] if private_key_str.startswith('0x') else private_key_str
    raw_private_key = bytes.fromhex(clean_key_str)
    signing_key = SigningKey.from_string(raw_private_key, curve=SECP256k1)
    signature_der = signing_key.sign(message.encode('utf-8'), hashfunc=hashlib.sha256, sigencode=sigencode_der)
    return base64.b64encode(signature_der).decode('utf-8')

def place_market_order(side, size):
    """Places a market order on dYdX using direct REST API calls."""
    if not all([API_KEY_STRING, API_WALLET_ADDRESS, API_WALLET_PRIVATE_KEY]):
        print("ERROR: API credentials not found.")
        print("Please set DYDX_API_KEY_STRING, DYDX_API_WALLET_ADDRESS, and DYDX_API_WALLET_PRIVATE_KEY.")
        return None

    print(f"--- Placing Market Order ---")
    print(f"Side: {side}")
    print(f"Size: {size} SOL")
    print(f"Market: {MARKET}")
    print(f"Network: MAINNET")
    print("--------------------------")
    print("WARNING: THIS IS A LIVE ORDER ON MAINNET.")

    try:
        markets_response = requests.get(MARKET_ENDPOINT)
        markets_response.raise_for_status()
        markets_data = markets_response.json()['markets']
        market_id = markets_data[MARKET]['clobPairId']

        timestamp = get_iso_timestamp()
        order_payload = {
            "marketId": market_id,
            "side": side,
            "size": str(size),
            "timeInForce": "IOC",
            "reduceOnly": False,
            "orderType": "MARKET",
            "subaccountId": {
                "address": API_WALLET_ADDRESS,
                "subaccountNumber": 0
            }
        }
        
        request_path = "/v4/orders"
        message = f"{request_path}{timestamp}{json.dumps(order_payload, separators=(',', ':'))}"
        signature = sign_message_ecdsa(message, API_WALLET_PRIVATE_KEY)

        headers = {
            "DYDX-SIGNATURE": signature,
            "DYDX-TIMESTAMP": timestamp,
            "DYDX-API-KEY": API_KEY_STRING, # Use the dedicated API Key string here
            "Content-Type": "application/json"
        }

        response = requests.post(ORDER_ENDPOINT, headers=headers, json=order_payload)
        response.raise_for_status()

        print(f"✅ Order placed successfully!")
        print(f"Response: {response.json()}")
        return response.json()

    except requests.exceptions.HTTPError as e:
        print(f"❌ ERROR placing order: {e}")
        print(f"Response Body: {e.response.text}")
        return None
    except Exception as e:
        print(f"❌ An unexpected error occurred: {e}")
        return None

if __name__ == "__main__":
    if len(os.sys.argv) != 3:
        print("Usage: python3 place_order.py <SIDE> <SIZE>")
        print("Example: python3 place_order.py BUY 0.01")
    else:
        side_arg = os.sys.argv[1].upper()
        size_arg = float(os.sys.argv[2])
        if side_arg in ['BUY', 'SELL']:
            place_market_order(side_arg, size_arg)
        else:
            print("Invalid side. Use 'BUY' or 'SELL'.")