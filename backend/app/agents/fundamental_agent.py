from typing import List, Optional

import numpy as np

from ..lob.order import Order, OrderType, Side
from .base_agent import BaseAgent


class FundamentalAgent(BaseAgent):
    def __init__(
        self,
        agent_id: str,
        initial_cash: float,
        initial_inventory: float,
        rng: np.random.Generator,
        fundamental_value: float = 100.0,
        noise_std: float = 2.0,
        margin: float = 0.5,
        order_size: float = 1.0,
    ):
        super().__init__(agent_id, "fundamental", initial_cash, initial_inventory, rng)
        self.fundamental_value = fundamental_value
        self.noise_std = noise_std
        self.margin = margin
        self.order_size = order_size

    def act(
        self,
        tick: int,
        mid_price: Optional[float],
        price_history: List[float],
        best_bid: Optional[float],
        best_ask: Optional[float],
    ) -> List[Order]:
        if mid_price is None:
            return []

        perceived_value = self.fundamental_value + float(self.rng.normal(0, self.noise_std))
        perceived_value = max(0.01, perceived_value)

        if mid_price < perceived_value - self.margin:
            # Underpriced → buy at perceived value (willing to pay up to fair value)
            return [self._make_order(tick, Side.BID, OrderType.LIMIT, self.order_size, perceived_value)]
        elif mid_price > perceived_value + self.margin:
            # Overpriced → sell at perceived value
            return [self._make_order(tick, Side.ASK, OrderType.LIMIT, self.order_size, perceived_value)]
        return []
