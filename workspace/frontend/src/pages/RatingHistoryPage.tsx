import { useEffect, useState } from "react";
import { Link, useParams, useNavigate } from "react-router-dom";
import { apiFetch } from "../lib/api";
import type { RatingHistoryResponse } from "../lib/types";

export default function RatingHistoryPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [data, setData] = useState<RatingHistoryResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => { load(); }, [id]);

  async function load() {
    const resp = await apiFetch(`/fighters/${id}/rating/history`);
    if (resp.status === 401) { navigate("/login"); return; }
    if (!resp.ok) { navigate("/discover"); return; }
    setData(await resp.json());
    setLoading(false);
  }

  if (loading) return <p style={{ padding: 40 }}>Loading rating history...</p>;
  if (!data) return null;

  const minRating = Math.min(data.current_rating, ...data.history.map((h) => h.rating_before), ...data.history.map((h) => h.rating_after));
  const maxRating = Math.max(data.current_rating, ...data.history.map((h) => h.rating_before), ...data.history.map((h) => h.rating_after));
  const range = Math.max(1, maxRating - minRating);

  // Build SVG path
  const W = 700, H = 160, PAD = 50;
  const points = data.history.map((h, i) => {
    const x = PAD + (i / Math.max(1, data.history.length - 1 || 1)) * (W - PAD * 2);
    const y = H - PAD - ((h.rating_after - minRating) / range) * (H - PAD * 2);
    return { x, y, ...h };
  });

  const pathD = points.length > 1
    ? `M ${points.map((p) => `${p.x},${p.y}`).join(" L ")}`
    : points.length === 1
      ? `M ${points[0]!.x},${points[0]!.y} L ${points[0]!.x},${points[0]!.y}`
      : "";

  return (
    <div style={{ maxWidth: 900, margin: "20px auto", fontFamily: "system-ui" }}>
      <Link to={`/fighters/public/${id}`} style={{ fontSize: 14 }}>&larr; Back to profile</Link>
      <h1 style={{ marginTop: 8 }}>{data.fighter_name} — Rating History</h1>
      <p style={{ fontSize: 18, color: "#666" }}>
        Current Rating: <strong>{data.current_rating}</strong>
        <span style={{ marginLeft: 12, fontSize: 14, color: "#999" }}>({data.history.length} battles)</span>
      </p>

      {data.history.length === 0 ? (
        <p style={{ color: "#999", textAlign: "center", padding: 40 }}>No battles fought yet.</p>
      ) : (
        <>
          {/* Graph */}
          <div style={{ background: "#fff", border: "1px solid #ddd", borderRadius: 8, padding: 16, marginBottom: 24, overflowX: "auto" }}>
            <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", height: 160, minWidth: 500 }}>
              {/* Y axis labels */}
              {[0, 0.25, 0.5, 0.75, 1].map((frac) => {
                const val = minRating + frac * range;
                const y = H - PAD - frac * (H - PAD * 2);
                return (
                  <g key={frac}>
                    <line x1={PAD} y1={y} x2={W - PAD} y2={y} stroke="#eee" strokeWidth={1} />
                    <text x={PAD - 8} y={y + 3} textAnchor="end" fontSize={10} fill="#999">{Math.round(val)}</text>
                  </g>
                );
              })}
              {/* Line */}
              {pathD && <path d={pathD} fill="none" stroke="#007bff" strokeWidth={2} />}
              {/* Points */}
              {points.map((p, i) => (
                <circle key={i} cx={p.x} cy={p.y} r={3}
                  fill={p.result === "win" ? "#28a745" : p.result === "loss" ? "#dc3545" : "#999"} />
              ))}
            </svg>
            <div style={{ display: "flex", gap: 16, fontSize: 12, marginTop: 4, justifyContent: "center" }}>
              <span><span style={{ color: "#28a745" }}>●</span> Win</span>
              <span><span style={{ color: "#dc3545" }}>●</span> Loss</span>
              <span><span style={{ color: "#999" }}>●</span> Draw</span>
            </div>
          </div>

          {/* Table */}
          <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
            <thead>
              <tr style={{ borderBottom: "2px solid #333" }}>
                <th style={{ textAlign: "left", padding: "6px 8px" }}>Battle</th>
                <th style={{ textAlign: "left", padding: "6px 8px" }}>Opponent</th>
                <th style={{ textAlign: "center", padding: "6px 8px" }}>Result</th>
                <th style={{ textAlign: "center", padding: "6px 8px" }}>Before</th>
                <th style={{ textAlign: "center", padding: "6px 8px" }}>After</th>
                <th style={{ textAlign: "center", padding: "6px 8px" }}>Change</th>
              </tr>
            </thead>
            <tbody>
              {data.history.map((h) => (
                <tr key={h.battle_id} style={{ borderBottom: "1px solid #eee" }}>
                  <td style={{ padding: "6px 8px" }}>
                    <Link to={`/battles/${h.battle_id}`}>#{h.battle_id}</Link>
                  </td>
                  <td style={{ padding: "6px 8px" }}>
                    {h.opponent_name ? (
                      <span>{h.opponent_name}</span>
                    ) : (
                      <span style={{ color: "#999" }}>—</span>
                    )}
                  </td>
                  <td style={{
                    textAlign: "center", padding: "6px 8px", fontWeight: 700,
                    color: h.result === "win" ? "#28a745" : h.result === "loss" ? "#dc3545" : "#666",
                    textTransform: "uppercase",
                  }}>
                    {h.result}
                  </td>
                  <td style={{ textAlign: "center", padding: "6px 8px" }}>{h.rating_before}</td>
                  <td style={{ textAlign: "center", padding: "6px 8px", fontWeight: 600 }}>{h.rating_after}</td>
                  <td style={{
                    textAlign: "center", padding: "6px 8px", fontWeight: 700,
                    color: h.rating_change > 0 ? "#28a745" : h.rating_change < 0 ? "#dc3545" : "#666",
                  }}>
                    {h.rating_change > 0 ? "+" : ""}{h.rating_change}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </>
      )}
    </div>
  );
}
