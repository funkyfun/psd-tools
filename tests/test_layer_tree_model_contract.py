from psd_tools_app.core.layer_model import BBox, LayerNode


def test_layer_node_name_can_be_updated_for_ui_editing() -> None:
    node = LayerNode(
        layer_id="1",
        original_name="old_name",
        current_name="old_name",
        kind="pixel",
        visible=True,
        bbox=BBox(0, 0, 10, 10),
    )

    node.current_name = "new_name"

    assert node.name == "new_name"
