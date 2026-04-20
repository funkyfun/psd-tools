from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Protocol

from psd_tools_app.core.errors import ExportError
from psd_tools_app.core.layer_model import LayerNode
from psd_tools_app.core.naming import dedupe_name


class LayerImageProvider(Protocol):
    def save_layer_png(self, node: LayerNode, output_path: Path) -> None:
        """Render and save a single layer as PNG."""


class PsdToolsLayerImageProvider:
    def save_layer_png(self, node: LayerNode, output_path: Path) -> None:
        source = node.source
        if source is None:
            raise ExportError(f"图层缺少 PSD 源数据，无法切图: {node.name}")
        if not hasattr(source, "composite"):
            raise ExportError(f"当前图层不支持合成导出: {node.name}")

        try:
            with force_layer_visible(source):
                image = source.composite()
        except Exception as exc:
            raise ExportError(f"图层导出失败: {node.name}: {exc}") from exc
        if image is None:
            raise ExportError(f"图层没有可导出的像素内容: {node.name}")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.convert("RGBA").save(output_path, "PNG")


@contextmanager
def force_layer_visible(layer: Any) -> Iterator[None]:
    changed_layers: list[tuple[Any, bool]] = []
    current = layer

    while current is not None:
        if _has_writable_visible(current):
            old_visible = bool(current.visible)
            changed_layers.append((current, old_visible))
            current.visible = True
        current = getattr(current, "parent", None)
        if current is layer:
            break

    try:
        yield
    finally:
        for changed_layer, old_visible in reversed(changed_layers):
            changed_layer.visible = old_visible


def _has_writable_visible(layer: Any) -> bool:
    if not hasattr(layer, "visible"):
        return False
    try:
        old_visible = bool(layer.visible)
        layer.visible = old_visible
    except (AttributeError, TypeError):
        return False
    return True


def collect_exportable_layers(
    roots: list[LayerNode],
    *,
    skip_text_layers: bool = False,
    export_hidden_layers: bool = False,
) -> list[LayerNode]:
    result: list[LayerNode] = []
    for root in roots:
        for node in root.walk():
            if not node.visible and not export_hidden_layers:
                continue
            if not node.export_image:
                continue
            if skip_text_layers and node.kind.lower() == "text":
                continue
            if node.kind.lower() in {"pixel", "smartobject", "shape", "text"}:
                result.append(node)
    return result


def export_layer_images(
    layers: list[LayerNode],
    *,
    output_dir: Path,
    provider: LayerImageProvider,
) -> dict[str, str]:
    output_dir.mkdir(parents=True, exist_ok=True)
    used: set[str] = set()
    mapping: dict[str, str] = {}

    for node in layers:
        filename_stem = dedupe_name(node.name, used)
        image_path = output_dir / f"{filename_stem}.png"
        try:
            provider.save_layer_png(node, image_path)
        except ExportError:
            continue
        if image_path.exists():
            mapping[node.layer_id] = f"images/{image_path.name}"

    return mapping
