from typing import List, Optional

import numpy as np

from ..lob.order import Order, OrderType, Side
from .base_agent import BaseAgent


class MeanReversionAgent(BaseAgent):
    def __init__(
        self,
        agent_id: str,
        initial_cash: float,
        initial_inventory: float,
        rng: np.random.Generator,
        window: int = 20,
        band_width: float = 1.5,
        order_size: float = 1.0,
    ):
        super().__init__(agent_id, "mean_reversion", initial_cash, initial_inventory, rng)
        self.window = window
        self.band_width = band_width
        self.order_size = order_size

    def act(
        self,
        tick: int,
        mid_price: Optional[float],
        price_history: List[float],
        best_bid: Optional[float],
        best_ask: Optional[float],
    ) -> List[Order]:
        if mid_price is None or len(price_history) < self.window:
            return []

        arr = np.array(price_history[-self.window:], dtype=float)
        mean = float(arr.mean())
        std = float(arr.std())

        if std < 1e-8:
            return []

        z = (mid_price - mean) / std

        if z > self.band_width and best_bid is not None:
            # Price too high → sell expecting reversion
            return [self._make_order(tick, Side.ASK, OrderType.LIMIT, self.order_size, best_bid)]
        elif z < -self.band_width and best_ask is not None:
            # Price too low → buy expecting reversion
            return [self._make_order(tick, Side.BID, OrderType.LIMIT, self.order_size, best_ask)]
        return []
