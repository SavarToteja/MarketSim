import {
  Bar,
  BarChart,
  CartesianGrid,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type { StylizedFacts } from "../../types";
import "./AnalyticsPanel.css";

interface Props {
  facts: StylizedFacts;
}

export function AnalyticsPanel({ facts }: Props) {
  const acfData = facts.acf_squared_returns.lags.map((lag, i) => ({
    lag,
    acf: parseFloat(facts.acf_squared_returns.acf[i].toFixed(4)),
  }));

  const isFatTail = facts.excess_kurtosis > 3;
  const lb = facts.ljung_box_squared_returns;

  return (
    <div className="analytics-panel">
      <h3>Stylized Facts Validation</h3>
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-label">Excess Kurtosis</div>
          <div className="stat-value" style={{ color: isFatTail ? "#a6e3a1" : "#f9e2af" }}>
            {facts.excess_kurtosis.toFixed(3)}
          </div>
          <div className="stat-note">
            {isFatTail ? "✓ Fat tails detected (>3)" : "Normal tail weight"}
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Hill Estimator (α)</div>
          <div className="stat-value" style={{ color: "#89b4fa" }}>
            {isFinite(facts.hill_estimator) ? facts.hill_estimator.toFixed(3) : "N/A"}
          </div>
          <div className="stat-note">Tail index (financial: 2–5)</div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Volatility Clustering</div>
          <div className="stat-value" style={{ color: lb.significant ? "#a6e3a1" : "#f38ba8" }}>
            {lb.significant ? "✓ Detected" : "Not detected"}
          </div>
          <div className="stat-note">Ljung-Box p = {lb.p_value.toExponential(2)}</div>
        </div>

        <div className="stat-card">
          <div className="stat-label">Sample</div>
          <div className="stat-value" style={{ color: "#cdd6f4" }}>{facts.n_returns}</div>
          <div className="stat-note">log returns analyzed</div>
        </div>
      </div>

      <div className="acf-chart">
        <div className="acf-title">ACF of Squared Returns (Volatility Clustering)</div>
        <ResponsiveContainer width="100%" height={160}>
          <BarChart data={acfData} margin={{ top: 4, right: 8, bottom: 4, left: 0 }}>
            <CartesianGrid strokeDasharray="2 2" stroke="#313244" />
            <XAxis dataKey="lag" stroke="#585b70" tick={{ fontSize: 9 }} />
            <YAxis stroke="#585b70" tick={{ fontSize: 9 }} domain={[-0.2, 0.5]} />
            <Tooltip
              contentStyle={{ background: "#1e1e2e", border: "1px solid #313244", fontSize: 10 }}
            />
            <ReferenceLine y={0} stroke="#45475a" />
            <Bar dataKey="acf" fill="#89b4fa" name="ACF" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
