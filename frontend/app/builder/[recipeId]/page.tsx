"use client";

import { use, useEffect, useState } from "react";
import Link from "next/link";
import { Recipe, Run, getRecipe, runRecipe } from "@/lib/api";
import { ClickToSelect } from "@/components/ClickToSelect";
import { FieldList } from "@/components/FieldList";

export default function Builder({
  params,
}: {
  params: Promise<{ recipeId: string }>;
}) {
  const { recipeId } = use(params);
  const [recipe, setRecipe] = useState<Recipe | null>(null);
  const [lastRun, setLastRun] = useState<Run | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    getRecipe(recipeId).then(setRecipe).catch(() => {});
  }, [recipeId]);

  async function run() {
    setBusy(true);
    try {
      setLastRun(await runRecipe(recipeId));
    } finally {
      setBusy(false);
    }
  }

  if (!recipe) {
    return <main className="p-12 text-gray-400">Loading recipe…</main>;
  }

  return (
    <main className="mx-auto max-w-6xl px-6 py-10">
      <Link href="/" className="text-sm text-gray-400 hover:underline">
        ← Recipes
      </Link>
      <h1 className="mt-2 text-2xl font-semibold">{recipe.name}</h1>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <ClickToSelect url={recipe.url} />

        <div className="space-y-4">
          <label className="block text-sm">
            <span className="text-gray-700">Container selector</span>
            <input
              value={recipe.container}
              onChange={(e) => setRecipe({ ...recipe, container: e.target.value })}
              placeholder="e.g. tr.athing"
              className="mt-1 w-full rounded-lg border px-3 py-2"
            />
          </label>

          <FieldList
            fields={recipe.fields}
            onChange={(fields) => setRecipe({ ...recipe, fields })}
          />

          <button
            onClick={run}
            disabled={busy}
            className="w-full rounded-lg bg-black px-4 py-2 text-white disabled:opacity-50"
          >
            {busy ? "Running…" : "Run now"}
          </button>

          {lastRun && (
            <div className="rounded-lg bg-gray-50 p-3 text-sm">
              <div className="font-medium">Last run: {lastRun.status}</div>
              {lastRun.status === "ok" ? (
                <div className="text-gray-500">
                  {lastRun.pages} pages · {lastRun.rows} rows · {lastRun.errors} errors
                </div>
              ) : (
                <div className="text-red-500">{lastRun.error}</div>
              )}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}
