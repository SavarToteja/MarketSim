import uuid
import pytest
from app.lob.order import Order, OrderType, Side
from app.lob.order_book import LimitOrderBook
from app.lob.matching_engine import ContinuousDoubleAuction


def make_limit(side, price, qty, tick=0, agent="a"):
    return Order(
        order_id=str(uuid.uuid4()),
        agent_id=agent,
        side=side,
        order_type=OrderType.LIMIT,
        quantity=qty,
        price=price,
        timestamp=tick,
    )


def make_market(side, qty, tick=0, agent="a"):
    return Order(
        order_id=str(uuid.uuid4()),
        agent_id=agent,
        side=side,
        order_type=OrderType.MARKET,
        quantity=qty,
        price=None,
        timestamp=tick,
    )


def test_no_trade_when_spread_positive():
    lob = LimitOrderBook()
    engine = ContinuousDoubleAuction(lob)
    lob.add_limit_order(make_limit(Side.BID, 99.0, 5, tick=0))
    lob.add_limit_order(make_limit(Side.ASK, 101.0, 5, tick=1))
    # No crossing
    assert lob.best_bid() < lob.best_ask()


def test_crossing_limit_orders_produce_trade():
    lob = LimitOrderBook()
    engine = ContinuousDoubleAuction(lob)

    # Resting ask at 100
    ask = make_limit(Side.ASK, 100.0, 5, tick=0, agent="seller")
    lob.add_limit_order(ask)

    # Aggressive bid above ask
    bid = make_limit(Side.BID, 101.0, 5, tick=1, agent="buyer")
    trades = engine.process_order(bid, tick=1)

    assert len(trades) == 1
    trade = trades[0]
    assert trade.price == pytest.approx(100.0)  # passive order price
    assert trade.quantity == pytest.approx(5.0)
    assert trade.aggressor_side == Side.BID


def test_trade_at_passive_price():
    lob = LimitOrderBook()
    engine = ContinuousDoubleAuction(lob)

    # Passive bid placed earlier
    bid = make_limit(Side.BID, 100.0, 10, tick=0, agent="buyer")
    lob.add_limit_order(bid)

    # Aggressive ask crosses
    ask = make_limit(Side.ASK, 99.0, 10, tick=1, agent="seller")
    trades = engine.process_order(ask, tick=1)

    assert len(trades) == 1
    assert trades[0].price == pytest.approx(100.0)  # passive bid price
    assert trades[0].aggressor_side == Side.ASK


def test_partial_fill():
    lob = LimitOrderBook()
    engine = ContinuousDoubleAuction(lob)

    ask = make_limit(Side.ASK, 100.0, 3, tick=0, agent="seller")
    lob.add_limit_order(ask)

    bid = make_limit(Side.BID, 101.0, 10, tick=1, agent="buyer")
    trades = engine.process_order(bid, tick=1)

    assert len(trades) == 1
    assert trades[0].quantity == pytest.approx(3.0)
    # Remaining 7 units of bid should still be in book
    assert lob.best_bid() == pytest.approx(101.0)


def test_market_order_fills_against_book():
    lob = LimitOrderBook()
    engine = ContinuousDoubleAuction(lob)

    lob.add_limit_order(make_limit(Side.ASK, 100.0, 5, tick=0, agent="seller1"))
    lob.add_limit_order(make_limit(Side.ASK, 100.5, 5, tick=0, agent="seller2"))

    buy_mkt = make_market(Side.BID, 7, tick=1, agent="buyer")
    trades = engine.process_order(buy_mkt, tick=1)

    total_filled = sum(t.quantity for t in trades)
    assert total_filled == pytest.approx(7.0)
    assert len(trades) == 2  # filled across 2 levels


def test_cancel_via_engine():
    lob = LimitOrderBook()
    engine = ContinuousDoubleAuction(lob)

    order = make_limit(Side.BID, 99.0, 5, tick=0, agent="buyer")
    lob.add_limit_order(order)
    assert lob.best_bid() == 99.0

    cancel = Order(
        order_id=order.order_id,
        agent_id="buyer",
        side=Side.BID,
        order_type=OrderType.CANCEL,
        quantity=0,
        price=None,
        timestamp=1,
    )
    trades = engine.process_order(cancel, tick=1)
    assert trades == []
    assert lob.best_bid() is None


def test_multiple_trades_fifo():
    lob = LimitOrderBook()
    engine = ContinuousDoubleAuction(lob)

    # Two asks at same price, FIFO order
    ask1 = make_limit(Side.ASK, 100.0, 3, tick=0, agent="seller1")
    ask2 = make_limit(Side.ASK, 100.0, 3, tick=1, agent="seller2")
    lob.add_limit_order(ask1)
    lob.add_limit_order(ask2)

    bid = make_limit(Side.BID, 101.0, 6, tick=2, agent="buyer")
    trades = engine.process_order(bid, tick=2)

    assert len(trades) == 2
    assert trades[0].passive_order_id == ask1.order_id  # ask1 filled first (earlier timestamp)
    assert trades[1].passive_order_id == ask2.order_id
