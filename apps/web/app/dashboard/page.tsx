"use client";
import { useEffect, useState } from "react";
import { useApi } from "@/lib/use-api";

export default function DashboardHome() {
  const { call } = useApi();
  const [requests, setRequests] = useState<any[]>([]);
  useEffect(() => { call<any[]>("/api/content/requests").then(setRequests).catch(() => {}); }, []);
  return (
    <div>
      <h1 className="font-display text-3xl mb-8">Welcome back.</h1>
      <div className="grid md:grid-cols-3 gap-4 mb-10">
        <div className="card"><div className="text-sm text-black/50">Awaiting your approval</div><div className="text-3xl font-display mt-2">{requests.filter((r) => r.status === "awaiting_approval").length}</div></div>
        <div className="card"><div className="text-sm text-black/50">In production</div><div className="text-3xl font-display mt-2">{requests.filter((r) => ["briefed", "editing", "qa"].includes(r.status)).length}</div></div>
        <div className="card"><div className="text-sm text-black/50">Scheduled (next 14d)</div><div className="text-3xl font-display mt-2">{requests.filter((r) => r.status === "scheduled").length}</div></div>
      </div>
      <div className="card">
        <div className="text-xs uppercase tracking-wider text-black/40 mb-3">Recent requests</div>
        <ul className="divide-y divide-black/5">
          {requests.slice(0, 8).map((r) => (
            <li key={r.id} className="py-3 flex justify-between text-sm">
              <span>{r.title}</span>
              <span className="text-black/50">{r.status}</span>
            </li>
          ))}
          {requests.length === 0 && <li className="py-6 text-black/50 text-sm">No requests yet. Create one to get started.</li>}
        </ul>
      </div>
    </div>
  );
}
