"use client";

const API = process.env.NEXT_PUBLIC_API_URL || "";
const DEMO_TOKEN = process.env.NEXT_PUBLIC_DEMO_TOKEN || "";

export function useApi() {
  async function call<T>(path: string, init: RequestInit = {}): Promise<T> {
    if (!API) throw new Error("NEXT_PUBLIC_API_URL is not set — backend not configured");
    const headers = new Headers(init.headers);
    headers.set("content-type", "application/json");
    if (DEMO_TOKEN) headers.set("authorization", `Bearer ${DEMO_TOKEN}`);
    const r = await fetch(`${API}${path}`, { ...init, headers });
    if (!r.ok) {
      const body = await r.text().catch(() => "");
      throw new Error(`${r.status} ${body || r.statusText}`);
    }
    if (r.headers.get("content-type")?.includes("application/json")) return r.json();
    return undefined as T;
  }
  return { call };
}
