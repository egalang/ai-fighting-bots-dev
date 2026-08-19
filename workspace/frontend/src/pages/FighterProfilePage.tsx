import { useEffect, useState } from "react";
import { Link, useParams, useNavigate } from "react-router-dom";
import { apiFetch } from "../lib/api";
import type { FighterProfile } from "../lib/types";

const ATTRS = ["power", "speed", "stamina", "toughness", "accuracy", "agility"] as const;

export default function FighterProfilePage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [fighter, setFighter] = useState<FighterProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [myFighters, setMyFighters] = useState<{ id: number; name: string; status: string }[]>([]);
  const [selectedAttacker, setSelectedAttacker] = useState<number | null>(null);
  const [challenging, setChallenging] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => { load(); }, [id]);

  async function load() {
    const [profResp, myResp] = await Promise.all([
      apiFetch(`/battles/published/${id}`),
      apiFetch("/fighters"),
    ]);
    if (profResp.status === 401) { navigate("/login"); return; }
    if (!profResp.ok) { navigate("/discover"); return; }
    setFighter(await profResp.json());
    if (myResp.ok) {
      const data = await myResp.json();
      setMyFighters(data.fighters.filter((f: { status: string }) => f.status === "published"));
    }
    setLoading(false);
  }

  async function handleChallenge() {
    if (!selectedAttacker || !fighter) return;
    setError("");
    setChallenging(true);
    try {
      const resp = await apiFetch("/battles/challenge", {
        method: "POST",
        body: JSON.stringify({ attacker_fighter_id: selectedAttacker, target_fighter_id: fighter.id }),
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

  if (loading) return <p style={{ padding: 40 }}>Loading fighter profile...</p>;
  if (!fighter) return null;

  return (
    <div style={{ maxWidth: 900, margin: "20px auto", fontFamily: "system-ui" }}>
      <Link to="/discover" style={{ fontSize: 14 }}>&larr; Back to Discovery</Link>

      <div style={{ display: "flex", gap: 24, marginTop: 16 }}>
        {/* Left: Fighter info */}
        <div style={{ flex: 2 }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <h1 style={{ margin: 0 }}>{fighter.name}</h1>
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <span style={{ fontSize: 18, color: "#666" }}>⭐ {fighter.rating}</span>
              <Link to={`/fighters/${id}/rating`} style={{ fontSize: 13, color: "#007bff" }}>Rating History</Link>
            </div>
          </div>
          {fighter.description && (
            <p style={{ fontSize: 15, color: "#555", marginTop: 8, lineHeight: 1.5 }}>{fighter.description}</p>
          )}

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 16, marginTop: 20, padding: 16, background: "#f8f9fa", borderRadius: 8 }}>
            {ATTRS.map((a) => (
              <div key={a}>
                <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, marginBottom: 4 }}>
                  <span style={{ textTransform: "capitalize" }}>{a}</span>
                  <span style={{ fontWeight: 700 }}>{fighter[a]}</span>
                </div>
                <div style={{ height: 8, background: "#ddd", borderRadius: 4, overflow: "hidden" }}>
                  <div style={{ height: "100%", width: `${fighter[a]}%`, background: "#007bff", borderRadius: 4 }} />
                </div>
              </div>
            ))}
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 12, marginTop: 16 }}>
            {[
              { label: "HP", value: fighter.max_hp },
              { label: "Wins", value: fighter.wins },
              { label: "Losses", value: fighter.losses },
              { label: "Battles", value: fighter.battle_count },
            ].map((item) => (
              <div key={item.label} style={{ textAlign: "center", padding: 12, background: "#f8f9fa", borderRadius: 8 }}>
                <div style={{ fontSize: 22, fontWeight: 700 }}>{item.value}</div>
                <div style={{ fontSize: 12, color: "#888" }}>{item.label}</div>
              </div>
            ))}
          </div>

          {/* Recent battles */}
          {fighter.recent_battles.length > 0 && (
            <div style={{ marginTop: 24 }}>
              <h2>Recent Battles</h2>
              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
                <thead>
                  <tr style={{ borderBottom: "2px solid #333" }}>
                    <th style={{ textAlign: "left", padding: "6px 8px" }}>Opponent</th>
                    <th style={{ textAlign: "center", padding: "6px 8px" }}>Result</th>
                    <th style={{ textAlign: "center", padding: "6px 8px" }}>Reason</th>
                    <th style={{ textAlign: "center", padding: "6px 8px" }}>Duration</th>
                    <th style={{ textAlign: "center", padding: "6px 8px" }}>Rating</th>
                  </tr>
                </thead>
                <tbody>
                  {fighter.recent_battles.map((b) => {
                    const isA = b.fighter_a_id === fighter.id;
                    const opponent = isA ? b.fighter_b_name : b.fighter_a_name;
                    const won = b.winner_id === fighter.id;
                    const ratingChange = isA ? b.rating_change_a : -b.rating_change_a;
                    return (
                      <tr key={b.id} style={{ borderBottom: "1px solid #eee" }}>
                        <td style={{ padding: "6px 8px" }}>
                          <Link to={`/fighters/public/${isA ? b.fighter_b_id : b.fighter_a_id}`}>{opponent}</Link>
                        </td>
                        <td style={{ textAlign: "center", padding: "6px 8px", fontWeight: 700, color: won ? "#28a745" : b.winner_id === null ? "#666" : "#dc3545" }}>
                          {won ? "WIN" : b.winner_id === null ? "DRAW" : "LOSS"}
                        </td>
                        <td style={{ textAlign: "center", padding: "6px 8px", textTransform: "capitalize" }}>{b.ending_reason}</td>
                        <td style={{ textAlign: "center", padding: "6px 8px" }}>{b.duration.toFixed(1)}s</td>
                        <td style={{ textAlign: "center", padding: "6px 8px", color: ratingChange >= 0 ? "#28a745" : "#dc3545" }}>
                          {ratingChange >= 0 ? "+" : ""}{ratingChange}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Right: Challenge sidebar */}
        <div style={{ flex: 1, minWidth: 220 }}>
          <div style={{ padding: 16, border: "1px solid #ddd", borderRadius: 8, position: "sticky", top: 20 }}>
            <h3 style={{ marginTop: 0 }}>Challenge this Fighter</h3>
            {myFighters.length === 0 ? (
              <p style={{ fontSize: 13, color: "#666" }}>
                You need a <Link to="/fighters/new">published fighter</Link> to challenge.
              </p>
            ) : (
              <>
                <p style={{ fontSize: 13, color: "#666", marginBottom: 8 }}>Select your fighter:</p>
                {myFighters.map((f) => (
                  <label key={f.id} style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 6, cursor: "pointer", fontSize: 14 }}>
                    <input
                      type="radio"
                      name="attacker"
                      checked={selectedAttacker === f.id}
                      onChange={() => setSelectedAttacker(f.id)}
                    />
                    {f.name}
                  </label>
                ))}
                {error && <p style={{ color: "red", fontSize: 13 }}>{error}</p>}
                <button
                  onClick={handleChallenge}
                  disabled={!selectedAttacker || challenging}
                  style={{
                    width: "100%", marginTop: 10, padding: "10px 0",
                    background: "#28a745", color: "#fff", border: "none", borderRadius: 4,
                    fontWeight: 700, fontSize: 14, cursor: selectedAttacker && !challenging ? "pointer" : "not-allowed",
                    opacity: selectedAttacker && !challenging ? 1 : 0.5,
                  }}
                >
                  {challenging ? "Fighting..." : "Challenge!"}
                </button>
              </>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
