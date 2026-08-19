import { useEffect, useRef, useState } from "react";
import { Link, useParams, useNavigate } from "react-router-dom";
import { apiFetch } from "../lib/api";
import type { BattleDetail, BattleEvent } from "../lib/types";
import BattleReplayCanvas from "../components/BattleReplayCanvas";

const SPEED_OPTIONS = [0.5, 1, 2, 4];

export default function BattleViewPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [battle, setBattle] = useState<BattleDetail | null>(null);
  const [loading, setLoading] = useState(true);

  const [playing, setPlaying] = useState(false);
  const [speed, setSpeed] = useState(1);
  const [eventIndex, setEventIndex] = useState(-1);
  const [expandedEvent, setExpandedEvent] = useState<number | null>(null);
  const timerRef = useRef<number | null>(null);

  useEffect(() => { loadBattle(); }, [id]);

  async function loadBattle() {
    const resp = await apiFetch(`/battles/${id}`);
    if (resp.status === 401) { navigate("/login"); return; }
    if (!resp.ok) { navigate("/dashboard"); return; }
    setBattle(await resp.json());
    setLoading(false);
  }

  useEffect(() => {
    if (!playing || !battle) return;
    if (eventIndex >= battle.events.length - 1) { setPlaying(false); return; }

    const cur = battle.events[Math.max(0, eventIndex)];
    const nxt = battle.events[eventIndex + 1];
    if (!cur || !nxt) { setPlaying(false); return; }

    const delay = ((nxt.timestamp - cur.timestamp) / speed) * 1000;
    timerRef.current = window.setTimeout(() => setEventIndex((i) => i + 1), Math.max(30, Math.min(800, delay)));
    return () => { if (timerRef.current) clearTimeout(timerRef.current); };
  }, [playing, eventIndex, speed, battle]);

  function handlePlay() {
    if (eventIndex >= (battle?.events.length ?? 0) - 1) setEventIndex(-1);
    setPlaying(true);
  }

  if (loading) return <p style={{ padding: 40 }}>Loading battle...</p>;
  if (!battle) return null;

  const events = battle.events;
  const visibleEvents = events.slice(0, eventIndex + 1);

  const firstA = events.find((e) => e.fighter_id === String(battle.fighter_a_id));
  const firstB = events.find((e) => e.fighter_id === String(battle.fighter_b_id));
  const initHpA = firstA?.hp_before ?? 100;
  const initHpB = firstB?.hp_before ?? 100;
  const initStaminaA = firstA?.stamina_before ?? 25;
  const initStaminaB = firstB?.stamina_before ?? 25;

  const isFinished = eventIndex >= events.length - 1 && !playing;
  const progress = events.length > 0 ? ((eventIndex + 1) / events.length) * 100 : 0;

  function resultColor(result: string) {
    switch (result) {
      case "hit": return "#28a745";
      case "miss": return "#999";
      case "blocked": return "#ffc107";
      case "dodged": return "#17a2b8";
      case "recover": return "#6f42c1";
      case "forced_recovery": return "#dc3545";
      default: return "#333";
    }
  }

  return (
    <div style={{ maxWidth: 900, margin: "20px auto", fontFamily: "system-ui" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <Link to="/challenge">&larr; Back</Link>
        <h1 style={{ margin: 0 }}>Battle #{battle.id}</h1>
        <span style={{ fontSize: 13, color: "#666" }}>Seed: {battle.seed}</span>
      </div>

      {isFinished && (
        <div style={{
          textAlign: "center", padding: 16, margin: "16px 0",
          background: "#f0f0f0", borderRadius: 8, fontSize: 18, fontWeight: 700,
        }}>
          {battle.winner_name
            ? <>Winner: {battle.winner_name} ({battle.ending_reason.toUpperCase()})</>
            : <>Draw ({battle.ending_reason.toUpperCase()})</>}
        </div>
      )}

      <BattleReplayCanvas battle={battle} eventIndex={eventIndex} speed={speed} />

      {/* Controls */}
      <div style={{
        display: "flex", alignItems: "center", gap: 10, padding: "10px 16px",
        background: "#f8f9fa", borderRadius: 8, marginBottom: 16,
      }}>
        <button onClick={() => { setPlaying(false); setEventIndex(-1); }} style={ctrlBtn} title="Restart">{"<<"}</button>
        <button onClick={() => { setPlaying(false); setEventIndex((i) => Math.max(-1, i - 1)); }} style={ctrlBtn} title="Step back">{"<"}</button>
        {playing ? (
          <button onClick={() => setPlaying(false)} style={ctrlBtn}>Pause</button>
        ) : (
          <button onClick={handlePlay} style={ctrlBtn}>{eventIndex >= events.length - 1 ? "Replay" : "Play"}</button>
        )}
        <button onClick={() => { setPlaying(false); setEventIndex((i) => Math.min(events.length - 1, i + 1)); }} style={ctrlBtn} title="Step forward">{">"}</button>
        {/* Seekable progress bar */}
        <div
          style={{ flex: 1, height: 10, background: "#ddd", borderRadius: 5, overflow: "hidden", cursor: "pointer", position: "relative" }}
          onClick={(e) => {
            const rect = e.currentTarget.getBoundingClientRect();
            const pct = (e.clientX - rect.left) / rect.width;
            const idx = Math.round(pct * (events.length - 1));
            setPlaying(false);
            setEventIndex(Math.max(-1, Math.min(events.length - 1, idx)));
          }}
        >
          <div style={{ width: `${progress}%`, height: "100%", background: "#007bff", transition: playing ? "width 0.05s linear" : "none" }} />
          {/* Event markers */}
          {events.map((evt, i) => {
            const x = (i / Math.max(1, events.length - 1)) * 100;
            const isHit = evt.result === "hit";
            const isKO = i === events.length - 1 && (battle.ending_reason === "ko");
            return (
              <div key={i} style={{
                position: "absolute", left: `${x}%`, top: 0, width: 2, height: "100%",
                background: isKO ? "#dc3545" : isHit ? "#28a745" : "transparent",
                opacity: 0.5,
              }} />
            );
          })}
          {/* Current position indicator */}
          {eventIndex >= 0 && (
            <div style={{
              position: "absolute", left: `${progress}%`, top: -3,
              width: 8, height: 16, background: "#007bff", borderRadius: 4,
              transform: "translateX(-50%)", border: "1px solid #fff",
            }} />
          )}
        </div>
        <span style={{ fontSize: 13, color: "#666", minWidth: 80, textAlign: "right" }}>
          {Math.min(eventIndex + 1, events.length)} / {events.length}
        </span>
        <select value={speed} onChange={(e) => setSpeed(Number(e.target.value))} style={{ padding: "4px 8px", fontSize: 13 }}>
          {SPEED_OPTIONS.map((s) => <option key={s} value={s}>{s}x</option>)}
        </select>
      </div>

      {/* Event Feed */}
      <h2>Event Timeline</h2>
      <div style={{ maxHeight: 400, overflowY: "auto", border: "1px solid #ddd", borderRadius: 8 }}>
        {visibleEvents.length === 0 && (
          <p style={{ padding: 20, color: "#999", textAlign: "center" }}>Press Play to start the battle</p>
        )}
        {visibleEvents.map((evt, idx) => {
          const isActive = idx === eventIndex;
          const isA = evt.fighter_id === String(battle.fighter_a_id);
          const expanded = expandedEvent === idx;
          return (
            <div
              key={evt.sequence}
              onClick={(e) => {
                // Ctrl+click or middle click to seek; normal click to expand
                if (e.ctrlKey || e.metaKey) {
                  e.preventDefault();
                  setPlaying(false);
                  setEventIndex(idx);
                  return;
                }
                setExpandedEvent(expanded ? null : idx);
              }}
              onDoubleClick={() => { setPlaying(false); setEventIndex(idx); }}
              style={{
                padding: "8px 14px", borderBottom: "1px solid #eee",
                background: isActive ? "#e7f1ff" : expanded ? "#f8f9fa" : "#fff",
                cursor: "pointer", transition: "background 0.15s",
                borderLeft: isActive ? "3px solid #007bff" : "3px solid transparent",
              }}
            >
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                <span style={{ fontSize: 13, color: "#666", minWidth: 50 }}>{evt.timestamp.toFixed(2)}s</span>
                <span style={{ fontSize: 13, fontWeight: 600, minWidth: 20, textAlign: "center", color: isA ? "#007bff" : "#dc3545" }}>
                  {isA ? "A" : "B"}
                </span>
                <span style={{ fontSize: 14, fontWeight: 600, flex: 1, marginLeft: 8, textTransform: "capitalize" }}>
                  {evt.actual_action.replace("_", " ")}
                </span>
                <span style={{
                  fontSize: 12, padding: "2px 8px", borderRadius: 10,
                  background: resultColor(evt.result), color: "#fff", fontWeight: 600,
                }}>
                  {evt.result.toUpperCase()}
                </span>
              </div>
              {expanded && (
                <div style={{ marginTop: 8, fontSize: 13, color: "#555", lineHeight: 1.6 }}>
                  <div>HP: {evt.hp_before.toFixed(1)} → {evt.hp_after.toFixed(1)}</div>
                  <div>Stamina: {evt.stamina_before} → {evt.stamina_after}</div>
                  {evt.final_damage > 0 && (
                    <div>
                      Damage: {evt.base_damage.toFixed(1)} × {evt.power_modifier.toFixed(2)} (power) ×{" "}
                      {evt.toughness_modifier.toFixed(2)} (toughness) = {evt.final_damage.toFixed(2)}
                    </div>
                  )}
                  {evt.reason && <div>Reason: {evt.reason}</div>}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {isFinished && (
        <PostFightReport
          battle={battle}
          events={events}
          initHpA={initHpA} initHpB={initHpB}
          initStaminaA={initStaminaA} initStaminaB={initStaminaB}
        />
      )}
    </div>
  );
}

const ctrlBtn: React.CSSProperties = {
  padding: "6px 14px", border: "1px solid #ccc", borderRadius: 4,
  background: "#fff", cursor: "pointer", fontSize: 13, fontWeight: 600,
};

// ── Post-Fight Report ─────────────────────────────────────────────

interface FightStats {
  damageDealt: number;
  damageTaken: number;
  attacksAttempted: number;
  attacksLanded: number;
  attacksMissed: number;
  blocks: number;
  dodges: number;
  recoveries: number;
  forcedRecoveries: number;
  actionsByType: Record<string, { attempted: number; landed: number }>;
}

function computeStats(events: BattleEvent[], fighterId: string): FightStats {
  const stats: FightStats = {
    damageDealt: 0, damageTaken: 0,
    attacksAttempted: 0, attacksLanded: 0, attacksMissed: 0,
    blocks: 0, dodges: 0, recoveries: 0, forcedRecoveries: 0,
    actionsByType: {},
  };

  for (const evt of events) {
    const isOwn = evt.fighter_id === fighterId;
    const actionName = evt.actual_action;

    if (!stats.actionsByType[actionName]) {
      stats.actionsByType[actionName] = { attempted: 0, landed: 0 };
    }
    stats.actionsByType[actionName].attempted++;

    if (isOwn) {
      if (evt.result === "hit") { stats.attacksLanded++; stats.damageDealt += evt.final_damage; stats.actionsByType[actionName].landed++; }
      else if (evt.result === "miss") { stats.attacksMissed++; }
      else if (evt.result === "blocked") { stats.attacksLanded++; stats.actionsByType[actionName].landed++; }
      else if (evt.result === "dodged") { stats.attacksLanded++; stats.actionsByType[actionName].landed++; }
      if (["jab", "cross", "hook", "uppercut", "low_kick", "high_kick"].includes(actionName)) { stats.attacksAttempted++; }
      if (evt.result === "blocked") { stats.blocks++; }
      if (evt.result === "dodged") { stats.dodges++; }
      if (evt.result === "recover") { stats.recoveries++; }
      if (evt.result === "forced_recovery") { stats.forcedRecoveries++; }
    } else {
      if (evt.result === "hit") { stats.damageTaken += evt.final_damage; }
    }
  }
  return stats;
}

function buildGraphData(events: BattleEvent[], fighterId: string, initVal: number) {
  const points: { t: number; v: number }[] = [{ t: 0, v: initVal }];
  let cur = initVal;
  for (const evt of events) {
    if (evt.fighter_id === fighterId) {
      cur = evt.result === "recover" || evt.result === "forced_recovery" ? evt.stamina_after : evt.hp_after;
      if (evt.fighter_id === fighterId) cur = evt.hp_after;
    }
    points.push({ t: evt.timestamp, v: cur });
  }
  return points;
}

function buildStaminaData(events: BattleEvent[], fighterId: string, initVal: number) {
  const points: { t: number; v: number }[] = [{ t: 0, v: initVal }];
  for (const evt of events) {
    if (evt.fighter_id === fighterId) {
      points.push({ t: evt.timestamp, v: evt.stamina_after });
    }
  }
  return points;
}

function Graph({ dataA, dataB, maxA, maxB, label, colorA, colorB }: {
  dataA: { t: number; v: number }[];
  dataB: { t: number; v: number }[];
  maxA: number; maxB: number;
  label: string;
  colorA: string; colorB: string;
}) {
  const W = 420, H = 120, PAD = 30;
  const allT = [...dataA.map((p) => p.t), ...dataB.map((p) => p.t)];
  const tMax = Math.max(0.1, ...allT);
  const vMax = Math.max(maxA, maxB, 1);

  function toXY(p: { t: number; v: number }) {
    return `${PAD + (p.t / tMax) * (W - PAD - 10)},${H - PAD - (p.v / vMax) * (H - PAD * 2)}`;
  }

  const pathA = dataA.map((p) => toXY(p)).join(" ");
  const pathB = dataB.map((p) => toXY(p)).join(" ");

  return (
    <div style={{ background: "#fff", border: "1px solid #ddd", borderRadius: 8, padding: 12 }}>
      <div style={{ fontSize: 13, fontWeight: 600, marginBottom: 4 }}>{label}</div>
      <svg viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", height: 120 }}>
        {/* Grid lines */}
        {[0, 0.25, 0.5, 0.75, 1].map((frac) => (
          <g key={frac}>
            <line x1={PAD} y1={H - PAD - frac * (H - PAD * 2)} x2={W - 10} y2={H - PAD - frac * (H - PAD * 2)}
              stroke="#eee" strokeWidth={1} />
            <text x={PAD - 4} y={H - PAD - frac * (H - PAD * 2) + 3}
              textAnchor="end" fontSize={9} fill="#999">
              {Math.round(frac * vMax)}
            </text>
          </g>
        ))}
        {/* Time axis */}
        <line x1={PAD} y1={H - PAD} x2={W - 10} y2={H - PAD} stroke="#ccc" strokeWidth={1} />
        <text x={W / 2} y={H - 4} textAnchor="middle" fontSize={9} fill="#999">Time (s)</text>
        {/* Lines */}
        <polyline points={pathA} fill="none" stroke={colorA} strokeWidth={2} />
        <polyline points={pathB} fill="none" stroke={colorB} strokeWidth={2} />
        {/* End dots */}
        {dataA.length > 0 && (
          <circle cx={toXY(dataA[dataA.length - 1]!).split(",")[0]} cy={toXY(dataA[dataA.length - 1]!).split(",")[1]}
            r={3} fill={colorA} />
        )}
        {dataB.length > 0 && (
          <circle cx={toXY(dataB[dataB.length - 1]!).split(",")[0]} cy={toXY(dataB[dataB.length - 1]!).split(",")[1]}
            r={3} fill={colorB} />
        )}
      </svg>
      <div style={{ display: "flex", gap: 16, fontSize: 12, marginTop: 4 }}>
        <span><span style={{ color: colorA }}>■</span> A</span>
        <span><span style={{ color: colorB }}>■</span> B</span>
      </div>
    </div>
  );
}

function PostFightReport({ battle, events, initHpA, initHpB, initStaminaA, initStaminaB }: {
  battle: BattleDetail;
  events: BattleEvent[];
  initHpA: number; initHpB: number;
  initStaminaA: number; initStaminaB: number;
}) {
  const idA = String(battle.fighter_a_id);
  const idB = String(battle.fighter_b_id);
  const statsA = computeStats(events, idA);
  const statsB = computeStats(events, idB);

  const hpDataA = buildGraphData(events, idA, initHpA);
  const hpDataB = buildGraphData(events, idB, initHpB);
  const stDataA = buildStaminaData(events, idA, initStaminaA);
  const stDataB = buildStaminaData(events, idB, initStaminaB);

  const allActions = Object.keys({ ...statsA.actionsByType, ...statsB.actionsByType }).sort();

  // Compute min HP/stamina
  let minHpA = initHpA, minHpB = initHpB, minStA = initStaminaA, minStB = initStaminaB;
  for (const evt of events) {
    if (evt.fighter_id === idA) { minHpA = Math.min(minHpA, evt.hp_after); minStA = Math.min(minStA, evt.stamina_after); }
    if (evt.fighter_id === idB) { minHpB = Math.min(minHpB, evt.hp_after); minStB = Math.min(minStB, evt.stamina_after); }
  }

  const totalStaminaSpentA = statsA.attacksAttempted + statsA.blocks + statsA.dodges;
  const totalStaminaSpentB = statsB.attacksAttempted + statsB.blocks + statsB.dodges;

  const statRow = (label: string, a: number | string, b: number | string) => (
    <tr style={{ borderBottom: "1px solid #f0f0f0" }}>
      <td style={statLabel}>{label}</td>
      <td style={statVal}>{typeof a === "number" ? (a % 1 === 0 ? a : a.toFixed(1)) : a}</td>
      <td style={statVal}>{typeof b === "number" ? (b % 1 === 0 ? b : b.toFixed(1)) : b}</td>
    </tr>
  );

  return (
    <div style={{ marginTop: 24 }}>
      <hr />
      <h2>Post-Fight Report</h2>

      {/* Fighter Comparison */}
      <div style={{ marginBottom: 20 }}>
        <h3>Fighter Comparison</h3>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #333" }}>
              <th style={{ textAlign: "left", padding: "6px 8px" }}></th>
              <th style={{ textAlign: "center", padding: "6px 8px" }}>{battle.fighter_a_name}</th>
              <th style={{ textAlign: "center", padding: "6px 8px" }}>{battle.fighter_b_name}</th>
            </tr>
          </thead>
          <tbody>
            {statRow("Result", battle.winner_id === battle.fighter_a_id ? "WIN" : battle.winner_id === battle.fighter_b_id ? "LOSS" : "DRAW",
              battle.winner_id === battle.fighter_b_id ? "WIN" : battle.winner_id === battle.fighter_a_id ? "LOSS" : "DRAW")}
            {statRow("Final HP", `${battle.final_hp_a.toFixed(1)} / ${initHpA}`, `${battle.final_hp_b.toFixed(1)} / ${initHpB}`)}
            {statRow("Final Stamina", `${battle.final_stamina_a} / ${initStaminaA}`, `${battle.final_stamina_b} / ${initStaminaB}`)}
            {statRow("Min HP", minHpA.toFixed(1), minHpB.toFixed(1))}
            {statRow("Min Stamina", minStA, minStB)}
            {statRow("Duration", `${battle.duration.toFixed(1)}s`, `${battle.duration.toFixed(1)}s`)}
            {statRow("Rating", `${battle.rating_change_a >= 0 ? "+" : ""}${battle.rating_change_a}`,
              `${-battle.rating_change_a >= 0 ? "+" : ""}${-battle.rating_change_a}`)}
          </tbody>
        </table>
      </div>

      {/* Fight Statistics */}
      <div style={{ marginBottom: 20 }}>
        <h3>Fight Statistics</h3>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #333" }}>
              <th style={{ textAlign: "left", padding: "6px 8px" }}></th>
              <th style={{ textAlign: "center", padding: "6px 8px" }}>{battle.fighter_a_name}</th>
              <th style={{ textAlign: "center", padding: "6px 8px" }}>{battle.fighter_b_name}</th>
            </tr>
          </thead>
          <tbody>
            {statRow("Damage Dealt", statsA.damageDealt, statsB.damageDealt)}
            {statRow("Damage Taken", statsA.damageTaken, statsB.damageTaken)}
            {statRow("Attacks Attempted", statsA.attacksAttempted, statsB.attacksAttempted)}
            {statRow("Attacks Landed", statsA.attacksLanded, statsB.attacksLanded)}
            {statRow("Attacks Missed", statsA.attacksMissed, statsB.attacksMissed)}
            {statRow("Blocks", statsA.blocks, statsB.blocks)}
            {statRow("Dodges", statsA.dodges, statsB.dodges)}
            {statRow("Recoveries", statsA.recoveries, statsB.recoveries)}
            {statRow("Forced Recoveries", statsA.forcedRecoveries, statsB.forcedRecoveries)}
          </tbody>
        </table>
      </div>

      {/* AI Performance */}
      <div style={{ marginBottom: 20 }}>
        <h3>AI Performance</h3>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14 }}>
          <thead>
            <tr style={{ borderBottom: "2px solid #333" }}>
              <th style={{ textAlign: "left", padding: "6px 8px" }}>Action</th>
              <th style={{ textAlign: "center", padding: "6px 8px" }}>{battle.fighter_a_name} (attempted / landed)</th>
              <th style={{ textAlign: "center", padding: "6px 8px" }}>{battle.fighter_b_name} (attempted / landed)</th>
            </tr>
          </thead>
          <tbody>
            {allActions.map((action) => {
              const a = statsA.actionsByType[action];
              const b = statsB.actionsByType[action];
              return (
                <tr key={action} style={{ borderBottom: "1px solid #f0f0f0" }}>
                  <td style={{ ...statLabel, textTransform: "capitalize" }}>{action.replace("_", " ")}</td>
                  <td style={statVal}>{a ? `${a.attempted} / ${a.landed}` : "—"}</td>
                  <td style={statVal}>{b ? `${b.attempted} / ${b.landed}` : "—"}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
        <div style={{ marginTop: 8, fontSize: 13, color: "#666" }}>
          <div>Stamina efficiency — {battle.fighter_a_name}: {statsA.damageDealt > 0 ? (statsA.damageDealt / Math.max(1, totalStaminaSpentA)).toFixed(2) : "0"} dmg/stamina | {battle.fighter_b_name}: {statsB.damageDealt > 0 ? (statsB.damageDealt / Math.max(1, totalStaminaSpentB)).toFixed(2) : "0"} dmg/stamina</div>
        </div>
      </div>

      {/* Graphs */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16, marginBottom: 20 }}>
        <Graph dataA={hpDataA} dataB={hpDataB} maxA={initHpA} maxB={initHpB}
          label="HP Over Time" colorA="#007bff" colorB="#dc3545" />
        <Graph dataA={stDataA} dataB={stDataB} maxA={initStaminaA} maxB={initStaminaB}
          label="Stamina Over Time" colorA="#007bff" colorB="#dc3545" />
      </div>
    </div>
  );
}

const statLabel: React.CSSProperties = { textAlign: "left", padding: "6px 8px", fontWeight: 500 };
const statVal: React.CSSProperties = { textAlign: "center", padding: "6px 8px" };
