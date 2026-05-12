"use client";
import { useEffect, useState } from "react";
import { useApi } from "@/lib/use-api";

export default function Approvals() {
  const { call } = useApi();
  const [list, setList] = useState<any[]>([]);
  useEffect(() => {
    call<any[]>("/api/content/requests").then((rs) => setList(rs.filter((r) => r.status === "awaiting_approval")));
  }, []);
  return (
    <div>
      <h1 className="font-display text-3xl mb-8">Awaiting your approval</h1>
      {list.length === 0 && <div className="card text-black/50">All caught up. Nothing waiting on you.</div>}
      <ul className="space-y-3">
        {list.map((r) => (
          <li key={r.id} className="card">
            <div className="flex justify-between items-center">
              <div className="font-medium">{r.title}</div>
              <div className="flex gap-2">
                <button className="btn-ghost text-sm">Request revision</button>
                <button className="btn-primary text-sm">Approve</button>
              </div>
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}
