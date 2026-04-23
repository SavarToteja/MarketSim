import type { AgentSnapshot } from "../../types";
import "./AgentStatsPanel.css";

interface Props {
  agents: AgentSnapshot[];
}

const TYPE_COLORS: Record<string, string> = {
  momentum: "#89b4fa",
  mean_reversion: "#b4befe",
  fundamental: "#a6e3a1",
  noise: "#f9e2af",
  market_maker: "#f38ba8",
};

const TYPES = ["momentum", "mean_reversion", "fundamental", "noise", "market_maker"];

export function AgentStatsPanel({ agents }: Props) {
  const grouped = TYPES.reduce<Record<string, AgentSnapshot[]>>((acc, t) => {
    acc[t] = agents.filter((a) => a.agent_type === t);
    return acc;
  }, {});

  return (
    <div className="agent-stats">
      <h3>Agent Performance</h3>
      {TYPES.map((type) => {
        const group = grouped[type];
        if (!group?.length) return null;
        const avgPV = group.reduce((s, a) => s + a.portfolio_value, 0) / group.length;
        const totalTrades = group.reduce((s, a) => s + a.trade_count, 0);
        return (
          <div key={type} className="agent-group">
            <div className="agent-type-header" style={{ borderColor: TYPE_COLORS[type] }}>
              <span className="type-dot" style={{ background: TYPE_COLORS[type] }} />
              <span className="type-name">{type.replace("_", " ")}</span>
              <span className="type-count">{group.length} agents</span>
              <span className="type-avg-pv">Avg PV: ${avgPV.toFixed(0)}</span>
              <span className="type-trades">{totalTrades} trades</span>
            </div>
          </div>
        );
      })}
      <table className="agent-table">
        <thead>
          <tr>
            <th>Agent</th>
            <th>Type</th>
            <th>Cash</th>
            <th>Inventory</th>
            <th>Portfolio Value</th>
            <th>Trades</th>
          </tr>
        </thead>
        <tbody>
          {agents.map((a) => (
            <tr key={a.agent_id}>
              <td>{a.agent_id}</td>
              <td>
                <span className="type-badge" style={{ background: TYPE_COLORS[a.agent_type] + "33", color: TYPE_COLORS[a.agent_type] }}>
                  {a.agent_type.replace("_", " ")}
                </span>
              </td>
              <td>${a.cash.toFixed(0)}</td>
              <td>{a.inventory.toFixed(1)}</td>
              <td>${a.portfolio_value.toFixed(0)}</td>
              <td>{a.trade_count}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
