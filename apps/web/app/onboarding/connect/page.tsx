"use client";
import { useApi } from "@/lib/use-api";

export default function Connect() {
  const { call } = useApi();
  async function go() {
    const { url } = await call<{ url: string }>("/api/auth/meta/start");
    window.location.href = url;
  }
  return (
    <main className="mx-auto max-w-lg px-6 py-16">
      <div className="text-sm text-black/50 mb-2">Step 4 of 4</div>
      <h1 className="font-display text-4xl mb-2">Connect your accounts</h1>
      <p className="text-black/60 mb-8">We need permission to publish on your behalf. You can revoke this any time.</p>
      <div className="card">
        <div className="flex items-center justify-between">
          <div>
            <div className="font-medium">Instagram + Facebook</div>
            <div className="text-sm text-black/50">Business account required</div>
          </div>
          <button onClick={go} className="btn-primary">Connect</button>
        </div>
      </div>
      <div className="card mt-4 opacity-60">
        <div className="flex items-center justify-between">
          <div>
            <div className="font-medium">TikTok</div>
            <div className="text-sm text-black/50">Coming soon</div>
          </div>
          <button disabled className="btn-ghost">Soon</button>
        </div>
      </div>
      <a href="/dashboard" className="btn-ghost mt-8 inline-block">Skip for now</a>
    </main>
  );
}
