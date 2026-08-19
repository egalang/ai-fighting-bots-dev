import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { apiFetch } from "../lib/api";
import type { Fighter, PublishedFighterList } from "../lib/types";

const PAGE_SIZE = 12;
const ATTRS = ["power", "speed", "stamina", "toughness", "accuracy", "agility"] as const;

export default function FighterDiscoveryPage() {
  const navigate = useNavigate();
  const [data, setData] = useState<PublishedFighterList | null>(null);
  const [page, setPage] = useState(0);
  const [search, setSearch] = useState("");
  const [searchInput, setSearchInput] = useState("");

  useEffect(() => { load(); }, [page, search]);

  async function load() {
    const params = new URLSearchParams({ skip: String(page * PAGE_SIZE), limit: String(PAGE_SIZE) });
    if (search) params.set("search", search);
    const resp = await apiFetch(`/battles/published/list?${params}`);
    if (resp.status === 401) { navigate("/login"); return; }
    if (resp.ok) setData(await resp.json());
  }

  function handleSearch(e: React.FormEvent) {
    e.preventDefault();
    setPage(0);
    setSearch(searchInput);
  }

  const totalPages = data ? Math.ceil(data.total / PAGE_SIZE) : 0;

  return (
    <div style={{ maxWidth: 960, margin: "20px auto", fontFamily: "system-ui" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h1>Fighter Discovery</h1>
        <div>
          <Link to="/challenge" style={{ marginRight: 12 }}>Challenge</Link>
          <Link to="/dashboard">Dashboard</Link>
        </div>
      </div>

      <form onSubmit={handleSearch} style={{ display: "flex", gap: 8, marginBottom: 20 }}>
        <input
          value={searchInput}
          onChange={(e) => setSearchInput(e.target.value)}
          placeholder="Search by name..."
          style={{ flex: 1, padding: "8px 12px", border: "1px solid #ccc", borderRadius: 4, fontSize: 14 }}
        />
        <button type="submit" style={{ padding: "8px 16px", background: "#007bff", color: "#fff", border: "none", borderRadius: 4, cursor: "pointer", fontWeight: 600 }}>
          Search
        </button>
        {search && (
          <button type="button" onClick={() => { setSearchInput(""); setSearch(""); setPage(0); }}
            style={{ padding: "8px 16px", background: "#6c757d", color: "#fff", border: "none", borderRadius: 4, cursor: "pointer" }}>
            Clear
          </button>
        )}
      </form>

      {data && data.total === 0 && (
        <p style={{ color: "#999", textAlign: "center", padding: 40 }}>
          {search ? `No fighters matching "${search}"` : "No published fighters yet."}
        </p>
      )}

      {data && (
        <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fill, minmax(280px, 1fr))", gap: 16 }}>
          {data.fighters.map((f) => (
            <FighterCard key={f.id} fighter={f} />
          ))}
        </div>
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

function FighterCard({ fighter }: { fighter: Fighter }) {
  return (
    <Link to={`/fighters/public/${fighter.id}`} style={{ textDecoration: "none", color: "inherit" }}>
      <div style={{
        padding: 16, borderRadius: 8, border: "1px solid #ddd", background: "#fff",
        cursor: "pointer", transition: "border-color 0.15s, box-shadow 0.15s",
      }}
        onMouseEnter={(e) => { (e.currentTarget as HTMLDivElement).style.borderColor = "#007bff"; (e.currentTarget as HTMLDivElement).style.boxShadow = "0 2px 8px rgba(0,123,255,0.15)"; }}
        onMouseLeave={(e) => { (e.currentTarget as HTMLDivElement).style.borderColor = "#ddd"; (e.currentTarget as HTMLDivElement).style.boxShadow = "none"; }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 10 }}>
          <h3 style={{ margin: 0, fontSize: 16 }}>{fighter.name}</h3>
          <span style={{ fontSize: 13, color: "#666" }}>⭐ {fighter.rating}</span>
        </div>
        {fighter.description && (
          <p style={{ margin: "0 0 10px", fontSize: 13, color: "#666", lineHeight: 1.4 }}>
            {fighter.description.length > 80 ? fighter.description.slice(0, 80) + "..." : fighter.description}
          </p>
        )}
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "4px 12px", fontSize: 12 }}>
          {ATTRS.map((a) => (
            <div key={a} style={{ display: "flex", justifyContent: "space-between" }}>
              <span style={{ color: "#888", textTransform: "capitalize" }}>{a}</span>
              <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
                <div style={{ width: 40, height: 4, background: "#eee", borderRadius: 2 }}>
                  <div style={{ width: `${(fighter[a] / 100) * 100}%`, height: "100%", background: "#007bff", borderRadius: 2 }} />
                </div>
                <span style={{ fontWeight: 600, minWidth: 20, textAlign: "right" }}>{fighter[a]}</span>
              </div>
            </div>
          ))}
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", marginTop: 10, fontSize: 13, color: "#666" }}>
          <span>HP: {fighter.max_hp}</span>
          <span>{fighter.wins}W / {fighter.losses}L</span>
        </div>
      </div>
    </Link>
  );
}

function pageBtn(disabled: boolean): React.CSSProperties {
  return {
    padding: "6px 14px", border: "1px solid #ccc", borderRadius: 4,
    background: disabled ? "#f5f5f5" : "#fff",
    cursor: disabled ? "not-allowed" : "pointer",
    fontSize: 13, opacity: disabled ? 0.5 : 1,
  };
}
