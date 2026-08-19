import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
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

export default function CreateFighterPage() {
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [attrs, setAttrs] = useState<Record<AttrName, number>>({
    power: 25,
    speed: 25,
    stamina: 25,
    toughness: 15,
    accuracy: 5,
    agility: 5,
  });
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const total = Object.values(attrs).reduce((a, b) => a + b, 0);
  const remaining = 100 - total;

  function setAttr(field: AttrName, value: number) {
    setAttrs((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (total !== 100) {
      setError(`Attributes must sum to 100 (currently ${total})`);
      return;
    }
    setError("");
    try {
      const resp = await apiFetch("/fighters", {
        method: "POST",
        body: JSON.stringify({ name, description, ...attrs }),
      });
      if (!resp.ok) {
        const data = await resp.json();
        throw new Error(data.detail || "Failed");
      }
      const fighter = await resp.json();
      navigate(`/fighters/${fighter.id}`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create fighter");
    }
  }

  return (
    <div style={{ maxWidth: 500, margin: "40px auto", fontFamily: "system-ui" }}>
      <h1>Create Fighter</h1>
      <form onSubmit={handleSubmit}>
        <div style={{ marginBottom: 12 }}>
          <input
            type="text"
            placeholder="Fighter Name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
            style={{ width: "100%", padding: 8 }}
          />
        </div>
        <div style={{ marginBottom: 12 }}>
          <textarea
            placeholder="Description (optional)"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            rows={2}
            style={{ width: "100%", padding: 8 }}
          />
        </div>
        <div style={{ marginBottom: 12 }}>
          <p>
            <strong>Points remaining: {remaining}</strong>
          </p>
        </div>
        {ATTR_FIELDS.map((field) => (
          <div
            key={field}
            style={{ display: "flex", alignItems: "center", marginBottom: 8 }}
          >
            <label style={{ width: 100, textTransform: "capitalize" }}>
              {field}
            </label>
            <input
              type="range"
              min={1}
              max={100}
              value={attrs[field]}
              onChange={(e) => setAttr(field, Number(e.target.value))}
              style={{ flex: 1, margin: "0 12px" }}
            />
            <input
              type="number"
              min={1}
              max={100}
              value={attrs[field]}
              onChange={(e) => setAttr(field, Number(e.target.value))}
              style={{ width: 60, padding: 4, textAlign: "center" }}
            />
          </div>
        ))}
        {error && <p style={{ color: "red" }}>{error}</p>}
        <div style={{ marginTop: 16 }}>
          <button type="submit" style={{ padding: "8px 24px" }}>
            Create Fighter
          </button>
        </div>
      </form>
    </div>
  );
}
