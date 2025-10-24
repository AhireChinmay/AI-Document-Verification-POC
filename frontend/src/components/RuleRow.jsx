import React from "react";
import Badge from "./Badge.jsx";

export default function RuleRow({ name, status }) {
  return (
    <tr className="border-b last:border-none">
      <td className="px-3 py-2 text-sm text-slate-700">{name}</td>
      <td className="px-3 py-2 text-sm">
        <Badge label={status} type={status} />
      </td>
    </tr>
  );
}
