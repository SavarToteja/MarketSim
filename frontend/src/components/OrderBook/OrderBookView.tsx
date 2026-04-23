import type { TickSnapshot } from "../../types";
import "./OrderBookView.css";

interface Props {
  snapshot: TickSnapshot;
}

const DEPTH = 10;

export function OrderBookView({ snapshot }: Props) {
  const asks = [...snapshot.ask_depth].reverse().slice(0, DEPTH);
  const bids = snapshot.bid_depth.slice(0, DEPTH);

  const maxQty = Math.max(
    ...bids.map(([, q]) => q),
    ...asks.map(([, q]) => q),
    1
  );

  return (
    <div className="order-book">
      <h3>Order Book</h3>
      <div className="ob-meta">
        <span>Mid: <b>{snapshot.mid_price?.toFixed(3) ?? "—"}</b></span>
        <span>Spread: <b>{snapshot.spread?.toFixed(3) ?? "—"}</b></span>
      </div>
      <div className="ob-header">
        <span>Price</span>
        <span>Size</span>
      </div>
      <div className="ob-asks">
        {asks.map(([price, qty], i) => (
          <div key={i} className="ob-row ask-row">
            <div className="ob-bar ask-bar" style={{ width: `${(qty / maxQty) * 100}%` }} />
            <span className="ob-price ask-price">{price.toFixed(3)}</span>
            <span className="ob-qty">{qty.toFixed(1)}</span>
          </div>
        ))}
      </div>
      <div className="ob-mid-line" />
      <div className="ob-bids">
        {bids.map(([price, qty], i) => (
          <div key={i} className="ob-row bid-row">
            <div className="ob-bar bid-bar" style={{ width: `${(qty / maxQty) * 100}%` }} />
            <span className="ob-price bid-price">{price.toFixed(3)}</span>
            <span className="ob-qty">{qty.toFixed(1)}</span>
          </div>
        ))}
      </div>
    </div>
  );
}
