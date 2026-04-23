import uuid
from typing import Dict

from fastapi import APIRouter, BackgroundTasks, HTTPException

from ...analytics.stylized_facts import StylizedFactsAnalyzer
from ...simulation.runner import SimulationConfig, SimulationRunner
from ..schemas import (
    AgentSnapshotSchema,
    SimulationConfigRequest,
    SimulationResultSchema,
    SimulationStartResponse,
    TickSnapshotSchema,
    TradeSchema,
)

router = APIRouter(prefix="/simulation", tags=["simulation"])

_simulations: Dict[str, dict] = {}


@router.post("/start", response_model=SimulationStartResponse)
async def start_simulation(
    config: SimulationConfigRequest,
    background_tasks: BackgroundTasks,
) -> SimulationStartResponse:
    sim_id = str(uuid.uuid4())
    _simulations[sim_id] = {"status": "running", "result": None, "error": None}
    background_tasks.add_task(_run_simulation, sim_id, config)
    return SimulationStartResponse(
        simulation_id=sim_id,
        status="running",
        message="Simulation started",
    )


@router.get("/status/{simulation_id}")
async def get_status(simulation_id: str) -> dict:
    sim = _simulations.get(simulation_id)
    if sim is None:
        raise HTTPException(404, "Simulation not found")
    return {"simulation_id": simulation_id, "status": sim["status"], "error": sim.get("error")}


@router.get("/result/{simulation_id}", response_model=SimulationResultSchema)
async def get_result(simulation_id: str) -> SimulationResultSchema:
    sim = _simulations.get(simulation_id)
    if sim is None:
        raise HTTPException(404, "Simulation not found")
    if sim["status"] == "running":
        raise HTTPException(409, "Simulation is still running")
    if sim["status"] == "error":
        raise HTTPException(500, f"Simulation failed: {sim['error']}")
    return sim["result"]


@router.delete("/{simulation_id}")
async def delete_simulation(simulation_id: str) -> dict:
    if simulation_id not in _simulations:
        raise HTTPException(404, "Simulation not found")
    del _simulations[simulation_id]
    return {"deleted": simulation_id}


@router.get("/list")
async def list_simulations() -> dict:
    return {
        "simulations": [
            {"simulation_id": sid, "status": s["status"]}
            for sid, s in _simulations.items()
        ]
    }


async def _run_simulation(sim_id: str, config: SimulationConfigRequest) -> None:
    try:
        runner_config = SimulationConfig(
            n_ticks=config.n_ticks,
            initial_price=config.initial_price,
            fundamental_value=config.fundamental_value,
            agent_counts={
                "momentum": config.agent_counts.momentum,
                "mean_reversion": config.agent_counts.mean_reversion,
                "fundamental": config.agent_counts.fundamental,
                "noise": config.agent_counts.noise,
                "market_maker": config.agent_counts.market_maker,
            },
            initial_cash=config.initial_cash,
            initial_inventory=config.initial_inventory,
            seed=config.seed,
            momentum_params=config.momentum_params,
            mean_reversion_params=config.mean_reversion_params,
            fundamental_params=config.fundamental_params,
            noise_params=config.noise_params,
            market_maker_params=config.market_maker_params,
        )
        runner = SimulationRunner(runner_config)
        state = runner.run()

        tick_history = [
            TickSnapshotSchema(
                tick=s.tick,
                mid_price=s.mid_price,
                best_bid=s.best_bid,
                best_ask=s.best_ask,
                spread=s.spread,
                last_trade_price=s.last_trade_price,
                last_trade_qty=s.last_trade_qty,
                volume_this_tick=s.volume_this_tick,
                trade_count_this_tick=s.trade_count_this_tick,
                bid_depth=[[p, q] for p, q in s.bid_depth],
                ask_depth=[[p, q] for p, q in s.ask_depth],
            )
            for s in state.tick_history
        ]

        agent_final = [
            AgentSnapshotSchema(
                agent_id=s.agent_id,
                agent_type=s.agent_type,
                cash=s.cash,
                inventory=s.inventory,
                portfolio_value=s.portfolio_value,
                open_orders=s.open_orders,
                trade_count=s.trade_count,
            )
            for s in state.get_agent_final_snapshots()
        ]

        analytics = None
        prices = state.get_price_series()
        if len(prices) >= 10:
            try:
                analyzer = StylizedFactsAnalyzer(prices)
                analytics = analyzer.run_all()
            except Exception:
                analytics = None

        result = SimulationResultSchema(
            simulation_id=sim_id,
            n_ticks=config.n_ticks,
            config=config,
            tick_history=tick_history,
            agent_final_state=agent_final,
            analytics=analytics,
        )
        _simulations[sim_id]["result"] = result
        _simulations[sim_id]["status"] = "complete"
    except Exception as e:
        _simulations[sim_id]["status"] = "error"
        _simulations[sim_id]["error"] = str(e)
