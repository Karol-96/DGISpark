"use client";
import { useEffect, useState } from "react";
import { useApi } from "@/lib/use-api";

type Plan = { id: string; code: string; name: string; price_aud_cents: number; reels_per_month: number; banners_per_month: number };

export default function PlanSelect() {
  const { call } = useApi();
  const [plans, setPlans] = useState<Plan[]>([]);
  const [busy, setBusy] = useState<string | null>(null);

  useEffect(() => { call<Plan[]>("/api/billing/plans").then(setPlans); }, []);

  async function choose(code: string) {
    setBusy(code);
    const { url } = await call<{ url: string }>("/api/billing/checkout", { method: "POST", body: JSON.stringify({ plan_code: code }) });
    window.location.href = url;
  }

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <div className="text-sm text-black/50 mb-2">Step 3 of 4</div>
      <h1 className="font-display text-4xl mb-2">Pick a plan</h1>
      <p className="text-black/60 mb-10">Cancel any time. First 90 days require manual approval before each post.</p>
      <div className="grid md:grid-cols-2 gap-6">
        {plans.map((p) => (
          <div key={p.id} className="card">
            <div className="font-display text-2xl">{p.name}</div>
            <div className="mt-2 text-3xl font-display">${p.price_aud_cents / 100} <span className="text-base text-black/50">/ mo</span></div>
            <ul className="mt-4 space-y-1 text-sm">
              <li>· {p.reels_per_month} reels / month</li>
              {p.banners_per_month > 0 && <li>· {p.banners_per_month} banner ads</li>}
              <li>· AI captions + scheduling</li>
              <li>· Instagram + Facebook publishing</li>
            </ul>
            <button onClick={() => choose(p.code)} disabled={busy === p.code} className="btn-accent w-full mt-6">
              {busy === p.code ? "Loading…" : `Choose ${p.name}`}
            </button>
          </div>
        ))}
      </div>
    </main>
  );
}
