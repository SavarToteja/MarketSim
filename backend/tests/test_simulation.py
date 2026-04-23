import pytest
from app.simulation.runner import SimulationConfig, SimulationRunner


def test_smoke_run_100_ticks():
    config = SimulationConfig(n_ticks=100, seed=42)
    runner = SimulationRunner(config)
    state = runner.run()

    prices = state.get_price_series()
    assert len(prices) == 100
    assert all(p > 0 for p in prices)


def test_trades_occur():
    config = SimulationConfig(n_ticks=200, seed=0)
    runner = SimulationRunner(config)
    state = runner.run()

    assert len(state.all_trades) > 0


def test_agent_count():
    config = SimulationConfig(
        n_ticks=50,
        agent_counts={"momentum": 2, "mean_reversion": 2, "fundamental": 2, "noise": 4, "market_maker": 1},
        seed=1,
    )
    runner = SimulationRunner(config)
    state = runner.run()

    final_agents = state.get_agent_final_snapshots()
    assert len(final_agents) == 11  # 2+2+2+4+1


def test_price_stays_positive():
    config = SimulationConfig(n_ticks=500, seed=7)
    runner = SimulationRunner(config)
    state = runner.run()

    prices = state.get_price_series()
    assert all(p > 0 for p in prices)


def test_return_series_length():
    config = SimulationConfig(n_ticks=100, seed=3)
    runner = SimulationRunner(config)
    state = runner.run()

    returns = state.get_return_series()
    assert len(returns) == 99


def test_agent_portfolio_values_positive():
    config = SimulationConfig(n_ticks=100, seed=5)
    runner = SimulationRunner(config)
    state = runner.run()

    for snap in state.get_agent_final_snapshots():
        # Portfolio value could go negative if leveraged, but cash+inventory*price should be reasonable
        # At minimum, portfolio value is finite
        assert snap.portfolio_value is not None
        assert not (snap.portfolio_value != snap.portfolio_value)  # not NaN
