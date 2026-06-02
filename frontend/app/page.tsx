"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { createRecipe, listRecipes } from "@/lib/api";

export default function Home() {
  const [recipes, setRecipes] = useState<{ id: string; name: string; url: string }[]>([]);
  const [name, setName] = useState("");
  const [url, setUrl] = useState("");

  async function refresh() {
    setRecipes(await listRecipes());
  }

  useEffect(() => {
    refresh().catch(() => {});
  }, []);

  async function create() {
    if (!name.trim() || !url.trim()) return;
    await createRecipe({
      name: name.trim(),
      url: url.trim(),
      container: "",
      fields: [],
      output: { type: "json", path: `out/${name.trim()}.json` },
    });
    setName("");
    setUrl("");
    await refresh();
  }

  return (
    <main className="mx-auto max-w-3xl px-6 py-12">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-semibold">Scraper Studio</h1>
        <Link href="/runs" className="text-sm text-gray-500 hover:underline">
          Run history →
        </Link>
      </div>

      <div className="mt-6 flex gap-2">
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Recipe name"
          className="w-40 rounded-lg border px-3 py-2"
        />
        <input
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="https://example.com"
          className="flex-1 rounded-lg border px-3 py-2"
        />
        <button onClick={create} className="rounded-lg bg-black px-4 py-2 text-white">
          Create
        </button>
      </div>

      <ul className="mt-8 divide-y rounded-xl border">
        {recipes.length === 0 && (
          <li className="p-4 text-gray-400">No recipes yet.</li>
        )}
        {recipes.map((r) => (
          <li key={r.id}>
            <Link href={`/builder/${r.id}`} className="block p-4 hover:bg-gray-50">
              <div className="font-medium">{r.name}</div>
              <div className="text-xs text-gray-400">{r.url}</div>
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
