"use client";
import { useAuth } from "@clerk/nextjs";
import { clientApi } from "./api";

export function useApi() {
  const { getToken } = useAuth();
  async function call<T>(path: string, init: RequestInit = {}): Promise<T> {
    const token = (await getToken()) ?? undefined;
    return clientApi<T>(path, init, token);
  }
  return { call };
}
