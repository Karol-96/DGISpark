"use client";
import { useEffect, useState } from "react";
import { useApi } from "@/lib/use-api";

export default function Admin() {
  const { call } = useApi();
  const [clients, setClients] = useState<any[]>([]);
  const [qa, setQa] = useState<any[]>([]);
  const [runs, setRuns] = useState<any[]>([]);

  useEffect(() => {
    Promise.all([
      call<any[]>("/api/admin/clients"),
      call<any[]>("/api/admin/qa-queue"),
      call<any[]>("/api/admin/agent-runs"),
    ]).then(([c, q, r]) => { setClients(c); setQa(q); setRuns(r); }).catch(() => {});
  }, []);

  return (
    <main className="mx-auto max-w-6xl px-6 py-12">
      <h1 className="font-display text-3xl mb-8">Ops</h1>
      <div className="grid md:grid-cols-2 gap-6 mb-8">
        <Section title="Clients">
          <table className="w-full text-sm">
            <thead className="text-left text-black/40 text-xs uppercase tracking-wider"><tr><th>Name</th><th>State</th><th>Plan</th><th>Pending</th></tr></thead>
            <tbody>
              {clients.map((c) => (
                <tr key={c.id} className="border-t border-black/5">
                  <td className="py-2">{c.name}</td><td>{c.onboarding_state}</td><td>{c.plan || "-"}</td><td>{c.pending_approvals}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Section>
        <Section title="QA queue">
          <ul className="text-sm">{qa.map((q) => <li key={q.id} className="py-1 border-t border-black/5">{q.title}</li>)}</ul>
        </Section>
      </div>
      <Section title="Recent agent runs">
        <table className="w-full text-xs">
          <thead className="text-left text-black/40 uppercase tracking-wider"><tr><th>When</th><th>Agent</th><th>Status</th><th>Dur</th><th>Error</th></tr></thead>
          <tbody>
            {runs.map((r) => (
              <tr key={r.id} className="border-t border-black/5">
                <td className="py-1.5">{new Date(r.created_at).toLocaleString()}</td>
                <td>{r.agent}</td><td>{r.status}</td><td>{r.duration_ms}ms</td>
                <td className="text-red-600 truncate max-w-xs">{r.error}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </Section>
    </main>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="card">
      <div className="text-xs uppercase tracking-wider text-black/40 mb-3">{title}</div>
      {children}
    </div>
  );
}
