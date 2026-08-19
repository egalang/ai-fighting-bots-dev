import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch, logout } from "../lib/api";
import type { Battle, Fighter } from "../lib/types";

export default function DashboardPage() {
  const [fighters, setFighters] = useState<Fighter[]>([]);
  const [total, setTotal] = useState(0);
  const [battles, setBattles] = useState<Battle[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    apiFetch("/fighters")
      .then((r) => {
        if (!r.ok) throw new Error();
        return r.json();
      })
      .then((data) => {
        setFighters(data.fighters);
        setTotal(data.total);
      })
      .catch(() => navigate("/login"));

    apiFetch("/battles?limit=10")
      .then((r) => r.ok ? r.json() : [])
      .then((data) => setBattles(Array.isArray(data) ? data : []))
      .catch(() => {});
  }, [navigate]);

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <div style={{ maxWidth: 800, margin: "40px auto", fontFamily: "system-ui" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1>My Fighters ({total})</h1>
        <div>
          <Link to="/discover" style={{ marginRight: 12 }}>
            <button>Discover</button>
          </Link>
          <Link to="/leaderboard" style={{ marginRight: 12 }}>
            <button>Leaderboard</button>
          </Link>
          <Link to="/challenge" style={{ marginRight: 12 }}>
            <button style={{ background: "#28a745", color: "#fff", border: "none", borderRadius: 4, padding: "6px 14px" }}>Challenge</button>
          </Link>
          <Link to="/fighters/new" style={{ marginRight: 12 }}>
            <button>Create Fighter</button>
          </Link>
          <button onClick={handleLogout}>Logout</button>
        </div>
      </div>
      {fighters.length === 0 ? (
        <p>No fighters yet. Create one to get started!</p>
      ) : (
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #333" }}>
              <th style={{ textAlign: "left", padding: 8 }}>Name</th>
              <th style={{ padding: 8 }}>Status</th>
              <th style={{ padding: 8 }}>P</th>
              <th style={{ padding: 8 }}>S</th>
              <th style={{ padding: 8 }}>St</th>
              <th style={{ padding: 8 }}>T</th>
              <th style={{ padding: 8 }}>Acc</th>
              <th style={{ padding: 8 }}>Agi</th>
              <th style={{ padding: 8 }}>HP</th>
              <th style={{ padding: 8 }}>W/L</th>
              <th style={{ padding: 8 }}>Actions</th>
            </tr>
          </thead>
          <tbody>
            {fighters.map((f) => (
              <tr key={f.id} style={{ borderBottom: "1px solid #ddd" }}>
                <td style={{ padding: 8 }}>{f.name}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.status}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.power}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.speed}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.stamina}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.toughness}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.accuracy}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.agility}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.max_hp}</td>
                <td style={{ padding: 8, textAlign: "center" }}>
                  {f.wins}/{f.losses}
                </td>
                <td style={{ padding: 8, textAlign: "center" }}>
                  <Link to={`/fighters/${f.id}`}>Edit</Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      {battles.length > 0 && (
        <>
          <h2 style={{ marginTop: 32 }}>Recent Battles</h2>
          <table style={{ width: "100%", borderCollapse: "collapse" }}>
            <thead>
              <tr style={{ borderBottom: "2px solid #333" }}>
                <th style={{ textAlign: "left", padding: 8 }}>Fighter A</th>
                <th style={{ textAlign: "left", padding: 8 }}>Fighter B</th>
                <th style={{ padding: 8 }}>Winner</th>
                <th style={{ padding: 8 }}>Duration</th>
                <th style={{ padding: 8 }}>Ending</th>
                <th style={{ padding: 8 }}></th>
              </tr>
            </thead>
            <tbody>
              {battles.map((b) => (
                <tr key={b.id} style={{ borderBottom: "1px solid #eee" }}>
                  <td style={{ padding: 8 }}>{b.fighter_a_name}</td>
                  <td style={{ padding: 8 }}>{b.fighter_b_name}</td>
                  <td style={{ padding: 8, textAlign: "center" }}>
                    {b.winner_name ?? "Draw"}
                  </td>
                  <td style={{ padding: 8, textAlign: "center" }}>{b.duration.toFixed(1)}s</td>
                  <td style={{ padding: 8, textAlign: "center", textTransform: "uppercase", fontSize: 13 }}>
                    {b.ending_reason}
                  </td>
                  <td style={{ padding: 8, textAlign: "center" }}>
                    <Link to={`/battles/${b.id}`}>View</Link>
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
