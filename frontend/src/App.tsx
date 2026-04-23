import { AgentStatsPanel } from "./components/AgentStatsPanel/AgentStatsPanel";
import { AnalyticsPanel } from "./components/AnalyticsPanel/AnalyticsPanel";
import { OrderBookView } from "./components/OrderBook/OrderBookView";
import { PriceChart } from "./components/PriceChart/PriceChart";
import { SimConfigForm } from "./components/SimConfigForm/SimConfigForm";
import { useSimulation } from "./hooks/useSimulation";
import type { SimConfig } from "./types";
import "./App.css";

export default function App() {
  const { status, result, error, start, reset } = useSimulation();

  const handleSubmit = (config: SimConfig) => {
    start(config);
  };

  const lastSnapshot = result?.tick_history[result.tick_history.length - 1];

  return (
    <div className="app">
      <header className="app-header">
        <h1>MarketSim</h1>
        <span className="subtitle">Multi-Agent Financial Market Simulator</span>
        {status === "running" && <span className="status-badge running">Running...</span>}
        {status === "complete" && (
          <button className="reset-btn" onClick={reset}>New Simulation</button>
        )}
        {status === "error" && (
          <button className="reset-btn error" onClick={reset}>Reset</button>
        )}
      </header>

      <main className="app-main">
        {status === "idle" && (
          <div className="config-section">
            <SimConfigForm onSubmit={handleSubmit} disabled={false} />
            <div className="intro">
              <h2>About</h2>
              <p>Agent-based market simulator with a limit order book and 5 trading archetypes.</p>
              <ul>
                <li><b>Momentum</b> — follows price trends</li>
                <li><b>Mean Reversion</b> — bets on Bollinger-band breakouts reverting</li>
                <li><b>Fundamental</b> — trades toward a private fair value estimate</li>
                <li><b>Noise</b> — random order placement</li>
                <li><b>Market Maker</b> — posts two-sided quotes with vol-adjusted spread</li>
              </ul>
            </div>
          </div>
        )}

        {status === "running" && (
          <div className="loading-section">
            <div className="spinner" />
            <p>Running simulation...</p>
          </div>
        )}

        {status === "error" && (
          <div className="error-section">
            <p>Error: {error}</p>
          </div>
        )}

        {status === "complete" && result && (
          <div className="dashboard">
            <div className="dashboard-top">
              <div className="chart-col">
                <PriceChart history={result.tick_history} />
              </div>
              {lastSnapshot && (
                <div className="ob-col">
                  <OrderBookView snapshot={lastSnapshot} />
                </div>
              )}
            </div>

            {result.analytics && (
              <AnalyticsPanel facts={result.analytics} />
            )}

            <AgentStatsPanel agents={result.agent_final_state} />
          </div>
        )}
      </main>
    </div>
  );
}
