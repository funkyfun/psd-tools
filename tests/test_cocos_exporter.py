from psd_tools_app.core.cocos_exporter import ExportOptions, build_cocos_layout, infer_cocos_type
from psd_tools_app.core.layer_model import BBox, CanvasSize, LayerNode


def make_node(
    layer_id: str,
    name: str,
    kind: str,
    bbox: BBox,
    *,
    visible: bool = True,
    children: list[LayerNode] | None = None,
) -> LayerNode:
    return LayerNode(
        layer_id=layer_id,
        original_name=name,
        kind=kind,
        visible=visible,
        bbox=bbox,
        children=children or [],
        export_image=kind != "group",
    )


def test_infer_cocos_type_prioritizes_button_name() -> None:
    node = make_node("1", "btn-login", "pixel", BBox(0, 0, 100, 40))

    assert infer_cocos_type(node) == "button"


def test_build_cocos_layout_exports_recursive_elements() -> None:
    child = make_node("2", "icon-user", "pixel", BBox(120, 120, 160, 160))
    root = make_node("1", "panel.main", "group", BBox(100, 100, 300, 300), children=[child])

    layout = build_cocos_layout(
        [root],
        canvas=CanvasSize(width=400, height=400),
        psd_path="design.psd",
    )

    panel = layout["elements"][0]
    icon = panel["children"][0]
    assert layout["metadata"]["psd_name"] == "design.psd"
    assert panel["name"] == "panel_main"
    assert panel["type"] == "node"
    assert "image_file" not in panel
    assert icon["name"] == "icon_user"
    assert icon["type"] == "sprite"
    assert icon["image_file"] == "images/icon_user.png"
    assert icon["cocos_position"] == {"x": -60.0, "y": 60.0}


def test_skip_text_layers_keeps_structure_without_image_file() -> None:
    text = make_node("1", "title", "text", BBox(0, 0, 100, 50))

    layout = build_cocos_layout(
        [text],
        canvas=CanvasSize(width=100, height=100),
        psd_path="design.psd",
        options=ExportOptions(skip_text_layers=True),
    )

    element = layout["elements"][0]
    assert element["type"] == "sprite"
    assert "image_file" not in element


def test_hidden_sprite_can_emit_image_when_enabled() -> None:
    node = make_node("1", "hidden-icon", "pixel", BBox(0, 0, 20, 20), visible=False)

    layout = build_cocos_layout(
        [node],
        canvas=CanvasSize(width=100, height=100),
        psd_path="design.psd",
        options=ExportOptions(export_hidden_layers=True),
    )

    element = layout["elements"][0]
    assert element["visible"] is False
    assert element["image_file"] == "images/hidden_icon.png"


def test_build_cocos_layout_can_use_actual_exported_image_filenames() -> None:
    node = make_node("1", "icon", "pixel", BBox(0, 0, 20, 20))

    layout = build_cocos_layout(
        [node],
        canvas=CanvasSize(width=100, height=100),
        psd_path="design.psd",
        image_files={"1": "images/icon_1.png"},
    )

    assert layout["elements"][0]["image_file"] == "images/icon_1.png"


def test_build_cocos_layout_omits_image_file_when_export_mapping_missing_node() -> None:
    node = make_node("1", "icon", "pixel", BBox(0, 0, 20, 20))

    layout = build_cocos_layout(
        [node],
        canvas=CanvasSize(width=100, height=100),
        psd_path="design.psd",
        image_files={},
    )

    assert "image_file" not in layout["elements"][0]
