import {
  CartesianGrid,
  ComposedChart,
  Line,
  Bar,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  Legend,
} from "recharts";
import type { TickSnapshot } from "../../types";
import "./PriceChart.css";

interface Props {
  history: TickSnapshot[];
}

export function PriceChart({ history }: Props) {
  const data = history.map((s) => ({
    tick: s.tick,
    price: parseFloat(s.mid_price.toFixed(4)),
    volume: parseFloat(s.volume_this_tick.toFixed(2)),
  }));

  return (
    <div className="price-chart-container">
      <h3>Price & Volume</h3>
      <ResponsiveContainer width="100%" height={300}>
        <ComposedChart data={data} margin={{ top: 4, right: 16, bottom: 4, left: 8 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#313244" />
          <XAxis dataKey="tick" stroke="#585b70" tick={{ fontSize: 10 }} />
          <YAxis yAxisId="price" domain={["auto", "auto"]} stroke="#89b4fa" tick={{ fontSize: 10 }} />
          <YAxis yAxisId="volume" orientation="right" stroke="#a6e3a1" tick={{ fontSize: 10 }} />
          <Tooltip
            contentStyle={{ background: "#1e1e2e", border: "1px solid #313244", fontSize: 11 }}
            labelStyle={{ color: "#cdd6f4" }}
          />
          <Legend wrapperStyle={{ fontSize: 11 }} />
          <Bar yAxisId="volume" dataKey="volume" fill="#a6e3a1" opacity={0.4} name="Volume" />
          <Line
            yAxisId="price"
            type="monotone"
            dataKey="price"
            stroke="#89b4fa"
            dot={false}
            strokeWidth={1.5}
            name="Mid Price"
          />
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}
