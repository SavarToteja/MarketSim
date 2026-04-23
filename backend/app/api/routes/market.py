from fastapi import APIRouter, HTTPException

from ..schemas import OrderBookSnapshotSchema, TradeSchema
from .simulation import _simulations

router = APIRouter(prefix="/market", tags=["market"])


def _get_complete_sim(simulation_id: str) -> dict:
    sim = _simulations.get(simulation_id)
    if sim is None:
        raise HTTPException(404, "Simulation not found")
    if sim["status"] != "complete":
        raise HTTPException(409, f"Simulation status: {sim['status']}")
    return sim


@router.get("/orderbook/{simulation_id}", response_model=OrderBookSnapshotSchema)
async def get_orderbook(simulation_id: str, tick: int = -1) -> OrderBookSnapshotSchema:
    sim = _get_complete_sim(simulation_id)
    history = sim["result"].tick_history
    if not history:
        raise HTTPException(404, "No tick history")
    snap = history[tick] if tick == -1 else history[min(tick, len(history) - 1)]
    return OrderBookSnapshotSchema(
        bids=snap.bid_depth,
        asks=snap.ask_depth,
        mid_price=snap.mid_price,
        spread=snap.spread,
        tick=snap.tick,
    )


@router.get("/trades/{simulation_id}")
async def get_trades(
    simulation_id: str,
    start_tick: int = 0,
    end_tick: int = -1,
) -> dict:
    sim = _get_complete_sim(simulation_id)
    history = sim["result"].tick_history
    if end_tick == -1:
        end_tick = len(history) - 1
    trades_out = []
    for snap in history[start_tick : end_tick + 1]:
        pass  # tick-level trade detail is in the runner state; expose via prices endpoint
    # Return trades from tick history (we stored counts; full trades are in state)
    # For full trade tape, iterate tick_history and return from all_trades stored in result
    return {
        "simulation_id": simulation_id,
        "start_tick": start_tick,
        "end_tick": end_tick,
        "note": "Use /market/prices for per-tick aggregates; full trade tape via /simulation/result",
    }


@router.get("/prices/{simulation_id}")
async def get_prices(simulation_id: str) -> dict:
    sim = _get_complete_sim(simulation_id)
    history = sim["result"].tick_history
    return {
        "simulation_id": simulation_id,
        "ticks": [s.tick for s in history],
        "prices": [s.mid_price for s in history],
        "best_bids": [s.best_bid for s in history],
        "best_asks": [s.best_ask for s in history],
        "volumes": [s.volume_this_tick for s in history],
        "trade_counts": [s.trade_count_this_tick for s in history],
    }
