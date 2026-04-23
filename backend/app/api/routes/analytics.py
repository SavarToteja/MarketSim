from fastapi import APIRouter, HTTPException

from ...analytics.stylized_facts import StylizedFactsAnalyzer
from .simulation import _simulations

router = APIRouter(prefix="/analytics", tags=["analytics"])


def _get_complete_sim(simulation_id: str) -> dict:
    sim = _simulations.get(simulation_id)
    if sim is None:
        raise HTTPException(404, "Simulation not found")
    if sim["status"] != "complete":
        raise HTTPException(409, f"Simulation status: {sim['status']}")
    return sim


@router.get("/stylized-facts/{simulation_id}")
async def get_stylized_facts(simulation_id: str) -> dict:
    sim = _get_complete_sim(simulation_id)
    result = sim["result"]
    prices = [s.mid_price for s in result.tick_history]
    if len(prices) < 10:
        raise HTTPException(422, "Not enough price data for stylized facts analysis")
    analyzer = StylizedFactsAnalyzer(prices)
    return {"simulation_id": simulation_id, **analyzer.run_all()}


@router.get("/agent-performance/{simulation_id}")
async def get_agent_performance(simulation_id: str) -> dict:
    sim = _get_complete_sim(simulation_id)
    agents = sim["result"].agent_final_state
    by_type: dict = {}
    for agent in agents:
        t = agent.agent_type
        if t not in by_type:
            by_type[t] = []
        by_type[t].append({
            "agent_id": agent.agent_id,
            "cash": agent.cash,
            "inventory": agent.inventory,
            "portfolio_value": agent.portfolio_value,
            "trade_count": agent.trade_count,
        })
    return {"simulation_id": simulation_id, "by_type": by_type, "all_agents": [
        {
            "agent_id": a.agent_id,
            "agent_type": a.agent_type,
            "cash": a.cash,
            "inventory": a.inventory,
            "portfolio_value": a.portfolio_value,
            "trade_count": a.trade_count,
        }
        for a in agents
    ]}
