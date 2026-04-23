import uuid
import pytest
from app.lob.order import Order, OrderType, Side, OrderStatus
from app.lob.order_book import LimitOrderBook


def make_order(side, price, qty, tick=0, agent="agent1"):
    return Order(
        order_id=str(uuid.uuid4()),
        agent_id=agent,
        side=side,
        order_type=OrderType.LIMIT,
        quantity=qty,
        price=price,
        timestamp=tick,
    )


def test_best_bid_ask_empty():
    lob = LimitOrderBook()
    assert lob.best_bid() is None
    assert lob.best_ask() is None
    assert lob.mid_price() is None
    assert lob.spread() is None


def test_add_bids_sorted():
    lob = LimitOrderBook()
    lob.add_limit_order(make_order(Side.BID, 99.0, 5))
    lob.add_limit_order(make_order(Side.BID, 100.0, 5))
    lob.add_limit_order(make_order(Side.BID, 98.0, 5))
    assert lob.best_bid() == 100.0


def test_add_asks_sorted():
    lob = LimitOrderBook()
    lob.add_limit_order(make_order(Side.ASK, 101.0, 5))
    lob.add_limit_order(make_order(Side.ASK, 100.5, 5))
    lob.add_limit_order(make_order(Side.ASK, 102.0, 5))
    assert lob.best_ask() == 100.5


def test_mid_price_and_spread():
    lob = LimitOrderBook()
    lob.add_limit_order(make_order(Side.BID, 99.0, 5))
    lob.add_limit_order(make_order(Side.ASK, 101.0, 5))
    assert lob.mid_price() == pytest.approx(100.0)
    assert lob.spread() == pytest.approx(2.0)


def test_cancel_order():
    lob = LimitOrderBook()
    order = make_order(Side.BID, 99.0, 5)
    lob.add_limit_order(order)
    assert lob.best_bid() == 99.0
    cancelled = lob.cancel_order(order.order_id)
    assert cancelled is not None
    assert cancelled.status == OrderStatus.CANCELLED
    assert lob.best_bid() is None


def test_cancel_nonexistent():
    lob = LimitOrderBook()
    result = lob.cancel_order("nonexistent-id")
    assert result is None


def test_fifo_within_price_level():
    lob = LimitOrderBook()
    o1 = make_order(Side.BID, 100.0, 5, tick=0)
    o2 = make_order(Side.BID, 100.0, 3, tick=1)
    lob.add_limit_order(o1)
    lob.add_limit_order(o2)
    level = lob.get_best_bid_level()
    assert level is not None
    assert level.peek().order_id == o1.order_id


def test_snapshot_depth():
    lob = LimitOrderBook()
    for i in range(15):
        lob.add_limit_order(make_order(Side.BID, 100.0 - i * 0.1, 1))
        lob.add_limit_order(make_order(Side.ASK, 101.0 + i * 0.1, 1))
    bids = lob.get_bids_snapshot(10)
    asks = lob.get_asks_snapshot(10)
    assert len(bids) == 10
    assert len(asks) == 10
    # Bids should be descending
    prices = [p for p, _ in bids]
    assert prices == sorted(prices, reverse=True)
    # Asks should be ascending
    ask_prices = [p for p, _ in asks]
    assert ask_prices == sorted(ask_prices)
