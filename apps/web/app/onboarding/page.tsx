"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { useApi } from "@/lib/use-api";

const INDUSTRIES = ["restaurant", "cafe", "real_estate", "gym", "retail", "other"];

export default function OnboardingStart() {
  const router = useRouter();
  const { call } = useApi();
  const [form, setForm] = useState({ business_name: "", website_url: "", industry: "", city: "" });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      await call("/api/onboarding/start", { method: "POST", body: JSON.stringify(form) });
      router.push("/onboarding/profile");
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto max-w-lg px-6 py-16">
      <div className="text-sm text-black/50 mb-2">Step 1 of 4</div>
      <h1 className="font-display text-4xl mb-2">Tell us about your business</h1>
      <p className="text-black/60 mb-8">We'll read your site and generate a brand profile in about 60 seconds.</p>

      <form onSubmit={submit} className="space-y-5">
        <Field label="Business name">
          <input required value={form.business_name} onChange={(e) => setForm({ ...form, business_name: e.target.value })} className="input" />
        </Field>
        <Field label="Website URL" hint="We'll scrape your homepage and key pages.">
          <input type="url" placeholder="https://" value={form.website_url} onChange={(e) => setForm({ ...form, website_url: e.target.value })} className="input" />
        </Field>
        <Field label="Industry">
          <select required value={form.industry} onChange={(e) => setForm({ ...form, industry: e.target.value })} className="input">
            <option value="">Select…</option>
            {INDUSTRIES.map((i) => <option key={i} value={i}>{i.replace("_", " ")}</option>)}
          </select>
        </Field>
        <Field label="City (Australia)">
          <input required value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} className="input" />
        </Field>
        {error && <div className="text-red-600 text-sm">{error}</div>}
        <button disabled={loading} type="submit" className="btn-accent w-full">
          {loading ? "Submitting…" : "Generate my brand profile"}
        </button>
      </form>

      <style jsx>{`
        .input {
          width: 100%; padding: 0.75rem 1rem; border-radius: 0.75rem;
          border: 1px solid rgba(0,0,0,0.12); background: white; outline: none;
        }
        .input:focus { border-color: #ff5a1f; box-shadow: 0 0 0 3px rgba(255,90,31,0.12); }
      `}</style>
    </main>
  );
}

function Field({ label, hint, children }: { label: string; hint?: string; children: React.ReactNode }) {
  return (
    <label className="block">
      <div className="font-medium mb-1">{label}</div>
      {children}
      {hint && <div className="text-xs text-black/50 mt-1">{hint}</div>}
    </label>
  );
}
