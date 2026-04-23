export interface AgentCounts {
  momentum: number;
  mean_reversion: number;
  fundamental: number;
  noise: number;
  market_maker: number;
}

export interface SimConfig {
  n_ticks: number;
  initial_price: number;
  fundamental_value: number;
  agent_counts: AgentCounts;
  initial_cash: number;
  initial_inventory: number;
  seed: number | null;
}

export interface TickSnapshot {
  tick: number;
  mid_price: number;
  best_bid: number | null;
  best_ask: number | null;
  spread: number | null;
  last_trade_price: number | null;
  last_trade_qty: number | null;
  volume_this_tick: number;
  trade_count_this_tick: number;
  bid_depth: [number, number][];
  ask_depth: [number, number][];
}

export interface AgentSnapshot {
  agent_id: string;
  agent_type: string;
  cash: number;
  inventory: number;
  portfolio_value: number;
  open_orders: number;
  trade_count: number;
}

export interface LjungBox {
  statistic: number;
  p_value: number;
  lags: number;
  significant: boolean;
}

export interface ACFResult {
  lags: number[];
  acf: number[];
}

export interface StylizedFacts {
  n_prices: number;
  n_returns: number;
  excess_kurtosis: number;
  hill_estimator: number;
  ljung_box_squared_returns: LjungBox;
  acf_squared_returns: ACFResult;
  acf_returns: ACFResult;
}

export interface SimulationResult {
  simulation_id: string;
  n_ticks: number;
  config: SimConfig;
  tick_history: TickSnapshot[];
  agent_final_state: AgentSnapshot[];
  analytics: StylizedFacts | null;
}

export type SimStatus = "idle" | "running" | "complete" | "error";
