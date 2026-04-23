import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional

import numpy as np

from ..agents.base_agent import BaseAgent
from ..agents.fundamental_agent import FundamentalAgent
from ..agents.market_maker_agent import MarketMakerAgent
from ..agents.mean_reversion_agent import MeanReversionAgent
from ..agents.momentum_agent import MomentumAgent
from ..agents.noise_agent import NoiseAgent
from ..lob.matching_engine import ContinuousDoubleAuction
from ..lob.order import OrderType, Side, Trade
from ..lob.order_book import LimitOrderBook
from .market_state import AgentSnapshot, MarketState, TickSnapshot


@dataclass
class SimulationConfig:
    n_ticks: int = 1000
    initial_price: float = 100.0
    fundamental_value: float = 100.0
    agent_counts: Dict[str, int] = field(default_factory=lambda: {
        "momentum": 5,
        "mean_reversion": 5,
        "fundamental": 5,
        "noise": 10,
        "market_maker": 2,
    })
    initial_cash: float = 100_000.0
    initial_inventory: float = 100.0
    seed: Optional[int] = None
    momentum_params: dict = field(default_factory=dict)
    mean_reversion_params: dict = field(default_factory=dict)
    fundamental_params: dict = field(default_factory=dict)
    noise_params: dict = field(default_factory=dict)
    market_maker_params: dict = field(default_factory=dict)


class SimulationRunner:
    def __init__(self, config: SimulationConfig):
        self.config = config
        self.rng = np.random.default_rng(config.seed)
        self.lob = LimitOrderBook()
        self.engine = ContinuousDoubleAuction(self.lob)
        self.agents: List[BaseAgent] = []
        self.state = MarketState()
        self._price_history: List[float] = []
        self._agent_map: Dict[str, BaseAgent] = {}

    def run(self) -> MarketState:
        self._create_agents()
        self._seed_initial_book()
        for tick in range(self.config.n_ticks):
            self._step(tick)
        return self.state

    # ------------------------------------------------------------------

    def _step(self, tick: int) -> None:
        agent_order = list(range(len(self.agents)))
        self.rng.shuffle(agent_order)

        tick_trades: List[Trade] = []
        mid = self.lob.mid_price() or self.config.initial_price

        for idx in agent_order:
            agent = self.agents[idx]
            orders = agent.act(
                tick=tick,
                mid_price=mid,
                price_history=list(self._price_history),
                best_bid=self.lob.best_bid(),
                best_ask=self.lob.best_ask(),
            )
            for order in orders:
                if order.order_type == OrderType.CANCEL:
                    self.lob.cancel_order(order.order_id)
                else:
                    trades = self.engine.process_order(order, tick)
                    tick_trades.extend(trades)
                    self._notify_fills(trades)

        current_mid = self.lob.mid_price() or mid
        self._price_history.append(current_mid)
        self.state.record_trades(tick_trades)
        self._record_state(tick, current_mid, tick_trades)

    def _notify_fills(self, trades: List[Trade]) -> None:
        for trade in trades:
            agg_agent = self._agent_map.get(trade.aggressive_agent_id)
            pas_agent = self._agent_map.get(trade.passive_agent_id)
            if agg_agent:
                agg_agent.record_fill(trade.price, trade.quantity, trade.aggressor_side)
                # Remove filled order from open_order_ids if limit order
                agg_agent.open_order_ids = [
                    oid for oid in agg_agent.open_order_ids if oid != trade.aggressive_order_id
                ]
            if pas_agent:
                passive_side = Side.ASK if trade.aggressor_side == Side.BID else Side.BID
                pas_agent.record_fill(trade.price, trade.quantity, passive_side)
                pas_agent.open_order_ids = [
                    oid for oid in pas_agent.open_order_ids if oid != trade.passive_order_id
                ]

    def _record_state(self, tick: int, mid: float, tick_trades: List[Trade]) -> None:
        last_trade_price = tick_trades[-1].price if tick_trades else None
        last_trade_qty = tick_trades[-1].quantity if tick_trades else None
        volume = sum(t.quantity for t in tick_trades)

        snapshot = TickSnapshot(
            tick=tick,
            mid_price=mid,
            best_bid=self.lob.best_bid(),
            best_ask=self.lob.best_ask(),
            spread=self.lob.spread(),
            last_trade_price=last_trade_price,
            last_trade_qty=last_trade_qty,
            volume_this_tick=volume,
            trade_count_this_tick=len(tick_trades),
            bid_depth=self.lob.get_bids_snapshot(10),
            ask_depth=self.lob.get_asks_snapshot(10),
        )
        self.state.record_tick(snapshot)

        for agent in self.agents:
            agent_snap = AgentSnapshot(
                agent_id=agent.agent_id,
                agent_type=agent.agent_type,
                cash=agent.cash,
                inventory=agent.inventory,
                portfolio_value=agent.mark_to_market(mid),
                open_orders=agent.open_order_count(),
                trade_count=agent.trade_count,
            )
            self.state.record_agent_snapshot(agent_snap)

    def _create_agents(self) -> None:
        counts = self.config.agent_counts
        factories = {
            "momentum": (MomentumAgent, self.config.momentum_params),
            "mean_reversion": (MeanReversionAgent, self.config.mean_reversion_params),
            "fundamental": (FundamentalAgent, {
                "fundamental_value": self.config.fundamental_value,
                **self.config.fundamental_params,
            }),
            "noise": (NoiseAgent, self.config.noise_params),
            "market_maker": (MarketMakerAgent, self.config.market_maker_params),
        }
        for agent_type, count in counts.items():
            cls, params = factories[agent_type]
            for i in range(count):
                agent_id = f"{agent_type}_{i}"
                agent = cls(
                    agent_id=agent_id,
                    initial_cash=self.config.initial_cash,
                    initial_inventory=self.config.initial_inventory,
                    rng=np.random.default_rng(self.rng.integers(0, 2**32)),
                    **params,
                )
                self.agents.append(agent)
                self._agent_map[agent_id] = agent

    def _seed_initial_book(self) -> None:
        p = self.config.initial_price
        import uuid as _uuid
        from ..lob.order import Order, OrderType as OT, Side as S, OrderStatus

        # Place synthetic quotes at 10 levels each side
        for i in range(1, 11):
            bid_price = round(p - i * 0.1, 4)
            ask_price = round(p + i * 0.1, 4)

            bid = Order(
                order_id=str(_uuid.uuid4()),
                agent_id="__seed__",
                side=S.BID,
                order_type=OT.LIMIT,
                quantity=10.0,
                price=bid_price,
                timestamp=-1,
            )
            ask = Order(
                order_id=str(_uuid.uuid4()),
                agent_id="__seed__",
                side=S.ASK,
                order_type=OT.LIMIT,
                quantity=10.0,
                price=ask_price,
                timestamp=-1,
            )
            self.lob.add_limit_order(bid)
            self.lob.add_limit_order(ask)
