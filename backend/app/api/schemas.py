from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class AgentCountsSchema(BaseModel):
    momentum: int = Field(5, ge=0, le=50)
    mean_reversion: int = Field(5, ge=0, le=50)
    fundamental: int = Field(5, ge=0, le=50)
    noise: int = Field(10, ge=0, le=100)
    market_maker: int = Field(2, ge=0, le=20)


class SimulationConfigRequest(BaseModel):
    n_ticks: int = Field(1000, ge=10, le=50000)
    initial_price: float = Field(100.0, gt=0)
    fundamental_value: float = Field(100.0, gt=0)
    agent_counts: AgentCountsSchema = Field(default_factory=AgentCountsSchema)
    initial_cash: float = Field(100_000.0, gt=0)
    initial_inventory: float = Field(100.0, ge=0)
    seed: Optional[int] = None
    momentum_params: Dict[str, Any] = Field(default_factory=dict)
    mean_reversion_params: Dict[str, Any] = Field(default_factory=dict)
    fundamental_params: Dict[str, Any] = Field(default_factory=dict)
    noise_params: Dict[str, Any] = Field(default_factory=dict)
    market_maker_params: Dict[str, Any] = Field(default_factory=dict)


class TradeSchema(BaseModel):
    trade_id: str
    price: float
    quantity: float
    timestamp: int
    aggressor_side: str
    aggressive_agent_id: str
    passive_agent_id: str


class TickSnapshotSchema(BaseModel):
    tick: int
    mid_price: float
    best_bid: Optional[float]
    best_ask: Optional[float]
    spread: Optional[float]
    last_trade_price: Optional[float]
    last_trade_qty: Optional[float]
    volume_this_tick: float
    trade_count_this_tick: int
    bid_depth: List[List[float]]
    ask_depth: List[List[float]]


class AgentSnapshotSchema(BaseModel):
    agent_id: str
    agent_type: str
    cash: float
    inventory: float
    portfolio_value: float
    open_orders: int
    trade_count: int


class SimulationResultSchema(BaseModel):
    simulation_id: str
    n_ticks: int
    config: SimulationConfigRequest
    tick_history: List[TickSnapshotSchema]
    agent_final_state: List[AgentSnapshotSchema]
    analytics: Optional[Dict[str, Any]] = None


class SimulationStartResponse(BaseModel):
    simulation_id: str
    status: str
    message: str


class OrderBookSnapshotSchema(BaseModel):
    bids: List[List[float]]
    asks: List[List[float]]
    mid_price: Optional[float]
    spread: Optional[float]
    tick: int
