"use client";
import { useEffect, useState } from "react";
import { useApi } from "@/lib/use-api";

export default function Requests() {
  const { call } = useApi();
  const [list, setList] = useState<any[]>([]);
  const [title, setTitle] = useState("");
  const [objective, setObjective] = useState("");

  async function load() { setList(await call("/api/content/requests")); }
  useEffect(() => { load(); }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault();
    await call("/api/content/requests", { method: "POST", body: JSON.stringify({ title, objective, target_platforms: ["instagram", "facebook"] }) });
    setTitle(""); setObjective("");
    load();
  }

  return (
    <div>
      <h1 className="font-display text-3xl mb-8">Requests</h1>
      <form onSubmit={create} className="card mb-8 space-y-3">
        <input required value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Title (e.g. 'Launch our new winter menu')" className="w-full p-3 rounded-lg border border-black/10" />
        <textarea value={objective} onChange={(e) => setObjective(e.target.value)} placeholder="What's the goal? Who's it for?" className="w-full p-3 rounded-lg border border-black/10" rows={3} />
        <button className="btn-accent">Generate brief with AI</button>
      </form>
      <ul className="space-y-2">
        {list.map((r) => (
          <li key={r.id} className="card flex justify-between items-center">
            <div>
              <div className="font-medium">{r.title}</div>
              <div className="text-xs text-black/40 mt-1">{new Date(r.created_at).toLocaleString()}</div>
            </div>
            <span className="chip text-xs">{r.status}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
