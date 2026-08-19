import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch, logout } from "../lib/api";
import type { Fighter } from "../lib/types";

const ATTRS = ["power", "speed", "stamina", "toughness", "accuracy", "agility"] as const;

export default function ChallengePage() {
  const navigate = useNavigate();
  const [published, setPublished] = useState<Fighter[]>([]);
  const [myFighters, setMyFighters] = useState<Fighter[]>([]);
  const [selectedAttacker, setSelectedAttacker] = useState<number | null>(null);
  const [challenging, setChallenging] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    loadPublished();
    loadMyFighters();
  }, []);

  async function loadPublished() {
    const resp = await apiFetch("/battles/published/list");
    if (resp.status === 401) { navigate("/login"); return; }
    if (resp.ok) {
      const data = await resp.json();
      setPublished(data.fighters);
    }
  }

  async function loadMyFighters() {
    const resp = await apiFetch("/fighters");
    if (resp.ok) {
      const data = await resp.json();
      setMyFighters(data.fighters.filter((f: Fighter) => f.status === "published"));
    }
  }

  async function handleChallenge(targetId: number) {
    if (!selectedAttacker) {
      setError("Select one of your published fighters first");
      return;
    }
    if (selectedAttacker === targetId) {
      setError("Cannot challenge your own fighter");
      return;
    }
    setError("");
    setChallenging(true);
    try {
      const resp = await apiFetch("/battles/challenge", {
        method: "POST",
        body: JSON.stringify({ attacker_fighter_id: selectedAttacker, target_fighter_id: targetId }),
      });
      if (!resp.ok) {
        const data = await resp.json();
        const detail = Array.isArray(data.detail)
          ? data.detail.map((e: { msg: string }) => e.msg).join(", ")
          : data.detail || "Challenge failed";
        throw new Error(detail);
      }
      const battle = await resp.json();
      navigate(`/battles/${battle.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Challenge failed");
    } finally {
      setChallenging(false);
    }
  }

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <div style={{ maxWidth: 900, margin: "40px auto", fontFamily: "system-ui" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1>Challenge</h1>
        <div>
          <Link to="/dashboard" style={{ marginRight: 12 }}>Dashboard</Link>
          <button onClick={handleLogout}>Logout</button>
        </div>
      </div>

      {myFighters.length === 0 ? (
        <div style={{ padding: 20, background: "#fff3cd", borderRadius: 8, marginBottom: 20 }}>
          <p style={{ margin: 0 }}>
            You need a <Link to="/fighters/new">published fighter</Link> to challenge others.
          </p>
        </div>
      ) : (
        <div style={{ marginBottom: 24 }}>
          <h2>Your Fighter</h2>
          <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
            {myFighters.map((f) => (
              <button
                key={f.id}
                onClick={() => setSelectedAttacker(f.id)}
                style={{
                  padding: "10px 16px",
                  border: selectedAttacker === f.id ? "2px solid #007bff" : "2px solid #ddd",
                  borderRadius: 8,
                  background: selectedAttacker === f.id ? "#e7f1ff" : "#fff",
                  cursor: "pointer",
                  fontWeight: selectedAttacker === f.id ? 700 : 400,
                }}
              >
                {f.name} (Rating: {f.rating}, W:{f.wins}/L:{f.losses})
              </button>
            ))}
          </div>
        </div>
      )}

      {error && <p style={{ color: "red" }}>{error}</p>}

      <h2>Opponents</h2>
      {published.length === 0 ? (
        <p style={{ color: "#999" }}>No published fighters available to challenge.</p>
      ) : (
        <table style={{ width: "100%", borderCollapse: "collapse" }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #333" }}>
              <th style={{ textAlign: "left", padding: 8 }}>Name</th>
              {ATTRS.map((a) => (
                <th key={a} style={{ padding: 8, textTransform: "capitalize" }}>
                  {a.slice(0, 3)}
                </th>
              ))}
              <th style={{ padding: 8 }}>HP</th>
              <th style={{ padding: 8 }}>Rating</th>
              <th style={{ padding: 8 }}>W/L</th>
              <th style={{ padding: 8 }}></th>
            </tr>
          </thead>
          <tbody>
            {published.map((f) => (
              <tr key={f.id} style={{ borderBottom: "1px solid #eee" }}>
                <td style={{ padding: 8 }}>{f.name}</td>
                {ATTRS.map((a) => (
                  <td key={a} style={{ padding: 8, textAlign: "center" }}>{f[a]}</td>
                ))}
                <td style={{ padding: 8, textAlign: "center" }}>{f.max_hp}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.rating}</td>
                <td style={{ padding: 8, textAlign: "center" }}>{f.wins}/{f.losses}</td>
                <td style={{ padding: 8 }}>
                  <button
                    onClick={() => handleChallenge(f.id)}
                    disabled={!selectedAttacker || challenging}
                    style={{
                      padding: "6px 14px",
                      background: "#28a745",
                      color: "#fff",
                      border: "none",
                      borderRadius: 4,
                      cursor: selectedAttacker && !challenging ? "pointer" : "not-allowed",
                      opacity: selectedAttacker && !challenging ? 1 : 0.5,
                    }}
                  >
                    {challenging ? "Fighting..." : "Challenge"}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
}
