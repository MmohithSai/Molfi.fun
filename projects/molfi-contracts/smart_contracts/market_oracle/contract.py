from algopy import ARC4Contract, Account, Global, Txn, UInt64, BoxMap, GlobalState
from algopy.arc4 import abimethod, Struct, UInt64 as ARC4UInt64

class PriceData(Struct):
    price: ARC4UInt64
    timestamp: ARC4UInt64

class MarketOracle(ARC4Contract):
    def __init__(self) -> None:
        self.operator = GlobalState(Account)
        
        # Define BoxMap for prices, keyed by UInt64
        self.prices = BoxMap(UInt64, PriceData)

    @abimethod(create="require")
    def create(self, operator: Account) -> None:
        self.operator.value = operator

    @abimethod
    def set_operator(self, new_operator: Account) -> None:
        assert Txn.sender == Global.creator_address, "Only creator"
        self.operator.value = new_operator

    @abimethod
    def update_price(self, market_id: UInt64, price: UInt64, timestamp: UInt64) -> None:
        assert Txn.sender == self.operator.value, "Only operator"
        
        self.prices[market_id] = PriceData(
            price=ARC4UInt64(price),
            timestamp=ARC4UInt64(timestamp)
        )

    @abimethod(readonly=True)
    def get_price(self, market_id: UInt64) -> ARC4UInt64:
        assert market_id in self.prices, "Market not found"
        return self.prices[market_id].price
