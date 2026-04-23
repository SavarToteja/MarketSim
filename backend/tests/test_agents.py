import numpy as np
import pytest

from app.agents.fundamental_agent import FundamentalAgent
from app.agents.market_maker_agent import MarketMakerAgent
from app.agents.mean_reversion_agent import MeanReversionAgent
from app.agents.momentum_agent import MomentumAgent
from app.agents.noise_agent import NoiseAgent
from app.lob.order import OrderType, Side


def rng(seed=42):
    return np.random.default_rng(seed)


PRICE_HISTORY = [100.0 + i * 0.1 for i in range(30)]


def test_noise_agent_no_action_empty_book():
    agent = NoiseAgent("n1", 100_000, 100, rng(), act_prob=1.0)
    orders = agent.act(0, None, [], None, None)
    assert orders == []


def test_noise_agent_produces_orders():
    agent = NoiseAgent("n1", 100_000, 100, rng(1), act_prob=1.0)
    orders = agent.act(0, 100.0, PRICE_HISTORY, 99.5, 100.5)
    assert len(orders) >= 1
    for o in orders:
        assert o.order_type in (OrderType.LIMIT, OrderType.MARKET)
        assert o.quantity > 0


def test_momentum_no_history():
    agent = MomentumAgent("m1", 100_000, 100, rng())
    orders = agent.act(0, 100.0, [], 99.5, 100.5)
    assert orders == []


def test_momentum_uptrend_buys():
    agent = MomentumAgent("m1", 100_000, 100, rng(), window=5, threshold=0.0)
    # Strongly upward price history
    history = [90.0 + i for i in range(20)]
    orders = agent.act(20, history[-1], history, 99.5, 100.5)
    assert len(orders) == 1
    assert orders[0].side == Side.BID


def test_momentum_downtrend_sells():
    agent = MomentumAgent("m1", 100_000, 100, rng(), window=5, threshold=0.0)
    history = [110.0 - i for i in range(20)]
    orders = agent.act(20, history[-1], history, 99.5, 100.5)
    assert len(orders) == 1
    assert orders[0].side == Side.ASK


def test_mean_reversion_no_action_in_band():
    agent = MeanReversionAgent("mr1", 100_000, 100, rng(), window=20, band_width=5.0)
    orders = agent.act(20, 100.0, PRICE_HISTORY, 99.5, 100.5)
    assert orders == []


def test_mean_reversion_high_price_sells():
    agent = MeanReversionAgent("mr1", 100_000, 100, rng(), window=10, band_width=1.0)
    history = [100.0] * 10 + [110.0]
    orders = agent.act(10, 110.0, history, 109.5, 110.5)
    # Price far above mean → sell
    assert len(orders) == 1
    assert orders[0].side == Side.ASK


def test_fundamental_buys_underpriced():
    agent = FundamentalAgent("f1", 100_000, 100, rng(0), fundamental_value=100.0, noise_std=0.0, margin=0.1)
    orders = agent.act(0, 99.0, PRICE_HISTORY, 98.5, 99.5)
    assert len(orders) == 1
    assert orders[0].side == Side.BID


def test_fundamental_sells_overpriced():
    agent = FundamentalAgent("f1", 100_000, 100, rng(0), fundamental_value=100.0, noise_std=0.0, margin=0.1)
    orders = agent.act(0, 101.5, PRICE_HISTORY, 101.0, 102.0)
    assert len(orders) == 1
    assert orders[0].side == Side.ASK


def test_market_maker_posts_both_sides():
    agent = MarketMakerAgent("mm1", 100_000, 100, rng())
    orders = agent.act(0, 100.0, PRICE_HISTORY, 99.5, 100.5)
    # Should have bid and ask (no cancels on first tick)
    sides = {o.side for o in orders if o.order_type == OrderType.LIMIT}
    assert Side.BID in sides
    assert Side.ASK in sides


def test_market_maker_cancels_then_reposts():
    agent = MarketMakerAgent("mm1", 100_000, 100, rng())
    # First tick: post bid + ask
    orders1 = agent.act(0, 100.0, PRICE_HISTORY, 99.5, 100.5)
    limit_count_1 = sum(1 for o in orders1 if o.order_type == OrderType.LIMIT)
    assert limit_count_1 == 2

    # Second tick: should have 2 cancels + 2 new limits
    orders2 = agent.act(1, 100.0, PRICE_HISTORY, 99.5, 100.5)
    cancel_count = sum(1 for o in orders2 if o.order_type == OrderType.CANCEL)
    limit_count_2 = sum(1 for o in orders2 if o.order_type == OrderType.LIMIT)
    assert cancel_count == 2
    assert limit_count_2 == 2


def test_record_fill_updates_cash_inventory():
    agent = NoiseAgent("n1", 100_000, 100, rng())
    agent.record_fill(trade_price=50.0, trade_qty=10.0, side=Side.BID)
    assert agent.cash == pytest.approx(99_500.0)
    assert agent.inventory == pytest.approx(110.0)

    agent.record_fill(trade_price=50.0, trade_qty=5.0, side=Side.ASK)
    assert agent.cash == pytest.approx(99_750.0)
    assert agent.inventory == pytest.approx(105.0)
