import asyncio
import json
import websockets

# --- CONFIGURATION ---
# dYdX V4 Public Websocket Endpoint
DYDX_WS_URL = "wss://indexer.dydx.trade/v4/ws"

# The market we want to watch
MARKET = "SOL-USD"

# This will hold our live order book
# Structure: {'price': 'size'}
order_book = {
    'bids': {},
    'asks': {}
}

def print_best_bid_ask():
    """Calculates and prints the best bid and ask from the current order book."""
    # Best bid is the highest price
    if order_book['bids']:
        best_bid_price = max(order_book['bids'].keys())
        print(f"BID: ${best_bid_price:<10} | ASK: ", end='')

    # Best ask is the lowest price
    if order_book['asks']:
        best_ask_price = min(order_book['asks'].keys())
        print(f"${best_ask_price}", end='\r')

async def watch_orderbook():
    """
    Connects to the dYdX V4 websocket, maintains a live order book,
    and prints the best bid and ask prices in real-time.
    """
    global order_book
    print(f"Connecting to dYdX websocket to watch {MARKET}...")
    
    try:
        async with websockets.connect(DYDX_WS_URL) as websocket:
            print("-> Connection successful.")
            
            # 1. Subscribe to the order book channel for our market
            subscribe_message = {
                "type": "subscribe",
                "channel": "v4_orderbook",
                "id": MARKET
            }
            await websocket.send(json.dumps(subscribe_message))
            print(f"-> Subscribed to order book for {MARKET}.")
            print("-" * 40)
            
            # 2. Listen for incoming messages
            async for message in websocket:
                data = json.loads(message)
                
                # Handle the initial full snapshot
                if data.get('type') == 'subscribed':
                    contents = data.get('contents', {})
                    bids_snapshot = contents.get('bids', [])
                    asks_snapshot = contents.get('asks', [])
                    
                    # Populate the order book from the snapshot
                    for bid in bids_snapshot:
                        price = bid['price']
                        size = bid['size']
                        order_book['bids'][price] = size
                    for ask in asks_snapshot:
                        price = ask['price']
                        size = ask['size']
                        order_book['asks'][price] = size
                    
                    print_best_bid_ask()

                # Handle streaming updates
                elif data.get('type') == 'channel_data':
                    contents = data.get('contents', {})
                    bids_update = contents.get('bids', [])
                    asks_update = contents.get('asks', [])
                    
                    # Update the bids
                    for price, size in bids_update:
                        if float(size) == 0: # Size of 0 means remove the price level
                            if price in order_book['bids']:
                                del order_book['bids'][price]
                        else:
                            order_book['bids'][price] = size
                    
                    # Update the asks
                    for price, size in asks_update:
                        if float(size) == 0: # Size of 0 means remove the price level
                            if price in order_book['asks']:
                                del order_book['asks'][price]
                        else:
                            order_book['asks'][price] = size
                    
                    print_best_bid_ask()

    except Exception as e:
        print(f"\nAn error occurred: {e}")
        print("Could not connect to the websocket. Please check your network or the URL.")

# --- Main execution block ---
if __name__ == "__main__":
    try:
        asyncio.run(watch_orderbook())
    except KeyboardInterrupt:
        print("\nWatcher stopped by user.")