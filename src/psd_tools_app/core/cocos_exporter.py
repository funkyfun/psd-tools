from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from psd_tools_app.core.coordinates import local_cocos_position
from psd_tools_app.core.layer_model import BBox, CanvasSize, LayerNode
from psd_tools_app.core.naming import normalize_tree_names

SPRITE_KINDS = {"pixel", "smartobject", "shape", "text"}


@dataclass(frozen=True, slots=True)
class ExportOptions:
    skip_text_layers: bool = False
    include_hidden: bool = True
    export_hidden_layers: bool = False


def infer_cocos_type(node: LayerNode) -> str:
    raw_names = (node.original_name, node.name)
    if node.name.startswith("btn_") or any(name.startswith("btn-") for name in raw_names):
        return "button"
    if node.kind.lower() in SPRITE_KINDS:
        return "sprite"
    return "node"


def should_emit_image(node: LayerNode, node_type: str, options: ExportOptions) -> bool:
    if not node.visible and not options.export_hidden_layers:
        return False
    if not node.export_image:
        return False
    if options.skip_text_layers and node.kind.lower() == "text":
        return False
    return node_type == "sprite"


def layer_to_cocos_element(
    node: LayerNode,
    *,
    canvas: CanvasSize,
    options: ExportOptions,
    image_files: dict[str, str] | None = None,
    parent_bbox: BBox | None = None,
) -> dict[str, Any] | None:
    if not options.include_hidden and not node.visible:
        return None

    node_type = infer_cocos_type(node)
    position = local_cocos_position(canvas, node.bbox, parent_bbox)
    element: dict[str, Any] = {
        "id": node.name,
        "name": node.name,
        "type": node_type,
        "visible": node.visible,
        "cocos_position": position.to_dict(),
        "cocos_size": {"width": node.bbox.width, "height": node.bbox.height},
        "cocos_anchor": {"x": 0.5, "y": 0.5},
    }

    if should_emit_image(node, node_type, options):
        if image_files is None:
            element["image_file"] = f"images/{node.name}.png"
        elif node.layer_id in image_files:
            element["image_file"] = image_files[node.layer_id]

    children = [
        child_element
        for child in node.children
        if (
            child_element := layer_to_cocos_element(
                child,
                canvas=canvas,
                options=options,
                image_files=image_files,
                parent_bbox=node.bbox,
            )
        )
        is not None
    ]
    if children:
        element["children"] = children

    return element


def build_cocos_layout(
    roots: list[LayerNode],
    *,
    canvas: CanvasSize,
    psd_path: str | Path,
    options: ExportOptions | None = None,
    image_files: dict[str, str] | None = None,
) -> dict[str, Any]:
    export_options = options or ExportOptions()
    normalize_tree_names(roots)

    elements = [
        element
        for root in roots
        if (
            element := layer_to_cocos_element(
                root,
                canvas=canvas,
                options=export_options,
                image_files=image_files,
                parent_bbox=None,
            )
        )
        is not None
    ]
    return {
        "metadata": {
            "psd_name": Path(psd_path).name,
            "canvas_size": {"width": canvas.width, "height": canvas.height},
            "generated_at": datetime.now().isoformat(),
            "version": "0.1.0",
        },
        "elements": elements,
    }
