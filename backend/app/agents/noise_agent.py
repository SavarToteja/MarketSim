from typing import List, Optional

import numpy as np

from ..lob.order import Order, OrderType, Side
from .base_agent import BaseAgent


class NoiseAgent(BaseAgent):
    def __init__(
        self,
        agent_id: str,
        initial_cash: float,
        initial_inventory: float,
        rng: np.random.Generator,
        act_prob: float = 0.3,
        min_qty: float = 1.0,
        max_qty: float = 5.0,
        spread: float = 0.02,
        market_order_prob: float = 0.1,
    ):
        super().__init__(agent_id, "noise", initial_cash, initial_inventory, rng)
        self.act_prob = act_prob
        self.min_qty = min_qty
        self.max_qty = max_qty
        self.spread = spread
        self.market_order_prob = market_order_prob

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
        if self.rng.random() > self.act_prob:
            return []

        side = Side.BID if self.rng.random() < 0.5 else Side.ASK
        qty = float(self.rng.uniform(self.min_qty, self.max_qty))

        if self.rng.random() < self.market_order_prob:
            return [self._make_order(tick, side, OrderType.MARKET, qty)]

        offset = self.rng.uniform(-self.spread, self.spread)
        price = max(0.01, mid_price * (1.0 + offset))
        return [self._make_order(tick, side, OrderType.LIMIT, qty, price)]
