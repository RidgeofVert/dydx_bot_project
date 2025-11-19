import os
import json
from datetime import datetime, timezone
from ecdsa import SigningKey, SECP256k1
from ecdsa.util import sigencode_der
import hashlib
import base64

# --- CONFIGURATION ---
# Make sure these are set to your current credentials
API_KEY_STRING = os.getenv("DYDX_API_KEY_STRING")
API_WALLET_ADDRESS = os.getenv("DYDX_API_WALLET_ADDRESS")
API_WALLET_PRIVATE_KEY = os.getenv("DYDX_API_WALLET_PRIVATE_KEY")

# --- Helper Functions (copied from place_order.py) ---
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

# --- Main Logic to Print Request Details ---
if not all([API_KEY_STRING, API_WALLET_ADDRESS, API_WALLET_PRIVATE_KEY]):
    print("ERROR: API credentials not found in environment variables.")
    print("Please set DYDX_API_KEY_STRING, DYDX_API_WALLET_ADDRESS, and DYDX_API_WALLET_PRIVATE_KEY.")
else:
    print("--- dYdX Order Request Details ---")
    print("\n1. REQUEST HEADERS:")
    timestamp = get_iso_timestamp()
    
    # We need a dummy payload to generate the signature for the headers
    dummy_payload = {"marketId":"5","side":"BUY","size":"0.01","timeInForce":"IOC","reduceOnly":False,"orderType":"MARKET","subaccountId":{"address":API_WALLET_ADDRESS,"subaccountNumber":0}}
    message_for_signature = f"/v4/orders{timestamp}{json.dumps(dummy_payload, separators=(',', ':'))}"
    signature = sign_message_ecdsa(message_for_signature, API_WALLET_PRIVATE_KEY)

    headers = {
        "DYDX-SIGNATURE": signature,
        "DYDX-TIMESTAMP": timestamp,
        "DYDX-API-KEY": API_KEY_STRING,
        "Content-Type": "application/json"
    }
    print(json.dumps(headers, indent=2))

    print("\n2. REQUEST PAYLOAD (BODY):")
    order_payload = {
        "marketId": "5",  # clobPairId for SOL-USD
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
    print(json.dumps(order_payload, indent=2))

    print("\n3. MESSAGE USED FOR SIGNATURE:")
    # This is the exact string that was signed to create the DYDX-SIGNATURE
    message_to_sign = f"/v4/orders{timestamp}{json.dumps(order_payload, separators=(',', ':'))}"
    print(f"'{message_to_sign}'")
    
    print("\n4. FINAL ENDPOINT URL:")
    print("https://indexer.dydx.trade/v4/orders")
    
    print("\n---------------------------------")
    print("You can now copy and paste this information for dYdX support.")
