from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class Side(str, Enum):
    BID = "bid"
    ASK = "ask"


class OrderType(str, Enum):
    LIMIT = "limit"
    MARKET = "market"
    CANCEL = "cancel"


class OrderStatus(str, Enum):
    OPEN = "open"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"


@dataclass
class Order:
    order_id: str
    agent_id: str
    side: Side
    order_type: OrderType
    quantity: float
    price: Optional[float]
    timestamp: int  # simulation tick for time-priority
    status: OrderStatus = field(default=OrderStatus.OPEN)
    filled_quantity: float = field(default=0.0)
    avg_fill_price: float = field(default=0.0)

    @property
    def remaining(self) -> float:
        return self.quantity - self.filled_quantity

    @property
    def is_active(self) -> bool:
        return self.status in (OrderStatus.OPEN, OrderStatus.PARTIALLY_FILLED)


@dataclass
class Trade:
    trade_id: str
    aggressive_order_id: str
    passive_order_id: str
    price: float
    quantity: float
    timestamp: int
    aggressor_side: Side
    aggressive_agent_id: str
    passive_agent_id: str
