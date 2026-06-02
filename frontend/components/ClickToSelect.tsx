"use client";

// Renders the target page in an iframe. In a same-origin/dev setup the studio
// injects a content script that posts the clicked element's DOM path back here
// (then POST /api/recipes/infer turns it into a selector). For cross-origin
// targets the preview is read-only and you enter the container selector by hand.
export function ClickToSelect({ url }: { url: string }) {
  return (
    <div className="rounded-xl border bg-white">
      <div className="border-b px-3 py-2 text-xs text-gray-400">
        Preview — {url || "enter a URL"}
      </div>
      {url ? (
        <iframe
          src={url}
          title="target"
          className="h-[420px] w-full rounded-b-xl"
          sandbox="allow-same-origin allow-scripts"
        />
      ) : (
        <div className="flex h-[420px] items-center justify-center text-sm text-gray-400">
          Enter a URL to preview the page
        </div>
      )}
    </div>
  );
}
