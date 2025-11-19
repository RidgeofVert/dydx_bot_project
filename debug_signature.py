import os
import json
import time
import base64
import hmac
import hashlib

# --- CONFIGURATION ---
# Make sure these are set in your terminal
API_WALLET_ADDRESS = os.getenv("DYDX_API_WALLET_ADDRESS")
API_WALLET_PRIVATE_KEY = os.getenv("DYDX_API_WALLET_PRIVATE_KEY")

# --- Helper Functions (copied from place_order.py) ---
def get_iso_timestamp():
    """Returns the current ISO 8601 timestamp."""
    return time.strftime("%Y-%m-%dT%H:%M:%S.%fZ", time.gmtime())

def sign_message(message: str, private_key_str: str):
    """
    Signs a message with the given private key.
    The private key from dYdX is already in Base64 format, so we use it directly.
    """
    private_key_bytes = private_key_str.encode('utf-8')
    signature = hmac.new(private_key_bytes, message.encode('utf-8'), hashlib.sha256).digest()
    return base64.b64encode(signature).decode('utf-8')

# --- Main Debug Logic ---
if not all([API_WALLET_ADDRESS, API_WALLET_PRIVATE_KEY]):
    print("ERROR: API credentials not found in environment variables.")
else:
    # 1. Recreate the exact order payload
    market_id = "5" # We know the clobPairId for SOL-USD is 5
    timestamp = get_iso_timestamp()
    
    order_payload = {
        "marketId": market_id,
        "side": "BUY",
        "size": "0.01",
        "timeInForce": "IOC",
        "reduceOnly": False,
        "orderType": "MARKET",
        "subaccountId": {
            "address": API_WALLET_ADDRESS,
            "subaccountNumber": 0
        }
    }

    # 2. Recreate the exact message string
    request_path = "/v4/orders"
    # The separators are critical! They must be (',', ':')
    message = f"{request_path}{timestamp}{json.dumps(order_payload, separators=(',', ':'))}"
    
    # 3. Print everything for inspection
    print("--- SIGNATURE DEBUG ---")
    print(f"Request Path: {request_path}")
    print(f"Timestamp: {timestamp}")
    print("\nOrder Payload (JSON):")
    print(json.dumps(order_payload, indent=2))
    print("\nFinal Message to be Signed (concatenated string):")
    print(f"'{message}'")
    print("\nGenerated Signature:")
    print(sign_message(message, API_WALLET_PRIVATE_KEY))
    print("----------------------")