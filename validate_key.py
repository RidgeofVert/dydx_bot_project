import os
import base64

# Get the key from the environment variable
private_key_str = os.getenv("DYDX_API_WALLET_PRIVATE_KEY")

if not private_key_str:
    print("ERROR: DYDX_API_WALLET_PRIVATE_KEY is not set.")
else:
    print(f"--- Key Validation ---")
    print(f"Key string: '{private_key_str}'")
    print(f"Length of key string: {len(private_key_str)} characters")
    print("----------------------")

    # Try to decode as Base64
    try:
        decoded_bytes = base64.b64decode(private_key_str, validate=True)
        print(f"✅ Successfully decoded as BASE64.")
        print(f"Decoded byte length: {len(decoded_bytes)} bytes.")
        # A valid secp256k1 private key is 32 bytes.
        if len(decoded_bytes) == 32:
            print("✅ Decoded length is correct (32 bytes).")
        else:
            print(f"❌ Decoded length is incorrect. Expected 32 bytes, got {len(decoded_bytes)}.")
    except Exception as e:
        print(f"❌ Failed to decode as BASE64. Error: {e}")

    # Try to decode as Hex
    try:
        decoded_bytes = bytes.fromhex(private_key_str)
        print(f"✅ Successfully decoded as HEX.")
        print(f"Decoded byte length: {len(decoded_bytes)} bytes.")
        if len(decoded_bytes) == 32:
            print("✅ Decoded length is correct (32 bytes).")
        else:
            print(f"❌ Decoded length is incorrect. Expected 32 bytes, got {len(decoded_bytes)}.")
    except Exception as e:
        print(f"❌ Failed to decode as HEX. Error: {e}")
