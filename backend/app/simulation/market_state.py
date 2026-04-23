from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

import numpy as np

from ..lob.order import Trade


@dataclass
class TickSnapshot:
    tick: int
    mid_price: float
    best_bid: Optional[float]
    best_ask: Optional[float]
    spread: Optional[float]
    last_trade_price: Optional[float]
    last_trade_qty: Optional[float]
    volume_this_tick: float
    trade_count_this_tick: int
    bid_depth: List[Tuple[float, float]]  # [(price, qty), ...]
    ask_depth: List[Tuple[float, float]]


@dataclass
class AgentSnapshot:
    agent_id: str
    agent_type: str
    cash: float
    inventory: float
    portfolio_value: float
    open_orders: int
    trade_count: int


class MarketState:
    def __init__(self):
        self.tick_history: List[TickSnapshot] = []
        self.agent_snapshots: Dict[str, List[AgentSnapshot]] = {}
        self.all_trades: List[Trade] = []

    def record_tick(self, snapshot: TickSnapshot) -> None:
        self.tick_history.append(snapshot)

    def record_agent_snapshot(self, snapshot: AgentSnapshot) -> None:
        if snapshot.agent_id not in self.agent_snapshots:
            self.agent_snapshots[snapshot.agent_id] = []
        self.agent_snapshots[snapshot.agent_id].append(snapshot)

    def record_trades(self, trades: List[Trade]) -> None:
        self.all_trades.extend(trades)

    def get_price_series(self) -> List[float]:
        return [s.mid_price for s in self.tick_history]

    def get_return_series(self) -> List[float]:
        prices = self.get_price_series()
        if len(prices) < 2:
            return []
        arr = np.array(prices, dtype=float)
        return list(np.diff(np.log(arr)))

    def get_volume_series(self) -> List[float]:
        return [s.volume_this_tick for s in self.tick_history]

    def get_agent_final_snapshots(self) -> List[AgentSnapshot]:
        result = []
        for snapshots in self.agent_snapshots.values():
            if snapshots:
                result.append(snapshots[-1])
        return result
