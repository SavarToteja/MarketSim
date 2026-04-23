import type { SimConfig, SimulationResult, StylizedFacts } from "../types";

const BASE = "http://localhost:8000";

async function post<T>(path: string, body: unknown): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`POST ${path} failed: ${res.status}`);
  return res.json();
}

async function get<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`);
  if (!res.ok) throw new Error(`GET ${path} failed: ${res.status}`);
  return res.json();
}

export async function startSimulation(config: SimConfig): Promise<{ simulation_id: string }> {
  return post("/simulation/start", config);
}

export async function pollStatus(id: string): Promise<{ status: string; error?: string }> {
  return get(`/simulation/status/${id}`);
}

export async function fetchResult(id: string): Promise<SimulationResult> {
  return get(`/simulation/result/${id}`);
}

export async function fetchStylizedFacts(id: string): Promise<StylizedFacts> {
  return get(`/analytics/stylized-facts/${id}`);
}

export async function fetchAgentPerformance(id: string): Promise<unknown> {
  return get(`/analytics/agent-performance/${id}`);
}
