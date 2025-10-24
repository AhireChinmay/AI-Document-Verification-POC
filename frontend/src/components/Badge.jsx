import React from "react";

export default function Badge({ label, type = "neutral" }) {
  const map = {
    PASS: "bg-green-100 text-green-800 ring-green-300",
    FAIL: "bg-red-100 text-red-800 ring-red-300",
    VERIFIED: "bg-emerald-100 text-emerald-800 ring-emerald-300",
    FAILED: "bg-rose-100 text-rose-800 ring-rose-300",
    neutral: "bg-slate-100 text-slate-800 ring-slate-300"
  };
  const cls = map[type] || map.neutral;
  return (
    <span className={`px-2.5 py-1 rounded-full text-xs font-medium ring-1 ring-inset ${cls}`}>
      {label}
    </span>
  );
}
