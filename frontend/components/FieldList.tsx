"use client";

import { RecipeField } from "@/lib/api";

export function FieldList({
  fields,
  onChange,
}: {
  fields: RecipeField[];
  onChange: (fields: RecipeField[]) => void;
}) {
  function update(i: number, patch: Partial<RecipeField>) {
    onChange(fields.map((f, j) => (j === i ? { ...f, ...patch } : f)));
  }
  function add() {
    onChange([...fields, { name: "", selector: "", attr: "text" }]);
  }
  function remove(i: number) {
    onChange(fields.filter((_, j) => j !== i));
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <h3 className="text-sm font-semibold text-gray-700">Fields</h3>
        <button onClick={add} className="text-sm text-blue-600 hover:underline">
          + add field
        </button>
      </div>
      {fields.map((f, i) => (
        <div key={i} className="flex gap-2">
          <input
            value={f.name}
            onChange={(e) => update(i, { name: e.target.value })}
            placeholder="name"
            className="w-28 rounded-lg border px-2 py-1 text-sm"
          />
          <input
            value={f.selector}
            onChange={(e) => update(i, { selector: e.target.value })}
            placeholder="css selector"
            className="flex-1 rounded-lg border px-2 py-1 text-sm"
          />
          <select
            value={f.attr}
            onChange={(e) => update(i, { attr: e.target.value })}
            className="rounded-lg border px-2 py-1 text-sm"
          >
            <option value="text">text</option>
            <option value="href">href</option>
            <option value="src">src</option>
          </select>
          <button
            onClick={() => remove(i)}
            className="px-2 text-sm text-red-500 hover:text-red-700"
          >
            ✕
          </button>
        </div>
      ))}
    </div>
  );
}
