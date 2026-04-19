from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass

from psd_tools_app.core.layer_model import LayerNode

INVALID_NAME_PATTERN = re.compile(r"[^a-zA-Z0-9_]+")
REPEATED_UNDERSCORE_PATTERN = re.compile(r"_+")


@dataclass(frozen=True, slots=True)
class RenameReport:
    layer_id: str
    original_name: str
    requested_name: str
    final_name: str
    changed: bool


def clean_name(name: str, fallback_index: int = 1) -> str:
    cleaned = INVALID_NAME_PATTERN.sub("_", name.strip())
    cleaned = REPEATED_UNDERSCORE_PATTERN.sub("_", cleaned).strip("_")
    if cleaned:
        return cleaned
    return f"layer_{fallback_index:03d}"


def dedupe_name(name: str, used: set[str]) -> str:
    if name not in used:
        used.add(name)
        return name

    index = 1
    while f"{name}_{index}" in used:
        index += 1
    final_name = f"{name}_{index}"
    used.add(final_name)
    return final_name


def normalize_layer_names(nodes: Iterable[LayerNode]) -> list[RenameReport]:
    reports: list[RenameReport] = []
    used: set[str] = set()
    fallback_index = 1

    for node in nodes:
        requested = node.name
        cleaned = clean_name(requested, fallback_index)
        if cleaned.startswith("layer_"):
            fallback_index += 1
        final_name = dedupe_name(cleaned, used)
        node.current_name = final_name
        reports.append(
            RenameReport(
                layer_id=node.layer_id,
                original_name=node.original_name,
                requested_name=requested,
                final_name=final_name,
                changed=requested != final_name,
            )
        )

    return reports


def normalize_tree_names(roots: Iterable[LayerNode]) -> list[RenameReport]:
    flattened: list[LayerNode] = []
    for root in roots:
        flattened.extend(root.walk())
    return normalize_layer_names(flattened)


def apply_batch_rename(
    nodes: Iterable[LayerNode],
    *,
    prefix: str = "",
    suffix: str = "",
    replace_from: str = "",
    replace_to: str = "",
) -> None:
    for node in nodes:
        next_name = node.name
        if replace_from:
            next_name = next_name.replace(replace_from, replace_to)
        node.current_name = f"{prefix}{next_name}{suffix}"
