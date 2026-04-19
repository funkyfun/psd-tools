from __future__ import annotations

from pathlib import Path
from typing import Protocol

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

        image = source.composite()
        if image is None:
            raise ExportError(f"图层没有可导出的像素内容: {node.name}")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        image.convert("RGBA").save(output_path, "PNG")


def collect_exportable_layers(
    roots: list[LayerNode],
    *,
    skip_text_layers: bool = False,
) -> list[LayerNode]:
    result: list[LayerNode] = []
    for root in roots:
        for node in root.walk():
            if not node.visible or not node.export_image:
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
        provider.save_layer_png(node, image_path)
        mapping[node.layer_id] = f"images/{image_path.name}"

    return mapping
