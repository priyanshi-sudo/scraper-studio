"use client";

import { Run } from "@/lib/api";

export function RunHistory({ runs }: { runs: Run[] }) {
  if (!runs.length) {
    return <p className="text-sm text-gray-400">No runs yet.</p>;
  }

  return (
    <table className="w-full border-collapse text-sm">
      <thead>
        <tr className="border-b text-left text-gray-400">
          <th className="py-2">Status</th>
          <th>Pages</th>
          <th>Rows</th>
          <th>Errors</th>
          <th>Started</th>
        </tr>
      </thead>
      <tbody>
        {runs.map((r) => (
          <tr key={r.id} className="border-b">
            <td className="py-2">
              <span
                className={
                  r.status === "ok"
                    ? "rounded-full bg-green-100 px-2 py-0.5 text-xs text-green-700"
                    : "rounded-full bg-red-100 px-2 py-0.5 text-xs text-red-700"
                }
              >
                {r.status}
              </span>
            </td>
            <td>{r.pages ?? "—"}</td>
            <td>{r.rows ?? "—"}</td>
            <td>{r.errors ?? "—"}</td>
            <td className="text-gray-400">
              {new Date(r.started_at).toLocaleString()}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}
