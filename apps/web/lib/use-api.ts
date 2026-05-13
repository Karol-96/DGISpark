"use client";
const API = process.env.NEXT_PUBLIC_API_URL || "";
const DEMO = !process.env.NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY;

const DEMO_BRAND = {
  id: "demo-brand",
  brand_voice: "Warm, neighbourhood-first, with a wink. Talks like a friendly barista who remembers your order.",
  target_audience: "Inner-west Sydney locals 25-45 who care about quality and care less about hype. Brunch-curious, dog-walking, podcast-listening.",
  content_pillars: ["Behind the bench", "Customer stories", "Coffee craft", "Neighbourhood moments"],
  tone_descriptors: ["warm", "playful", "grounded", "honest", "specific", "unpretentious"],
  color_palette: ["#3b2a1f", "#c98a4b", "#f4e3c4", "#1f2a35", "#e8624d"],
  sample_caption: "Tuesday rain, oat-flat-white weather. Pop in — the corner table is free and it's got your name on it.",
  confidence: 0.86,
};

const DEMO_REQUESTS = [
  { id: "r1", title: "Launch new winter menu", status: "awaiting_approval", created_at: new Date(Date.now() - 86400000).toISOString() },
  { id: "r2", title: "Behind-the-bench reel — barista pour-over", status: "editing", created_at: new Date(Date.now() - 2 * 86400000).toISOString() },
  { id: "r3", title: "Weekend opening hours promo", status: "scheduled", created_at: new Date(Date.now() - 3 * 86400000).toISOString() },
];

const DEMO_PLANS = [
  { id: "p1", code: "starter", name: "Starter", price_aud_cents: 39900, reels_per_month: 8, banners_per_month: 0, shoots_per_month: 0 },
  { id: "p2", code: "growth", name: "Growth", price_aud_cents: 79900, reels_per_month: 16, banners_per_month: 4, shoots_per_month: 0 },
];

function demoResponse(path: string): any {
  if (path.includes("/onboarding/brand-profile")) return DEMO_BRAND;
  if (path.includes("/content/requests")) return DEMO_REQUESTS;
  if (path.includes("/billing/plans")) return DEMO_PLANS;
  if (path.includes("/editor/queue")) return [];
  if (path.includes("/admin/clients")) return [{ id: "o1", name: "Demo Cafe", onboarding_state: "active", plan: "active", pending_approvals: 1 }];
  if (path.includes("/admin/qa-queue")) return [];
  if (path.includes("/admin/agent-runs")) return [{ id: "ar1", agent: "brand_profiler", status: "ok", duration_ms: 14200, created_at: new Date().toISOString(), error: null }];
  return {};
}

export function useApi() {
  async function call<T>(path: string, init: RequestInit = {}): Promise<T> {
    if (DEMO || !API) {
      await new Promise((r) => setTimeout(r, 250));
      return demoResponse(path) as T;
    }
    const r = await fetch(`${API}${path}`, { ...init, headers: { "content-type": "application/json", ...(init.headers || {}) } });
    if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
    return r.json();
  }
  return { call };
}
