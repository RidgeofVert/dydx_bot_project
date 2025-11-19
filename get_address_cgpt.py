import asyncio
from dydx_v4_client.wallet import Wallet
from dydx_v4_client.node.client import NodeClient
from dydx_v4_client.network import make_insecure

MNEMONIC = "orient try plug alpha mail icon syrup ensure duty mother sausage alpha dignity crystal embody debris island similar victory fancy width cattle group refuse"

# Full mainnet config for make_insecure (positional args!)
def NETWORK():
    return make_insecure(
        "grpc-dydx-mainnet.polkachu.com:443",      # gRPC node
        "https://indexer.dydx.trade/v4",           # REST indexer
        "wss://indexer.dydx.trade/v4/ws",          # WebSocket indexer
    )

async def main():
    # Connect to node
    node = await NodeClient.connect(NETWORK().node)

    # Derive wallet (address=None tells SDK to derive automatically)
    wallet = await Wallet.from_mnemonic(
        node=node,
        mnemonic=MNEMONIC,
        address=None
    )

    print("\nDerived dYdX v4 Trading Wallet Address:")
    print(wallet.address)
    print("\nUse this value as DYDX_ADDRESS in your trading script.\n")

if __name__ == "__main__":
    asyncio.run(main())
