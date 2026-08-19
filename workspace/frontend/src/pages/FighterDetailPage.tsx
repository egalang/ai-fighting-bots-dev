import { FormEvent, useEffect, useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { apiFetch } from "../lib/api";

const ATTR_FIELDS = [
  "power",
  "speed",
  "stamina",
  "toughness",
  "accuracy",
  "agility",
] as const;

type AttrName = (typeof ATTR_FIELDS)[number];

interface Fighter {
  id: number;
  owner_id: number;
  name: string;
  description: string;
  status: string;
  power: number;
  speed: number;
  stamina: number;
  toughness: number;
  accuracy: number;
  agility: number;
  max_hp: number;
  rating: number;
  wins: number;
  losses: number;
}

interface ProgramAction {
  sequence: number;
  action_name: string;
}

interface ActionDef {
  id: number;
  name: string;
  category: string;
}

export default function FighterDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [fighter, setFighter] = useState<Fighter | null>(null);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [attrs, setAttrs] = useState<Record<AttrName, number>>({
    power: 1, speed: 1, stamina: 1, toughness: 1, accuracy: 1, agility: 1,
  });
  const [program, setProgram] = useState<ProgramAction[]>([]);
  const [availableActions, setAvailableActions] = useState<ActionDef[]>([]);
  const [error, setError] = useState("");
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    loadFighter();
    loadActions();
    loadProgram();
  }, [id]);

  async function loadFighter() {
    const resp = await apiFetch(`/fighters/${id}`);
    if (resp.status === 401) { navigate("/login"); return; }
    if (!resp.ok) { navigate("/dashboard"); return; }
    const data: Fighter = await resp.json();
    setFighter(data);
    setName(data.name);
    setDescription(data.description);
    setAttrs({
      power: data.power,
      speed: data.speed,
      stamina: data.stamina,
      toughness: data.toughness,
      accuracy: data.accuracy,
      agility: data.agility,
    });
  }

  async function loadActions() {
    const resp = await apiFetch("/fighters/actions/all");
    if (resp.ok) setAvailableActions(await resp.json());
  }

  async function loadProgram() {
    const resp = await apiFetch(`/fighters/${id}/program`);
    if (resp.ok) {
      const data = await resp.json();
      setProgram(data.actions);
    }
  }

  const total = Object.values(attrs).reduce((a: number, b: number) => a + b, 0);

  function setAttr(field: AttrName, value: number) {
    setAttrs((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSaveAttrs(e: FormEvent) {
    e.preventDefault();
    if (total !== 100) {
      setError(`Attributes must sum to 100 (currently ${total})`);
      return;
    }
    setError("");
    setSaving(true);
    try {
      const resp = await apiFetch(`/fighters/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ name, description, ...attrs }),
      });
      if (resp.ok) {
        setFighter(await resp.json());
      } else {
        const data = await resp.json();
        setError(data.detail || "Failed to save");
      }
    } finally {
      setSaving(false);
    }
  }

  async function handlePublish() {
    const endpoint = fighter?.status === "published" ? "unpublish" : "publish";
    const resp = await apiFetch(`/fighters/${id}/${endpoint}`, { method: "POST" });
    if (resp.ok) setFighter(await resp.json());
  }

  async function handleDelete() {
    if (!confirm("Delete this fighter permanently?")) return;
    const resp = await apiFetch(`/fighters/${id}`, { method: "DELETE" });
    if (resp.ok) navigate("/dashboard");
  }

  function addProgramAction(actionName: string) {
    const nextSeq = program.length > 0 ? Math.max(...program.map((a) => a.sequence)) + 1 : 0;
    setProgram([...program, { sequence: nextSeq, action_name: actionName }]);
  }

  function removeProgramAction(seq: number) {
    setProgram(program.filter((a) => a.sequence !== seq).map((a, i) => ({ ...a, sequence: i })));
  }

  async function saveProgram() {
    setError("");
    const resp = await apiFetch(`/fighters/${id}/program`, {
      method: "PUT",
      body: JSON.stringify({ actions: program, repeat: true }),
    });
    if (!resp.ok) {
      const data = await resp.json();
      setError(data.detail || "Failed to save program");
    }
  }

  if (!fighter) return <p style={{ padding: 40 }}>Loading...</p>;

  return (
    <div style={{ maxWidth: 600, margin: "40px auto", fontFamily: "system-ui" }}>
      <button onClick={() => navigate("/dashboard")} style={{ marginBottom: 16, cursor: "pointer" }}>
        &larr; Back
      </button>

      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1>{fighter.name}</h1>
        <span style={{
          padding: "4px 10px", borderRadius: 12, fontSize: 13, fontWeight: 600,
          background: fighter.status === "published" ? "#d4edda" : "#e2e3e5",
          color: fighter.status === "published" ? "#155724" : "#383d41",
        }}>
          {fighter.status}
        </span>
      </div>

      <p style={{ color: "#666", marginTop: -8 }}>
        HP: {fighter.max_hp} | Rating: {fighter.rating} | W: {fighter.wins} / L: {fighter.losses}
      </p>

      <form onSubmit={handleSaveAttrs}>
        <div style={{ marginBottom: 12 }}>
          <input
            type="text" value={name}
            onChange={(e) => setName(e.target.value)}
            required style={{ width: "100%", padding: 8, boxSizing: "border-box" }}
          />
        </div>
        <div style={{ marginBottom: 12 }}>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={2}
            style={{ width: "100%", padding: 8, boxSizing: "border-box" }}
          />
        </div>

        <p><strong>Points: {total} / 100</strong></p>
        {ATTR_FIELDS.map((field) => (
          <div key={field} style={{ display: "flex", alignItems: "center", marginBottom: 8 }}>
            <label style={{ width: 100, textTransform: "capitalize" }}>{field}</label>
            <input
              type="range" min={1} max={100} value={attrs[field]}
              onChange={(e) => setAttr(field, Number(e.target.value))}
              style={{ flex: 1, margin: "0 12px" }}
            />
            <input
              type="number" min={1} max={100} value={attrs[field]}
              onChange={(e) => setAttr(field, Number(e.target.value))}
              style={{ width: 60, padding: 4, textAlign: "center" }}
            />
          </div>
        ))}

        {error && <p style={{ color: "red" }}>{error}</p>}
        <button type="submit" disabled={saving} style={{ padding: "8px 20px", marginRight: 8 }}>
          {saving ? "Saving..." : "Save Changes"}
        </button>
      </form>

      <hr style={{ margin: "24px 0" }} />
      <h2>AI Program</h2>
      <div style={{ display: "flex", flexWrap: "wrap", gap: 6, marginBottom: 12 }}>
        {availableActions.map((a) => (
          <button key={a.name} onClick={() => addProgramAction(a.name)}
            style={{ padding: "4px 10px", fontSize: 13, cursor: "pointer" }}>
            + {a.name}
          </button>
        ))}
      </div>
      {program.length === 0 && <p style={{ color: "#999" }}>No actions programmed yet.</p>}
      <ol style={{ paddingLeft: 20 }}>
        {program.map((pa) => (
          <li key={pa.sequence} style={{ marginBottom: 4 }}>
            {pa.action_name}{" "}
            <button onClick={() => removeProgramAction(pa.sequence)}
              style={{ fontSize: 12, cursor: "pointer", color: "#c00" }}>
              remove
            </button>
          </li>
        ))}
      </ol>
      {program.length > 0 && (
        <button onClick={saveProgram} style={{ padding: "6px 16px", cursor: "pointer" }}>
          Save Program
        </button>
      )}

      <hr style={{ margin: "24px 0" }} />
      <div style={{ display: "flex", gap: 10 }}>
        <button onClick={handlePublish}
          style={{ padding: "8px 20px", cursor: "pointer",
            background: fighter.status === "published" ? "#ffc107" : "#28a745",
            color: "#fff", border: "none", borderRadius: 4 }}>
          {fighter.status === "published" ? "Unpublish" : "Publish"}
        </button>
        <button onClick={handleDelete}
          style={{ padding: "8px 20px", cursor: "pointer",
            background: "#dc3545", color: "#fff", border: "none", borderRadius: 4 }}>
          Delete
        </button>
      </div>
    </div>
  );
}
