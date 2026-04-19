from __future__ import annotations

from dataclasses import dataclass

from psd_tools_app.core.layer_model import BBox, CanvasSize


@dataclass(frozen=True, slots=True)
class CocosPosition:
    x: float
    y: float

    def to_dict(self) -> dict[str, float]:
        return {"x": self.x, "y": self.y}


def bbox_center_to_cocos(canvas: CanvasSize, bbox: BBox) -> CocosPosition:
    x = bbox.center_x - canvas.width / 2
    y = canvas.height / 2 - bbox.center_y
    return CocosPosition(x=x, y=y)


def local_cocos_position(
    canvas: CanvasSize,
    bbox: BBox,
    parent_bbox: BBox | None = None,
) -> CocosPosition:
    absolute = bbox_center_to_cocos(canvas, bbox)
    if parent_bbox is None:
        return absolute

    parent_absolute = bbox_center_to_cocos(canvas, parent_bbox)
    return CocosPosition(
        x=absolute.x - parent_absolute.x,
        y=absolute.y - parent_absolute.y,
    )
