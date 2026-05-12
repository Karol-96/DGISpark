"use client";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { useApi } from "@/lib/use-api";

type Profile = {
  id: string;
  brand_voice: string;
  target_audience: string;
  content_pillars: string[];
  tone_descriptors: string[];
  color_palette: string[];
  sample_caption: string;
  confidence: number;
};

export default function BrandProfileReveal() {
  const router = useRouter();
  const { call } = useApi();
  const [profile, setProfile] = useState<Profile | null>(null);
  const [stage, setStage] = useState<"loading" | "reveal" | "edit">("loading");
  const [revealStep, setRevealStep] = useState(0);

  useEffect(() => {
    let t: any;
    const poll = async () => {
      try {
        const p = await call<Profile | null>("/api/onboarding/brand-profile");
        if (p && p.brand_voice) {
          setProfile(p);
          setStage("reveal");
        } else {
          t = setTimeout(poll, 2500);
        }
      } catch {
        t = setTimeout(poll, 3500);
      }
    };
    poll();
    return () => clearTimeout(t);
  }, []);

  useEffect(() => {
    if (stage !== "reveal") return;
    const steps = [0, 1, 2, 3, 4, 5];
    let i = 0;
    const id = setInterval(() => {
      i++;
      setRevealStep(i);
      if (i >= steps.length) clearInterval(id);
    }, 700);
    return () => clearInterval(id);
  }, [stage]);

  if (stage === "loading") return <Reading />;
  if (!profile) return null;

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <div className="text-sm text-black/50 mb-2">Step 2 of 4</div>
      <h1 className="font-display text-4xl mb-2">Here's how the AI sees your brand.</h1>
      <p className="text-black/60 mb-10">Edit anything that doesn't feel like you. We'll use this on every post.</p>

      <div className="space-y-5">
        <Reveal show={revealStep >= 1}>
          <Card title="Brand voice">
            <Editable value={profile.brand_voice} onSave={(v) => save({ brand_voice: v })} />
          </Card>
        </Reveal>
        <Reveal show={revealStep >= 2}>
          <Card title="Who you're talking to">
            <Editable value={profile.target_audience} onSave={(v) => save({ target_audience: v })} />
          </Card>
        </Reveal>
        <Reveal show={revealStep >= 3}>
          <Card title="Content pillars">
            <div className="flex flex-wrap gap-2">
              {profile.content_pillars?.map((p) => <span key={p} className="chip">{p}</span>)}
            </div>
          </Card>
        </Reveal>
        <Reveal show={revealStep >= 4}>
          <Card title="Tone">
            <div className="flex flex-wrap gap-2">
              {profile.tone_descriptors?.map((p) => <span key={p} className="chip">{p}</span>)}
            </div>
          </Card>
        </Reveal>
        <Reveal show={revealStep >= 5}>
          <Card title="Brand palette">
            <div className="flex gap-3">
              {profile.color_palette?.map((c) => (
                <div key={c} className="flex flex-col items-center">
                  <div className="w-14 h-14 rounded-xl shadow-sm" style={{ background: c }} />
                  <code className="text-xs mt-1 text-black/50">{c}</code>
                </div>
              ))}
            </div>
          </Card>
        </Reveal>
        <Reveal show={revealStep >= 5}>
          <Card title="Sample caption in your voice">
            <p className="italic whitespace-pre-wrap">"{profile.sample_caption}"</p>
          </Card>
        </Reveal>
      </div>

      <div className="mt-10 flex justify-end gap-3">
        <button
          onClick={async () => {
            await call("/api/onboarding/confirm-brand", { method: "POST" });
            router.push("/onboarding/plan");
          }}
          className="btn-accent"
        >
          Looks great — continue
        </button>
      </div>
    </main>
  );

  async function save(patch: Partial<Profile>) {
    const updated = await call<Profile>("/api/onboarding/brand-profile", { method: "PATCH", body: JSON.stringify(patch) });
    setProfile(updated);
  }
}

function Reading() {
  return (
    <main className="mx-auto max-w-lg px-6 py-32 text-center">
      <div className="font-display text-3xl mb-3">Reading your website…</div>
      <p className="text-black/60">Skimming pages, reviews, and brand cues. This usually takes 30–60 seconds.</p>
      <div className="mt-10 flex justify-center">
        <div className="h-1 w-48 bg-black/10 rounded-full overflow-hidden">
          <div className="h-full w-1/3 bg-accent animate-pulse rounded-full" />
        </div>
      </div>
    </main>
  );
}

function Reveal({ show, children }: { show: boolean; children: React.ReactNode }) {
  return (
    <div
      style={{
        opacity: show ? 1 : 0,
        transform: show ? "translateY(0)" : "translateY(8px)",
        transition: "opacity 600ms ease, transform 600ms ease",
      }}
    >
      {children}
    </div>
  );
}

function Card({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="card">
      <div className="text-xs uppercase tracking-wider text-black/40 mb-2">{title}</div>
      {children}
    </div>
  );
}

function Editable({ value, onSave }: { value: string; onSave: (v: string) => void }) {
  const [v, setV] = useState(value);
  const [editing, setEditing] = useState(false);
  if (!editing) {
    return (
      <div onClick={() => setEditing(true)} className="cursor-text">
        {v} <span className="text-xs text-black/30 ml-1">(click to edit)</span>
      </div>
    );
  }
  return (
    <textarea
      autoFocus
      value={v}
      onChange={(e) => setV(e.target.value)}
      onBlur={() => { setEditing(false); if (v !== value) onSave(v); }}
      className="w-full bg-transparent outline-none border border-black/10 rounded-lg p-2"
      rows={3}
    />
  );
}
