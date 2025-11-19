import sys
import os

# Add the project directory to the Python path to import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import the functions from our other scripts
from read_signal import read_live_signal
from check_position import get_current_position, get_account_balance

# --- CONFIGURATION ---
MARKET = "SOL-USD"

def make_decision():
    """
    The main logic of the bot.
    1. Gets the current position and balance from dYdX.
    2. Passes them to the signal reader to get the latest signal.
    3. Compares the signal and the position and decides on an action.
    """
    print("="*40)
    print("  dYdX Trading Bot - Making Decision")
    print("="*40)
    
    # --- Step 1: Get Account Data ---
    print("\n[1] Fetching account data from dYdX...")
    balance = get_account_balance()
    current_position = get_current_position()
    
    if balance is None or current_position is None:
        print("\n--- DECISION: FAILED ---")
        print("Could not get account data. Aborting to avoid errors.")
        print("="*40)
        return

    # --- Step 2: Get Latest Signal ---
    print("\n[2] Reading latest signal from dashboard...")
    # --- CORRECTED LINE: We now pass the balance and position to the signal reader
    signal = read_live_signal(balance, current_position)
    
    if signal is None:
        print("\n--- DECISION: FAILED ---")
        print("Could not get a signal from the dashboard. Aborting.")
        print("="*40)
        return

    # --- Step 3: Make the Decision ---
    print("\n[3] Analyzing data and making a decision...")
    signal_action = signal['action']
    signal_size = signal['size']
    signal_price = signal['price']
    
    print(f"  -> Current Position: {current_position} SOL")
    print(f"  -> Latest Signal:   {signal_action} {signal_size} SOL at ${signal_price}")

    # Decision Logic
    if current_position == 0.0: # We are flat
        if signal_action == "Buy":
            order_size = signal_size
            print(f"\n--- DECISION: PLACE BUY ORDER ---")
            print(f"Action: OPEN LONG by buying {order_size} SOL at ${signal_price}.")
        elif signal_action == "Sell":
            order_size = signal_size
            print(f"\n--- DECISION: PLACE SELL ORDER ---")
            print(f"Action: OPEN SHORT by selling {order_size} SOL at ${signal_price}.")
            
    elif current_position > 0.0: # We are currently long
        if signal_action == "Sell":
            # Calculate the total size needed to close the long and open a short
            order_size = current_position + signal_size
            print(f"\n--- DECISION: PLACE SELL ORDER ---")
            print(f"Action: CLOSE LONG ({current_position} SOL) and OPEN SHORT ({signal_size} SOL).")
            print(f"Total Order Size: SELL {order_size} SOL at ${signal_price}.")
        else: # Signal is "Buy"
            print("\n--- DECISION: HOLD ---")
            print("Action: Already long, and signal is to buy. No action needed.")
            
    elif current_position < 0.0: # We are currently short
        if signal_action == "Buy":
            # Calculate the total size needed to close the short and open a long
            # Note: current_position is negative, so we add its absolute value
            order_size = abs(current_position) + signal_size
            print(f"\n--- DECISION: PLACE BUY ORDER ---")
            print(f"Action: CLOSE SHORT ({abs(current_position)} SOL) and OPEN LONG ({signal_size} SOL).")
            print(f"Total Order Size: BUY {order_size} SOL at ${signal_price}.")
        else: # Signal is "Sell"
            print("\n--- DECISION: HOLD ---")
            print("Action: Already short, and signal is to sell. No action needed.")
            
    print("="*40)


# --- Main execution block ---
if __name__ == "__main__":
    make_decision()
    
    # --- ADD THESE LINES ---
    print("\nBot run complete. Press Enter to close the script and browser.")
    input() # This line pauses the script until you press Enter