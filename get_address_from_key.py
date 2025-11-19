import os
from ecdsa import SigningKey, SECP256k1
from eth_keys import keys
import hashlib

# Get the key from the environment variable
private_key_str = os.getenv("DYDX_API_WALLET_PRIVATE_KEY")

if not private_key_str:
    print("ERROR: DYDX_API_WALLET_PRIVATE_KEY is not set.")
else:
    # Strip the '0x' prefix
    clean_key_str = private_key_str[2:] if private_key_str.startswith('0x') else private_key_str
    
    # Decode the key from hex to bytes
    raw_private_key = bytes.fromhex(clean_key_str)
    
    # Create an ECDSA private key object
    signing_key = SigningKey.from_string(raw_private_key, curve=SECP256k1)
    
    # Get the public key
    public_key = signing_key.get_verifying_key()
    
    # The dYdX address is the last 20 bytes of the Keccak-256 hash of the public key,
    # prefixed with 'dydx'. This is the same as an Ethereum address.
    public_key_bytes = public_key.to_string("compressed")[1:] # Remove prefix
    keccak_hash = hashlib.sha3_256(public_key_bytes).digest()
    address_bytes = keccak_hash[-20:]
    
    # Format the address
    dydx_address = "dydx1" + address_bytes.hex()
    
    print("--- Derived dYdX Address ---")
    print(f"The dYdX address for your private key is:\n{dydx_address}")
    print("-----------------------------")
    print("\nPlease compare this to the DYDX_API_WALLET_ADDRESS you have set.")
    print("They must be EXACTLY the same.")
