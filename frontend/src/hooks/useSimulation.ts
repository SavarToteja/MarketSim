import { useCallback, useEffect, useRef, useReducer } from "react";
import { fetchResult, pollStatus, startSimulation } from "../api/client";
import type { SimConfig, SimulationResult, SimStatus } from "../types";

interface State {
  status: SimStatus;
  simulationId: string | null;
  result: SimulationResult | null;
  error: string | null;
}

type Action =
  | { type: "START"; simulationId: string }
  | { type: "COMPLETE"; result: SimulationResult }
  | { type: "ERROR"; error: string }
  | { type: "RESET" };

function reducer(state: State, action: Action): State {
  switch (action.type) {
    case "START":
      return { status: "running", simulationId: action.simulationId, result: null, error: null };
    case "COMPLETE":
      return { ...state, status: "complete", result: action.result };
    case "ERROR":
      return { ...state, status: "error", error: action.error };
    case "RESET":
      return { status: "idle", simulationId: null, result: null, error: null };
    default:
      return state;
  }
}

const initial: State = { status: "idle", simulationId: null, result: null, error: null };

export function useSimulation() {
  const [state, dispatch] = useReducer(reducer, initial);
  const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const stopPolling = () => {
    if (pollRef.current !== null) {
      clearInterval(pollRef.current);
      pollRef.current = null;
    }
  };

  useEffect(() => {
    if (state.status !== "running" || !state.simulationId) return;

    const id = state.simulationId;
    pollRef.current = setInterval(async () => {
      try {
        const { status, error } = await pollStatus(id);
        if (status === "complete") {
          stopPolling();
          const result = await fetchResult(id);
          dispatch({ type: "COMPLETE", result });
        } else if (status === "error") {
          stopPolling();
          dispatch({ type: "ERROR", error: error ?? "Unknown error" });
        }
      } catch (e) {
        stopPolling();
        dispatch({ type: "ERROR", error: String(e) });
      }
    }, 500);

    return stopPolling;
  }, [state.status, state.simulationId]);

  const start = useCallback(async (config: SimConfig) => {
    try {
      const { simulation_id } = await startSimulation(config);
      dispatch({ type: "START", simulationId: simulation_id });
    } catch (e) {
      dispatch({ type: "ERROR", error: String(e) });
    }
  }, []);

  const reset = useCallback(() => dispatch({ type: "RESET" }), []);

  return { ...state, start, reset };
}
