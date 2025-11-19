import requests
import json

# The correct endpoint for perpetual markets
MARKET_ENDPOINT = "https://indexer.dydx.trade/v4/perpetualMarkets"

print(f"Fetching data from: {MARKET_ENDPOINT}")

try:
    response = requests.get(MARKET_ENDPOINT)
    response.raise_for_status()  # Raise an exception for bad status codes
    
    data = response.json()
    
    print("--- RAW JSON RESPONSE ---")
    # Use json.dumps to pretty-print the JSON so it's easy to read
    print(json.dumps(data, indent=2))
    print("-------------------------")

    # Let's also print the top-level keys
    print("--- TOP-LEVEL KEYS IN RESPONSE ---")
    print(data.keys())
    print("----------------------------------")

except requests.exceptions.HTTPError as e:
    print(f"❌ ERROR fetching data: {e}")
    print(f"Response Body: {e.response.text}")
except Exception as e:
    print(f"❌ An unexpected error occurred: {e}")
