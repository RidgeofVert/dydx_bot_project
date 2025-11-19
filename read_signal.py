import time
import os
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# --- CONFIGURATION ---
DASHBOARD_FILE_PATH = "dYdX Control Panel v3.html" # Path to your LOCAL dashboard file

def read_live_signal(account_equity, current_position):
    """
    Opens the dashboard, inputs account balance and current position, and reads the live signal.
    The browser window is left open.
    """
    print("DEBUG: Script started. Launching browser...")
    
    # --- NEW DEBUG LINE ---
    print(f"DEBUG: Received position from main bot: {current_position}")

    # Setup Chrome WebDriver
    options = webdriver.ChromeOptions()
    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()), options=options)
    print("DEBUG: Browser launched successfully.")

    signal = None
    try:
        print("DEBUG: Entering try block...")
        # Open the local HTML file
        file_path = f"file://{os.path.abspath(DASHBOARD_FILE_PATH)}"
        driver.get(file_path)
        wait = WebDriverWait(driver, 20) # Wait up to 20 seconds

        # --- Step 1: Fill the Account Balance ---
        print(f"Waiting for the 'Account Balance ($):' field...")
        account_balance_input = wait.until(EC.visibility_of_element_located((By.ID, 'account-balance')))
        account_balance_input.clear()
        account_balance_input.send_keys(str(account_equity))
        print(f"-> Filled 'Account Balance ($):' with '{account_equity}'.")

        # --- Step 2: Fill the Open Position ---
        print(f"Waiting for the 'Open Position' field...")
        open_position_input = wait.until(EC.visibility_of_element_located((By.ID, 'opposite-sol')))
        open_position_input.clear()
        open_position_input.send_keys(str(abs(current_position)))
        print(f"-> Filled 'Open Position' with '{abs(current_position)}'.")

        # --- Step 3: Wait for and read the signal ---
        print("Waiting for signal to be calculated...")
        for i in range(30):
            time.sleep(1)
            try:
                suggestion_element = driver.find_element(By.ID, 'position-suggestion')
                suggestion_text = suggestion_element.text.strip()

                if suggestion_text and "No order needed" not in suggestion_text:
                    print(f"Signal found: '{suggestion_text}'")
                    
                    parts = suggestion_text.split()
                    action = parts[0]
                    size = float(parts[1])
                    
                    price_element = driver.find_element(By.ID, 'next-entry-price')
                    price = float(price_element.get_attribute('textContent'))
                    
                    signal = {
                        "action": action,
                        "size": size,
                        "price": price
                    }
                    print("--- Signal successfully parsed. Browser will remain open. ---")
                    print("DEBUG: About to break from loop.")
                    break 
            except:
                pass
        
        if not signal:
            print("Could not find a signal after 30 seconds.")

    except Exception as e:
        print(f"DEBUG: An error occurred in the main try block: {e}")

    else:
        print("DEBUG: Try block completed without errors. The browser should remain open.")

    print("DEBUG: Function finished. Returning signal.")
    return signal

# --- Main execution block ---
if __name__ == "__main__":
    print("Starting live signal reader...")
    print("-" * 20)
    
    # We will use dummy values for this standalone test
    dummy_balance = 40.41 
    dummy_position = 0.0 # Test with a flat position
    signal = read_live_signal(dummy_balance, dummy_position)
    
    if signal:
        print("\n--- SIGNAL FOUND ---")
        print(f"Action: {signal['action']}")
        print(f"Size: {signal['size']} SOL")
        print(f"Price: ${signal['price']}")
        print("---------------------")
    else:
        print("\n--- NO SIGNAL FOUND ---")
        print("The dashboard did not provide a trade signal.")
        print("---------------------")