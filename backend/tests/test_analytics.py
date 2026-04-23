import numpy as np
import pytest
from app.analytics.stylized_facts import StylizedFactsAnalyzer


def test_normal_returns_low_kurtosis():
    rng = np.random.default_rng(42)
    prices = np.cumprod(1 + rng.normal(0, 0.01, 1000))
    prices = list(100.0 * prices)
    analyzer = StylizedFactsAnalyzer(prices)
    kurtosis = analyzer.excess_kurtosis()
    # Normal distribution has ~0 excess kurtosis; should be in reasonable range
    assert -2.0 < kurtosis < 5.0


def test_fat_tail_returns_high_kurtosis():
    rng = np.random.default_rng(0)
    # t-distribution with 3 degrees of freedom → fat tails
    returns = rng.standard_t(df=3, size=2000) * 0.005
    prices = list(100.0 * np.cumprod(1 + returns))
    analyzer = StylizedFactsAnalyzer(prices)
    kurtosis = analyzer.excess_kurtosis()
    assert kurtosis > 3.0


def test_hill_estimator_returns_float():
    rng = np.random.default_rng(1)
    prices = list(100.0 * np.cumprod(1 + rng.normal(0, 0.01, 500)))
    analyzer = StylizedFactsAnalyzer(prices)
    alpha = analyzer.hill_estimator()
    assert isinstance(alpha, float)
    assert alpha > 0


def test_ljung_box_clustered_volatility():
    rng = np.random.default_rng(2)
    # GARCH-like: variance clusters
    n = 1000
    returns = np.zeros(n)
    sigma = 0.01
    for i in range(1, n):
        sigma = max(0.001, 0.95 * sigma + 0.05 * abs(returns[i - 1]))
        returns[i] = rng.normal(0, sigma)
    prices = list(100.0 * np.cumprod(1 + returns))
    analyzer = StylizedFactsAnalyzer(prices)
    result = analyzer.volatility_clustering_ljung_box()
    assert "statistic" in result
    assert "p_value" in result
    assert "significant" in result
    # Clustered vol should be detected
    assert result["significant"] is True


def test_run_all_keys():
    rng = np.random.default_rng(3)
    prices = list(100.0 * np.cumprod(1 + rng.normal(0, 0.01, 300)))
    analyzer = StylizedFactsAnalyzer(prices)
    result = analyzer.run_all()
    required_keys = [
        "n_prices", "n_returns", "excess_kurtosis", "hill_estimator",
        "ljung_box_squared_returns", "acf_squared_returns", "acf_returns",
    ]
    for key in required_keys:
        assert key in result


def test_insufficient_data_raises():
    with pytest.raises(ValueError):
        StylizedFactsAnalyzer([100.0])
