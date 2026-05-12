"use client";
import { useState } from "react";
import { useApi } from "@/lib/use-api";

export default function Library() {
  const { call } = useApi();
  const [uploading, setUploading] = useState(false);
  const [done, setDone] = useState<string[]>([]);

  async function onPick(files: FileList | null) {
    if (!files) return;
    setUploading(true);
    for (const f of Array.from(files)) {
      try {
        const init = await call<{ asset_id: string; upload_url: string; s3_key: string }>("/api/uploads/init", {
          method: "POST",
          body: JSON.stringify({ filename: f.name, content_type: f.type || "video/mp4", size_bytes: f.size }),
        });
        await fetch(init.upload_url, { method: "PUT", body: f, headers: { "content-type": f.type || "video/mp4" } });
        setDone((d) => [...d, f.name]);
      } catch (e) {
        console.error(e);
      }
    }
    setUploading(false);
  }

  return (
    <div>
      <h1 className="font-display text-3xl mb-2">Content library</h1>
      <p className="text-black/50 mb-8">Drop your raw footage here. Editors pick it up from this library.</p>
      <label className="card block border-2 border-dashed border-black/15 cursor-pointer text-center py-16 hover:border-accent transition">
        <input multiple type="file" accept="video/*,image/*" className="hidden" onChange={(e) => onPick(e.target.files)} />
        <div className="font-display text-xl">{uploading ? "Uploading…" : "Drag & drop or click to upload"}</div>
        <div className="text-sm text-black/40 mt-2">Video, photo, brand assets</div>
      </label>
      {done.length > 0 && (
        <div className="mt-6 card">
          <div className="text-xs uppercase tracking-wider text-black/40 mb-2">Uploaded this session</div>
          <ul className="text-sm space-y-1">{done.map((n) => <li key={n}>· {n}</li>)}</ul>
        </div>
      )}
    </div>
  );
}
