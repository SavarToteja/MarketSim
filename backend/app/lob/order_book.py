from collections import deque
from typing import Dict, List, Optional, Tuple

from sortedcontainers import SortedDict

from .order import Order, OrderStatus, Side


class PriceLevel:
    def __init__(self, price: float):
        self.price = price
        self.queue: deque[Order] = deque()
        self.total_quantity: float = 0.0

    def add_order(self, order: Order) -> None:
        self.queue.append(order)
        self.total_quantity += order.remaining

    def peek(self) -> Optional[Order]:
        return self.queue[0] if self.queue else None

    def remove_front(self) -> Optional[Order]:
        if not self.queue:
            return None
        order = self.queue.popleft()
        self.total_quantity -= order.remaining
        return order

    def remove_order(self, order_id: str) -> Optional[Order]:
        for i, order in enumerate(self.queue):
            if order.order_id == order_id:
                removed = order
                del self.queue[i]
                self.total_quantity -= removed.remaining
                return removed
        return None

    def adjust_quantity(self, delta: float) -> None:
        self.total_quantity -= delta

    def is_empty(self) -> bool:
        return len(self.queue) == 0


class LimitOrderBook:
    def __init__(self):
        # bids: key = -price so SortedDict index 0 = best (highest) bid
        self._bids: SortedDict = SortedDict()
        # asks: key = +price so SortedDict index 0 = best (lowest) ask
        self._asks: SortedDict = SortedDict()
        self._order_index: Dict[str, Tuple[Order, Side]] = {}

    # ------------------------------------------------------------------
    # Public interface
    # ------------------------------------------------------------------

    def add_limit_order(self, order: Order) -> None:
        assert order.price is not None, "Limit order must have a price"
        if order.side == Side.BID:
            level = self._get_or_create_bid(order.price)
        else:
            level = self._get_or_create_ask(order.price)
        level.add_order(order)
        self._order_index[order.order_id] = (order, order.side)

    def cancel_order(self, order_id: str) -> Optional[Order]:
        entry = self._order_index.pop(order_id, None)
        if entry is None:
            return None
        order, side = entry
        price = order.price
        if side == Side.BID:
            level = self._bids.get(-price)
            if level:
                level.remove_order(order_id)
                if level.is_empty():
                    del self._bids[-price]
        else:
            level = self._asks.get(price)
            if level:
                level.remove_order(order_id)
                if level.is_empty():
                    del self._asks[price]
        order.status = OrderStatus.CANCELLED
        return order

    def best_bid(self) -> Optional[float]:
        if not self._bids:
            return None
        return -self._bids.keys()[0]

    def best_ask(self) -> Optional[float]:
        if not self._asks:
            return None
        return self._asks.keys()[0]

    def mid_price(self) -> Optional[float]:
        bid = self.best_bid()
        ask = self.best_ask()
        if bid is None or ask is None:
            return None
        return (bid + ask) / 2.0

    def spread(self) -> Optional[float]:
        bid = self.best_bid()
        ask = self.best_ask()
        if bid is None or ask is None:
            return None
        return ask - bid

    def get_bids_snapshot(self, depth: int = 10) -> List[Tuple[float, float]]:
        result = []
        for key in self._bids.keys()[:depth]:
            level: PriceLevel = self._bids[key]
            result.append((-key, level.total_quantity))
        return result

    def get_asks_snapshot(self, depth: int = 10) -> List[Tuple[float, float]]:
        result = []
        for key in self._asks.keys()[:depth]:
            level: PriceLevel = self._asks[key]
            result.append((key, level.total_quantity))
        return result

    def get_best_bid_level(self) -> Optional[PriceLevel]:
        if not self._bids:
            return None
        return self._bids.peekitem(0)[1]

    def get_best_ask_level(self) -> Optional[PriceLevel]:
        if not self._asks:
            return None
        return self._asks.peekitem(0)[1]

    def remove_bid_level_if_empty(self, price: float) -> None:
        key = -price
        level = self._bids.get(key)
        if level and level.is_empty():
            del self._bids[key]

    def remove_ask_level_if_empty(self, price: float) -> None:
        level = self._asks.get(price)
        if level and level.is_empty():
            del self._asks[price]

    def deregister_order(self, order_id: str) -> None:
        self._order_index.pop(order_id, None)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_or_create_bid(self, price: float) -> PriceLevel:
        key = -price
        if key not in self._bids:
            self._bids[key] = PriceLevel(price)
        return self._bids[key]

    def _get_or_create_ask(self, price: float) -> PriceLevel:
        if price not in self._asks:
            self._asks[price] = PriceLevel(price)
        return self._asks[price]
