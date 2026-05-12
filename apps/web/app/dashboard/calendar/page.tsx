"use client";
import { useMemo } from "react";

export default function Calendar() {
  const days = useMemo(() => {
    const start = new Date();
    return Array.from({ length: 14 }, (_, i) => {
      const d = new Date(start);
      d.setDate(start.getDate() + i);
      return d;
    });
  }, []);

  return (
    <div>
      <h1 className="font-display text-3xl mb-2">Calendar</h1>
      <p className="text-black/50 mb-8">Next 14 days. Drag posts to reschedule (coming soon).</p>
      <div className="grid grid-cols-7 gap-2">
        {days.map((d) => (
          <div key={d.toISOString()} className="card min-h-28 p-3">
            <div className="text-xs text-black/40">{d.toLocaleDateString("en-AU", { weekday: "short", day: "numeric" })}</div>
            <div className="mt-2 text-xs text-black/30">Open slot</div>
          </div>
        ))}
      </div>
    </div>
  );
}
