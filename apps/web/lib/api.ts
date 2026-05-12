import { auth } from "@clerk/nextjs/server";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function fetcher<T>(path: string, init: RequestInit = {}, token?: string): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("content-type", "application/json");
  if (token) headers.set("authorization", `Bearer ${token}`);
  const r = await fetch(`${API}${path}`, { ...init, headers, cache: "no-store" });
  if (!r.ok) throw new Error(`${r.status} ${await r.text()}`);
  return r.json();
}

export async function serverApi<T>(path: string, init: RequestInit = {}): Promise<T> {
  const { getToken } = auth();
  const token = (await getToken()) ?? undefined;
  return fetcher<T>(path, init, token);
}

export async function clientApi<T>(path: string, init: RequestInit = {}, token?: string): Promise<T> {
  return fetcher<T>(path, init, token);
}
