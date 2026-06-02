"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Run, listRuns } from "@/lib/api";
import { RunHistory } from "@/components/RunHistory";

export default function RunsPage() {
  const [runs, setRuns] = useState<Run[]>([]);

  useEffect(() => {
    listRuns().then(setRuns).catch(() => {});
  }, []);

  return (
    <main className="mx-auto max-w-4xl px-6 py-10">
      <Link href="/" className="text-sm text-gray-400 hover:underline">
        ← Recipes
      </Link>
      <h1 className="mt-2 mb-6 text-2xl font-semibold">Run history</h1>
      <RunHistory runs={runs} />
    </main>
  );
}
