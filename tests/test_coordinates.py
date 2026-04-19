from psd_tools_app.core.coordinates import bbox_center_to_cocos, local_cocos_position
from psd_tools_app.core.layer_model import BBox, CanvasSize


def test_bbox_center_to_cocos_uses_center_origin_and_y_up() -> None:
    canvas = CanvasSize(width=1920, height=1080)
    bbox = BBox(850, 500, 1070, 580)

    position = bbox_center_to_cocos(canvas, bbox)

    assert position.x == 0
    assert position.y == 0


def test_local_cocos_position_is_relative_to_parent_center() -> None:
    canvas = CanvasSize(width=1000, height=800)
    parent = BBox(400, 300, 600, 500)
    child = BBox(450, 320, 550, 380)

    position = local_cocos_position(canvas, child, parent)

    assert position.to_dict() == {"x": 0.0, "y": 50.0}
