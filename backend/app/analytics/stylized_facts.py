import math
from typing import Any, Dict, List, Optional

import numpy as np
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox


class StylizedFactsAnalyzer:
    def __init__(self, prices: List[float]):
        self.prices = np.array(prices, dtype=float)
        if len(self.prices) < 2:
            raise ValueError("Need at least 2 prices to compute returns")
        self.log_returns = np.diff(np.log(self.prices))

    def excess_kurtosis(self) -> float:
        return float(stats.kurtosis(self.log_returns, fisher=True))

    def hill_estimator(self, k: Optional[int] = None) -> float:
        n = len(self.log_returns)
        if k is None:
            k = max(10, int(math.floor(math.sqrt(n))))
        k = min(k, n - 1)
        abs_returns = np.sort(np.abs(self.log_returns))[::-1]
        top_k = abs_returns[:k]
        if top_k[-1] <= 0:
            return float("nan")
        log_ratios = np.log(top_k / top_k[-1])
        alpha = float(k / np.sum(log_ratios))
        return alpha

    def volatility_clustering_ljung_box(self, lags: int = 20) -> Dict[str, Any]:
        sq_returns = self.log_returns ** 2
        result = acorr_ljungbox(sq_returns, lags=[lags], return_df=True)
        statistic = float(result["lb_stat"].iloc[0])
        p_value = float(result["lb_pvalue"].iloc[0])
        return {
            "statistic": statistic,
            "p_value": p_value,
            "lags": lags,
            "significant": p_value < 0.05,
        }

    def autocorrelation_squared_returns(self, max_lag: int = 50) -> Dict[str, List[float]]:
        sq_returns = self.log_returns ** 2
        n = len(sq_returns)
        max_lag = min(max_lag, n - 1)
        mean = sq_returns.mean()
        var = sq_returns.var()
        if var == 0:
            return {"lags": list(range(1, max_lag + 1)), "acf": [0.0] * max_lag}
        acf = []
        for lag in range(1, max_lag + 1):
            cov = np.mean((sq_returns[lag:] - mean) * (sq_returns[:-lag] - mean))
            acf.append(float(cov / var))
        return {"lags": list(range(1, max_lag + 1)), "acf": acf}

    def return_autocorrelation(self, max_lag: int = 20) -> Dict[str, List[float]]:
        n = len(self.log_returns)
        max_lag = min(max_lag, n - 1)
        mean = self.log_returns.mean()
        var = self.log_returns.var()
        if var == 0:
            return {"lags": list(range(1, max_lag + 1)), "acf": [0.0] * max_lag}
        acf = []
        for lag in range(1, max_lag + 1):
            cov = np.mean((self.log_returns[lag:] - mean) * (self.log_returns[:-lag] - mean))
            acf.append(float(cov / var))
        return {"lags": list(range(1, max_lag + 1)), "acf": acf}

    def run_all(self) -> Dict[str, Any]:
        return {
            "n_prices": int(len(self.prices)),
            "n_returns": int(len(self.log_returns)),
            "excess_kurtosis": self.excess_kurtosis(),
            "hill_estimator": self.hill_estimator(),
            "ljung_box_squared_returns": self.volatility_clustering_ljung_box(),
            "acf_squared_returns": self.autocorrelation_squared_returns(),
            "acf_returns": self.return_autocorrelation(),
        }
