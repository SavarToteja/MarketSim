import uuid
from typing import List

from .order import Order, OrderStatus, OrderType, Side, Trade
from .order_book import LimitOrderBook, PriceLevel


class ContinuousDoubleAuction:
    def __init__(self, lob: LimitOrderBook):
        self.lob = lob

    def process_order(self, order: Order, tick: int) -> List[Trade]:
        if order.order_type == OrderType.CANCEL:
            self.lob.cancel_order(order.order_id)
            return []
        if order.order_type == OrderType.LIMIT:
            return self._process_limit(order, tick)
        if order.order_type == OrderType.MARKET:
            return self._process_market(order, tick)
        return []

    # ------------------------------------------------------------------

    def _process_limit(self, order: Order, tick: int) -> List[Trade]:
        self.lob.add_limit_order(order)
        return self._match(tick)

    def _process_market(self, order: Order, tick: int) -> List[Trade]:
        trades: List[Trade] = []
        while order.remaining > 0:
            if order.side == Side.BID:
                passive_level = self.lob.get_best_ask_level()
            else:
                passive_level = self.lob.get_best_bid_level()
            if passive_level is None:
                break
            passive = passive_level.peek()
            if passive is None:
                break
            trade = self._execute(order, passive, tick)
            trades.append(trade)
            self._cleanup_passive(passive, passive_level)
        return trades

    def _match(self, tick: int) -> List[Trade]:
        trades: List[Trade] = []
        while True:
            bid = self.lob.best_bid()
            ask = self.lob.best_ask()
            if bid is None or ask is None or bid < ask:
                break
            bid_level = self.lob.get_best_bid_level()
            ask_level = self.lob.get_best_ask_level()
            if bid_level is None or ask_level is None:
                break
            bid_order = bid_level.peek()
            ask_order = ask_level.peek()
            if bid_order is None or ask_order is None:
                break

            # Earlier timestamp = passive (resting) order
            if bid_order.timestamp <= ask_order.timestamp:
                passive, aggressive = bid_order, ask_order
                passive_level, aggressive_level = bid_level, ask_level
            else:
                passive, aggressive = ask_order, bid_order
                passive_level, aggressive_level = ask_level, bid_level

            trade = self._execute(aggressive, passive, tick)
            trades.append(trade)
            self._cleanup_passive(passive, passive_level)
            self._cleanup_aggressive(aggressive, aggressive_level)
        return trades

    def _execute(self, aggressor: Order, passive: Order, tick: int) -> Trade:
        qty = min(aggressor.remaining, passive.remaining)
        price = passive.price  # always execute at passive price

        # Update passive
        passive.filled_quantity += qty
        passive.avg_fill_price = (
            (passive.avg_fill_price * (passive.filled_quantity - qty) + price * qty)
            / passive.filled_quantity
        )
        passive_level_qty_delta = qty
        passive.status = (
            OrderStatus.FILLED if passive.remaining == 0 else OrderStatus.PARTIALLY_FILLED
        )

        # Update aggressor
        aggressor.filled_quantity += qty
        aggressor.avg_fill_price = (
            (aggressor.avg_fill_price * (aggressor.filled_quantity - qty) + price * qty)
            / aggressor.filled_quantity
        )
        aggressor.status = (
            OrderStatus.FILLED if aggressor.remaining == 0 else OrderStatus.PARTIALLY_FILLED
        )

        # Adjust passive level total_quantity
        if passive.price is not None:
            if passive.side == Side.BID:
                level = self.lob._bids.get(-passive.price)
            else:
                level = self.lob._asks.get(passive.price)
            if level:
                level.adjust_quantity(passive_level_qty_delta)

        return Trade(
            trade_id=str(uuid.uuid4()),
            aggressive_order_id=aggressor.order_id,
            passive_order_id=passive.order_id,
            price=price,
            quantity=qty,
            timestamp=tick,
            aggressor_side=aggressor.side,
            aggressive_agent_id=aggressor.agent_id,
            passive_agent_id=passive.agent_id,
        )

    def _cleanup_passive(self, passive: Order, level: PriceLevel) -> None:
        if passive.remaining == 0:
            level.remove_order(passive.order_id)
            self.lob.deregister_order(passive.order_id)
            if passive.side == Side.BID:
                self.lob.remove_bid_level_if_empty(passive.price)
            else:
                self.lob.remove_ask_level_if_empty(passive.price)

    def _cleanup_aggressive(self, aggressive: Order, level: PriceLevel) -> None:
        if aggressive.remaining == 0:
            level.remove_order(aggressive.order_id)
            self.lob.deregister_order(aggressive.order_id)
            if aggressive.side == Side.BID:
                self.lob.remove_bid_level_if_empty(aggressive.price)
            else:
                self.lob.remove_ask_level_if_empty(aggressive.price)
