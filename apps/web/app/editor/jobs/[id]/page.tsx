"use client";
import { useEffect, useState } from "react";
import { useApi } from "@/lib/use-api";

export default function JobDetail({ params }: { params: { id: string } }) {
  const { call } = useApi();
  const [job, setJob] = useState<any | null>(null);
  const [uploading, setUploading] = useState(false);

  useEffect(() => { call<any>(`/api/editor/jobs/${params.id}`).then(setJob).catch(() => {}); }, [params.id]);

  async function submit(f: File) {
    setUploading(true);
    const init = await call<{ asset_id: string; upload_url: string }>(`/api/editor/jobs/${params.id}/submit-init`, {
      method: "POST", body: JSON.stringify({ filename: f.name, content_type: f.type || "video/mp4" }),
    });
    await fetch(init.upload_url, { method: "PUT", body: f, headers: { "content-type": f.type || "video/mp4" } });
    await call(`/api/editor/jobs/${params.id}/submit`, { method: "POST", body: JSON.stringify({ asset_id: init.asset_id }) });
    setUploading(false);
    alert("Submitted for QA");
  }

  if (!job) return <main className="p-10">Loading…</main>;
  return (
    <main className="mx-auto max-w-3xl px-6 py-12">
      <h1 className="font-display text-3xl mb-2">{job.title}</h1>
      <p className="text-black/60 mb-6">{job.objective}</p>
      {job.brief && (
        <div className="card mb-6">
          <div className="text-xs uppercase tracking-wider text-black/40 mb-2">Brief</div>
          <div className="space-y-2 text-sm">
            <div><b>Hook:</b> {job.brief.hook}</div>
            <div><b>Structure:</b><pre className="whitespace-pre-wrap font-sans">{job.brief.structure}</pre></div>
            <div><b>CTA:</b> {job.brief.cta}</div>
            <div><b>Target length:</b> {job.brief.target_length_sec}s · <b>Music:</b> {job.brief.music_vibe}</div>
          </div>
        </div>
      )}
      <div className="card mb-6">
        <div className="text-xs uppercase tracking-wider text-black/40 mb-3">Raw footage</div>
        <ul className="space-y-2 text-sm">
          {job.raw_assets?.map((r: any) => (
            <li key={r.id}><a href={r.url} target="_blank" className="underline">{r.mime} · download</a></li>
          ))}
        </ul>
      </div>
      <label className="btn-accent cursor-pointer inline-block">
        <input hidden type="file" accept="video/*" onChange={(e) => e.target.files?.[0] && submit(e.target.files[0])} />
        {uploading ? "Uploading…" : "Submit final edit"}
      </label>
    </main>
  );
}
