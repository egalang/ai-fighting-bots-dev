import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch } from "../lib/api";
import type { LeaderboardResponse } from "../lib/types";

const ATTRS = ["power", "speed", "stamina", "toughness", "accuracy", "agility"] as const;

export default function LeaderboardPage() {
  const navigate = useNavigate();
  const [data, setData] = useState<LeaderboardResponse | null>(null);
  const [page, setPage] = useState(0);
  const PAGE_SIZE = 20;

  useEffect(() => { load(); }, [page]);

  async function load() {
    const params = new URLSearchParams({ skip: String(page * PAGE_SIZE), limit: String(PAGE_SIZE) });
    const resp = await apiFetch(`/fighters/rating/leaderboard?${params}`);
    if (resp.status === 401) { navigate("/login"); return; }
    if (resp.ok) setData(await resp.json());
  }

  const totalPages = data ? Math.ceil(data.total / PAGE_SIZE) : 0;

  return (
    <div style={{ maxWidth: 960, margin: "20px auto", fontFamily: "system-ui" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1>Leaderboard</h1>
        <div>
          <Link to="/discover" style={{ marginRight: 12 }}>Discover</Link>
          <Link to="/dashboard">Dashboard</Link>
        </div>
      </div>

      {!data && <p>Loading leaderboard...</p>}

      {data && data.total === 0 && (
        <p style={{ color: "#999", textAlign: "center", padding: 40 }}>No published fighters yet.</p>
      )}

      {data && data.entries.length > 0 && (
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #333" }}>
              <th style={{ textAlign: "left", padding: "8px 12px", width: 50 }}>#</th>
              <th style={{ textAlign: "left", padding: "8px 12px" }}>Fighter</th>
              <th style={{ textAlign: "center", padding: "8px 12px" }}>Rating</th>
              <th style={{ textAlign: "center", padding: "8px 12px" }}>W/L</th>
              <th style={{ textAlign: "center", padding: "8px 12px" }}>HP</th>
              {ATTRS.map((a) => (
                <th key={a} style={{ textAlign: "center", padding: "8px 12px", textTransform: "capitalize", fontSize: 12 }}>
                  {a.slice(0, 3)}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.entries.map((e) => (
              <tr key={e.fighter_id} style={{ borderBottom: "1px solid #eee" }}>
                <td style={{ padding: "8px 12px", fontWeight: 700, fontSize: 15 }}>
                  {e.rank <= 3 ? medal(e.rank) : e.rank}
                </td>
                <td style={{ padding: "8px 12px" }}>
                  <Link to={`/fighters/public/${e.fighter_id}`} style={{ fontWeight: 600, textDecoration: "none" }}>
                    {e.name}
                  </Link>
                </td>
                <td style={{ textAlign: "center", padding: "8px 12px", fontWeight: 700, fontSize: 16 }}>
                  {e.rating}
                </td>
                <td style={{ textAlign: "center", padding: "8px 12px" }}>
                  <span style={{ color: "#28a745" }}>{e.wins}</span> / <span style={{ color: "#dc3545" }}>{e.losses}</span>
                </td>
                <td style={{ textAlign: "center", padding: "8px 12px" }}>{e.max_hp}</td>
                {ATTRS.map((a) => (
                  <td key={a} style={{ textAlign: "center", padding: "8px 12px", fontSize: 13 }}>{e[a]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {totalPages > 1 && (
        <div style={{ display: "flex", justifyContent: "center", alignItems: "center", gap: 12, marginTop: 24 }}>
          <button disabled={page === 0} onClick={() => setPage((p) => p - 1)}
            style={pageBtn(page === 0)}>Prev</button>
          <span style={{ fontSize: 14, color: "#666" }}>Page {page + 1} of {totalPages}</span>
          <button disabled={page >= totalPages - 1} onClick={() => setPage((p) => p + 1)}
            style={pageBtn(page >= totalPages - 1)}>Next</button>
        </div>
      )}
    </div>
  );
}

function medal(rank: number) {
  if (rank === 1) return "🥇";
  if (rank === 2) return "🥈";
  if (rank === 3) return "🥉";
  return rank;
}

function pageBtn(disabled: boolean): React.CSSProperties {
  return {
    padding: "6px 14px", border: "1px solid #ccc", borderRadius: 4,
    background: disabled ? "#f5f5f5" : "#fff",
    cursor: disabled ? "not-allowed" : "pointer",
    fontSize: 13, opacity: disabled ? 0.5 : 1,
  };
}
