from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from psd_tools_app.core.errors import ParseError
from psd_tools_app.core.layer_model import BBox, CanvasSize, LayerNode


@dataclass(frozen=True, slots=True)
class ParsedPsd:
    path: Path
    canvas: CanvasSize
    roots: list[LayerNode]
    preview_image: Any | None = None


def parse_psd(path: str | Path) -> ParsedPsd:
    psd_path = Path(path)
    if psd_path.suffix.lower() != ".psd":
        raise ParseError("请选择 .psd 文件")
    if not psd_path.exists():
        raise ParseError(f"PSD 文件不存在: {psd_path}")

    try:
        from psd_tools import PSDImage
    except ImportError as exc:
        raise ParseError("缺少 psd-tools 依赖，请先安装 requirements.txt") from exc

    try:
        psd = PSDImage.open(psd_path)
    except Exception as exc:  # pragma: no cover - depends on external file/parser
        raise ParseError(f"PSD 解析失败: {exc}") from exc

    roots = [_convert_layer(layer, str(index)) for index, layer in enumerate(psd, start=1)]
    return ParsedPsd(
        path=psd_path,
        canvas=CanvasSize(width=psd.width, height=psd.height),
        roots=roots,
        preview_image=psd.composite(),
    )


def _convert_layer(layer: Any, index_path: str) -> LayerNode:
    bbox = getattr(layer, "bbox", (0, 0, 0, 0))
    kind = _detect_kind(layer)
    layer_id = getattr(layer, "layer_id", None) or index_path
    children = [
        _convert_layer(child, f"{index_path}.{child_index}")
        for child_index, child in enumerate(_iter_children(layer), start=1)
    ]
    return LayerNode(
        layer_id=str(layer_id),
        original_name=str(getattr(layer, "name", f"layer_{index_path}")),
        kind=kind,
        visible=_is_visible(layer),
        bbox=BBox.from_sequence(bbox),
        children=children,
        export_image=kind != "group",
        source=layer,
    )


def _detect_kind(layer: Any) -> str:
    if getattr(layer, "is_group", lambda: False)():
        return "group"
    if getattr(layer, "kind", None):
        return str(layer.kind).lower()
    if getattr(layer, "has_pixels", lambda: False)():
        return "pixel"
    return "unknown"


def _iter_children(layer: Any) -> list[Any]:
    if not getattr(layer, "is_group", lambda: False)():
        return []
    return list(layer)


def _is_visible(layer: Any) -> bool:
    if hasattr(layer, "is_visible"):
        return bool(layer.is_visible())
    visible = getattr(layer, "visible", True)
    if callable(visible):
        return bool(visible())
    return bool(visible)
