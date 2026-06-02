export const API_URL =
  process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type RecipeField = {
  name: string;
  selector: string;
  attr: string;
  transform?: string | null;
};

export type Recipe = {
  id?: string;
  name: string;
  url: string;
  container: string;
  fields: RecipeField[];
  pagination?: Record<string, unknown> | null;
  output: Record<string, unknown>;
};

export type Run = {
  id: string;
  recipe_id: string;
  status: string;
  started_at: string;
  pages?: number;
  rows?: number;
  errors?: number;
  error?: string;
};

async function req<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export const listRecipes = () =>
  req<{ id: string; name: string; url: string }[]>("/api/recipes");

export const getRecipe = (id: string) => req<Recipe>(`/api/recipes/${id}`);

export const createRecipe = (recipe: Recipe) =>
  req<Recipe>("/api/recipes", { method: "POST", body: JSON.stringify(recipe) });

export const runRecipe = (id: string) =>
  req<Run>(`/api/runs/${id}`, { method: "POST" });

export const listRuns = () => req<Run[]>("/api/runs");
