import requests

# --- CONFIGURATION ---
# IMPORTANT: PASTE YOUR DYDX ADDRESS HERE
DYDX_ADDRESS = "dydx180jyfwphtxpza32hhm3wuf6mzsy98zhkap2kuu"

# CORRECT dYdX v4 Indexer API Endpoint
INDEXER_REST_URL = "https://indexer.dydx.trade"
MARKET = "SOL-USD" # The market you want to check

def get_current_position():
    """
    Queries the dYdX Indexer to get the current open position for a specific market.
    Returns the position size (float) or 0 if no position is found.
    """
    print(f"Checking position for address: {DYDX_ADDRESS} on market: {MARKET}")
    
    # The correct API endpoint for address data (without /subaccounts)
    url = f"{INDEXER_REST_URL}/v4/addresses/{DYDX_ADDRESS}"
    
    try:
        # Make the GET request
        response = requests.get(url)
        response.raise_for_status()

        data = response.json()
        
        current_position_size = 0.0  # Default to 0 (flat)

        # The response contains a list of subaccounts
        subaccounts = data.get('subaccounts', [])
        
        # Find the position for our specific market within the first subaccount
        if subaccounts:
            first_subaccount = subaccounts[0]
            open_positions = first_subaccount.get('openPerpetualPositions', {})
            
            if MARKET in open_positions:
                position_data = open_positions[MARKET]
                # Found it! Get the size.
                # Size will be positive for long, negative for short.
                current_position_size = float(position_data.get('size', 0))
                print(f"-> Found open position for {MARKET}.")
            else:
                print(f"-> No open position found for {MARKET}. You are currently flat.")
        else:
            print("-> No subaccounts found for this address.")

        return current_position_size

    except requests.exceptions.RequestException as e:
        print(f"ERROR: Failed to connect to the dYdX API. {e}")
        return None
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        return None

def get_account_balance():
    """
    Queries the dYdX Indexer to get the total equity for the account.
    Returns the equity (float) or None if it fails.
    """
    print("Fetching account balance from dYdX...")
    
    url = f"{INDEXER_REST_URL}/v4/addresses/{DYDX_ADDRESS}"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        subaccounts = data.get('subaccounts', [])
        
        if subaccounts:
            first_subaccount = subaccounts[0]
            equity = float(first_subaccount.get('equity', 0))
            print(f"-> Account Equity Found: ${equity}")
            return equity
        else:
            print("-> No subaccounts found, cannot get balance.")
            return None
            
    except Exception as e:
        print(f"ERROR: Failed to get account balance. {e}")
        return None

# --- Main execution block ---
if __name__ == "__main__":
    print("--- Starting dYdX Account Check ---")
    
    # Call the new balance function
    balance = get_account_balance()
    
    # Call the position function
    position_size = get_current_position()
        
    if position_size is not None and balance is not None:
        print("\n--- RESULTS ---")
        print(f"Account Equity: ${balance}")
        if position_size > 0:
            print(f"Current Position: LONG {abs(position_size)} {MARKET.split('-')[0]}.")
        elif position_size < 0:
            print(f"Current Position: SHORT {abs(position_size)} {MARKET.split('-')[0]}.")
        else:
            print(f"Current Position: FLAT on {MARKET}.")
        print("---------------")