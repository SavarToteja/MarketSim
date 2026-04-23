import uuid
from abc import ABC, abstractmethod
from typing import List, Optional

import numpy as np

from ..lob.order import Order, OrderType, Side


class BaseAgent(ABC):
    def __init__(
        self,
        agent_id: str,
        agent_type: str,
        initial_cash: float,
        initial_inventory: float,
        rng: np.random.Generator,
    ):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.cash = initial_cash
        self.inventory = initial_inventory
        self.rng = rng
        self.open_order_ids: List[str] = []
        self.trade_count: int = 0

    @abstractmethod
    def act(
        self,
        tick: int,
        mid_price: Optional[float],
        price_history: List[float],
        best_bid: Optional[float],
        best_ask: Optional[float],
    ) -> List[Order]:
        ...

    def record_fill(self, trade_price: float, trade_qty: float, side: Side) -> None:
        if side == Side.BID:
            self.cash -= trade_price * trade_qty
            self.inventory += trade_qty
        else:
            self.cash += trade_price * trade_qty
            self.inventory -= trade_qty
        self.trade_count += 1

    def mark_to_market(self, mid_price: float) -> float:
        return self.cash + self.inventory * mid_price

    def open_order_count(self) -> int:
        return len(self.open_order_ids)

    def _make_order(
        self,
        tick: int,
        side: Side,
        order_type: OrderType,
        quantity: float,
        price: Optional[float] = None,
    ) -> Order:
        order_id = str(uuid.uuid4())
        if order_type == OrderType.LIMIT:
            self.open_order_ids.append(order_id)
        return Order(
            order_id=order_id,
            agent_id=self.agent_id,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            timestamp=tick,
        )

    def _make_cancel(self, order_id: str, tick: int) -> Order:
        if order_id in self.open_order_ids:
            self.open_order_ids.remove(order_id)
        return Order(
            order_id=order_id,
            agent_id=self.agent_id,
            side=Side.BID,  # side is irrelevant for cancel
            order_type=OrderType.CANCEL,
            quantity=0,
            price=None,
            timestamp=tick,
        )
