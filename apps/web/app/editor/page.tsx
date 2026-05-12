"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { useApi } from "@/lib/use-api";

export default function EditorQueue() {
  const { call } = useApi();
  const [jobs, setJobs] = useState<any[]>([]);
  useEffect(() => { call<any[]>("/api/editor/queue").then(setJobs).catch(() => {}); }, []);
  return (
    <main className="mx-auto max-w-4xl px-6 py-12">
      <h1 className="font-display text-3xl mb-8">Editor queue</h1>
      <ul className="space-y-2">
        {jobs.map((j) => (
          <li key={j.id} className="card flex justify-between items-center">
            <div>
              <div className="font-medium">{j.title}</div>
              <div className="text-xs text-black/40 mt-1">Status: {j.status} · Due: {j.due_at || "no SLA"}</div>
            </div>
            <Link href={`/editor/jobs/${j.id}`} className="btn-primary text-sm">Open</Link>
          </li>
        ))}
        {jobs.length === 0 && <li className="card text-black/50">No jobs available right now.</li>}
      </ul>
    </main>
  );
}
