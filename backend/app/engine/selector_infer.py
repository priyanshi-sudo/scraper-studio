"""Generalise a click target into a CSS selector that matches its siblings.

Heuristic:
- Walk up the DOM to find an ancestor that has multiple children matching the
  same tag + class set.
- Prefer class names that look semantic (avoid hashed CSS-in-JS like `_a1b2c3d4`).
- Cap selector length at 4 levels.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_HASHED_CLASS = re.compile(r"^[a-z]+_[a-z0-9]{4,}$|^css-[a-f0-9]{6,}$|^_[a-zA-Z0-9]{4,}$")


@dataclass
class Selector:
    css: str
    parent: str    # selector for the listing container
    sample_count: int


def looks_hashed(cls: str) -> bool:
    return bool(_HASHED_CLASS.match(cls))


def stable_classes(node: dict) -> list[str]:
    """Return classes that are likely stable across renders."""
    return [c for c in node.get("classList", []) if not looks_hashed(c)]


def build_selector(target_path: list[dict]) -> Selector:
    """target_path: list of nodes from <body> down to the clicked element."""
    parent_idx = _find_listing_parent(target_path)
    parent = target_path[parent_idx]
    item = target_path[parent_idx + 1]

    parent_sel = _node_selector(parent)
    item_sel = f"{parent_sel} > {_node_selector(item)}"

    # Append remaining child path (only tag + nth-of-type where needed).
    suffix = []
    for n in target_path[parent_idx + 2 :]:
        suffix.append(_node_selector(n, allow_nth=True))
    leaf = " > ".join([item_sel, *suffix]) if suffix else item_sel

    return Selector(css=leaf, parent=item_sel, sample_count=_count_siblings(parent, item))


def _node_selector(node: dict, allow_nth: bool = False) -> str:
    tag = node["tag"].lower()
    classes = stable_classes(node)
    if classes:
        return tag + "".join(f".{c}" for c in classes[:2])
    if allow_nth and node.get("nth"):
        return f"{tag}:nth-of-type({node['nth']})"
    return tag


def _find_listing_parent(path: list[dict]) -> int:
    """Lowest ancestor whose children include 2+ siblings of the same shape."""
    for i in range(len(path) - 2, -1, -1):
        candidate = path[i]
        kids = candidate.get("children", [])
        target_kid = path[i + 1]
        shape = (target_kid["tag"], tuple(stable_classes(target_kid)))
        same = sum(1 for k in kids if (k["tag"], tuple(stable_classes(k))) == shape)
        if same >= 2:
            return i
    return 0


def _count_siblings(parent: dict, item: dict) -> int:
    shape = (item["tag"], tuple(stable_classes(item)))
    return sum(
        1 for k in parent.get("children", [])
        if (k["tag"], tuple(stable_classes(k))) == shape
    )
