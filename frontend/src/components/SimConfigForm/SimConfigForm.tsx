import { useState } from "react";
import type { SimConfig } from "../../types";
import "./SimConfigForm.css";

interface Props {
  onSubmit: (config: SimConfig) => void;
  disabled: boolean;
}

const defaults: SimConfig = {
  n_ticks: 1000,
  initial_price: 100,
  fundamental_value: 100,
  agent_counts: { momentum: 5, mean_reversion: 5, fundamental: 5, noise: 10, market_maker: 2 },
  initial_cash: 100000,
  initial_inventory: 100,
  seed: null,
};

export function SimConfigForm({ onSubmit, disabled }: Props) {
  const [cfg, setCfg] = useState<SimConfig>(defaults);

  const setField = (field: keyof SimConfig, value: unknown) =>
    setCfg((prev) => ({ ...prev, [field]: value }));

  const setAgentCount = (type: keyof SimConfig["agent_counts"], value: number) =>
    setCfg((prev) => ({ ...prev, agent_counts: { ...prev.agent_counts, [type]: value } }));

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSubmit(cfg);
  };

  return (
    <form className="sim-config-form" onSubmit={handleSubmit}>
      <h2>Simulation Config</h2>
      <div className="form-grid">
        <label>
          Ticks
          <input type="number" min={10} max={50000} value={cfg.n_ticks}
            onChange={(e) => setField("n_ticks", parseInt(e.target.value))} />
        </label>
        <label>
          Initial Price
          <input type="number" min={0.01} step={0.01} value={cfg.initial_price}
            onChange={(e) => setField("initial_price", parseFloat(e.target.value))} />
        </label>
        <label>
          Fundamental Value
          <input type="number" min={0.01} step={0.01} value={cfg.fundamental_value}
            onChange={(e) => setField("fundamental_value", parseFloat(e.target.value))} />
        </label>
        <label>
          Seed (optional)
          <input type="number" placeholder="random" value={cfg.seed ?? ""}
            onChange={(e) => setField("seed", e.target.value ? parseInt(e.target.value) : null)} />
        </label>
      </div>

      <h3>Agent Counts</h3>
      <div className="form-grid agent-grid">
        {(Object.keys(cfg.agent_counts) as Array<keyof SimConfig["agent_counts"]>).map((type) => (
          <label key={type}>
            {type.replace("_", " ")}
            <input type="number" min={0} max={type === "noise" ? 100 : 50}
              value={cfg.agent_counts[type]}
              onChange={(e) => setAgentCount(type, parseInt(e.target.value))} />
          </label>
        ))}
      </div>

      <button type="submit" disabled={disabled} className="run-btn">
        {disabled ? "Running..." : "Run Simulation"}
      </button>
    </form>
  );
}
