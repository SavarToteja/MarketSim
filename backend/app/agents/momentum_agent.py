from typing import List, Optional

import numpy as np

from ..lob.order import Order, OrderType, Side
from .base_agent import BaseAgent


class MomentumAgent(BaseAgent):
    def __init__(
        self,
        agent_id: str,
        initial_cash: float,
        initial_inventory: float,
        rng: np.random.Generator,
        window: int = 10,
        order_size: float = 1.0,
        threshold: float = 0.001,
    ):
        super().__init__(agent_id, "momentum", initial_cash, initial_inventory, rng)
        self.window = window
        self.order_size = order_size
        self.threshold = threshold

    def act(
        self,
        tick: int,
        mid_price: Optional[float],
        price_history: List[float],
        best_bid: Optional[float],
        best_ask: Optional[float],
    ) -> List[Order]:
        if mid_price is None or len(price_history) < self.window + 1:
            return []

        past_price = price_history[-(self.window + 1)]
        if past_price <= 0:
            return []
        ret = (price_history[-1] - past_price) / past_price

        if ret > self.threshold and best_ask is not None:
            return [self._make_order(tick, Side.BID, OrderType.LIMIT, self.order_size, best_ask)]
        elif ret < -self.threshold and best_bid is not None:
            return [self._make_order(tick, Side.ASK, OrderType.LIMIT, self.order_size, best_bid)]
        return []
