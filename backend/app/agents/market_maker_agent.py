from typing import List, Optional

import numpy as np

from ..lob.order import Order, OrderType, Side
from .base_agent import BaseAgent


class MarketMakerAgent(BaseAgent):
    def __init__(
        self,
        agent_id: str,
        initial_cash: float,
        initial_inventory: float,
        rng: np.random.Generator,
        base_spread: float = 0.5,
        vol_window: int = 20,
        vol_multiplier: float = 2.0,
        order_size: float = 5.0,
        max_inventory: float = 50.0,
        skew_factor: float = 0.1,
    ):
        super().__init__(agent_id, "market_maker", initial_cash, initial_inventory, rng)
        self.base_spread = base_spread
        self.vol_window = vol_window
        self.vol_multiplier = vol_multiplier
        self.order_size = order_size
        self.max_inventory = max_inventory
        self.skew_factor = skew_factor
        self._bid_order_id: Optional[str] = None
        self._ask_order_id: Optional[str] = None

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

        orders: List[Order] = []

        # Cancel existing quotes first
        if self._bid_order_id is not None:
            orders.append(self._make_cancel(self._bid_order_id, tick))
            self._bid_order_id = None
        if self._ask_order_id is not None:
            orders.append(self._make_cancel(self._ask_order_id, tick))
            self._ask_order_id = None

        realized_vol = self._compute_realized_vol(price_history)
        half_spread = self.base_spread + self.vol_multiplier * realized_vol

        # Inventory skew: if long, lower both quotes to offload
        inv_skew = self.skew_factor * (self.inventory / max(self.max_inventory, 1.0))
        inv_skew = max(-0.5, min(0.5, inv_skew))

        bid_price = max(0.01, mid_price - half_spread - inv_skew * half_spread)
        ask_price = mid_price + half_spread - inv_skew * half_spread

        bid = self._make_order(tick, Side.BID, OrderType.LIMIT, self.order_size, bid_price)
        ask = self._make_order(tick, Side.ASK, OrderType.LIMIT, self.order_size, ask_price)
        self._bid_order_id = bid.order_id
        self._ask_order_id = ask.order_id

        orders.extend([bid, ask])
        return orders

    def _compute_realized_vol(self, price_history: List[float]) -> float:
        if len(price_history) < 2:
            return 0.0
        window = price_history[-self.vol_window:] if len(price_history) >= self.vol_window else price_history
        arr = np.array(window, dtype=float)
        log_returns = np.diff(np.log(arr))
        if len(log_returns) == 0:
            return 0.0
        return float(np.std(log_returns))
