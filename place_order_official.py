import os
import asyncio
import time
from functools import partial

from v4_proto.dydxprotocol.clob.order_pb2 import Order
from dydx_v4_client import MAX_CLIENT_ID, OrderFlags
from dydx_v4_client.indexer.rest.constants import OrderType, OrderExecution
from dydx_v4_client.indexer.rest.indexer_client import IndexerClient
from dydx_v4_client.network import make_insecure, mainnet_node
from dydx_v4_client.node.client import NodeClient
from dydx_v4_client.node.market import Market, since_now
from dydx_v4_client.wallet import Wallet

# =====================================================
#              🔐  USER CONFIGURATION
# =====================================================

# Your 12–24 word mnemonic (fill this yourself)
DYDX_MNEMONIC = "orient try plug alpha mail icon syrup ensure duty mother sausage alpha dignity crystal embody debris island similar victory fancy width cattle group refuse"

# Your dYdX v4 on-chain address (starts with dydx1...)
DYDX_ADDRESS = "dydx1sqcjxrq5v99cg6w5szu43mkdrhvgmahtzfwpep"

# 0 for most users unless you're using subaccounts
DYDX_SUBACCOUNT = 0

# Order parameters
ORDER_MARKET = "SOL-USD"
ORDER_SIZE = 0.01     # size in base units
ORDER_EXPIRATION_SEC = 60
ORDER_SIDE = Order.Side.SIDE_BUY
# =====================================================


# Network configuration using the direct IP to bypass DNS
NETWORK = partial(
    make_insecure,
    mainnet_node,
    node_url="65.109.91.49:443",               # <-- Use the direct IP for grpc.dydx.trade
    rest_indexer="https://indexer.dydx.trade",
    websocket_indexer="wss://indexer.dydx.trade/v4/ws",
)


# =====================================================
#                  MAIN LOGIC
# =====================================================
async def main():

    print("\n🚀 Connecting to dYdX v4 mainnet using direct IP...")

    # Connect to node + indexer
    node = await NodeClient.connect(NETWORK().node)
    indexer = IndexerClient(NETWORK().rest_indexer)

    print("→ Connected successfully.")

    # Load market information
    market_data = await indexer.markets.get_perpetual_markets(ORDER_MARKET)
    market = Market(market_data["markets"][ORDER_MARKET])

    print(f"\n📄 Preparing order for {ORDER_MARKET}")
    print(f"→ Side: {'BUY' if ORDER_SIDE == Order.Side.SIDE_BUY else 'SELL'}")
    print(f"→ Size: {ORDER_SIZE}")

    # Load wallet from mnemonic
    wallet = await Wallet.from_mnemonic(node, DYDX_MNEMONIC, DYDX_ADDRESS)

    # Safe unique client ID
    client_id = int(time.time_ns()) % MAX_CLIENT_ID

    # Build order_id for on-chain
    order_id = market.order_id(
        address=DYDX_ADDRESS,
        subaccount_number=DYDX_SUBACCOUNT,
        client_id=client_id,
        order_flags=OrderFlags.LONG_TERM,
    )

    # =====================================================
    #            CREATE MARKET ORDER OBJECT
    # =====================================================
    order = market.order(
        order_id=order_id,
        order_type=OrderType.MARKET,
        side=ORDER_SIDE,
        size=ORDER_SIZE,
        price=0,   # Always 0 for MARKET orders
        time_in_force=Order.TIME_IN_FORCE_FILL_OR_KILL,
        reduce_only=False,
        post_only=False,
        good_til_block_time=since_now(seconds=ORDER_EXPIRATION_SEC),
        execution=OrderExecution.DEFAULT,
        conditional_order_trigger_subticks=0,
    )

    print("\n📤 Broadcasting order to the chain...\n")

    try:
        result = await node.place_order(wallet, order)
        print("✅ ORDER SUCCESSFULLY BROADCASTED")
        print("Order ID:", order_id)
        print("Node Response:", result)

    except Exception as e:
        print("\n❌ FAILED TO PLACE ORDER")
        print("Error:", e)


# Run async main
if __name__ == "__main__":
    asyncio.run(main())