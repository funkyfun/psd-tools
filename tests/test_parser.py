from psd_tools_app.core.parser import _convert_layer


class FakePixelLayer:
    bbox = (1, 2, 3, 4)
    layer_id = 10
    name = "pixel"
    visible = True
    kind = "pixel"

    def is_group(self) -> bool:
        return False


class FakeGroupLayer:
    bbox = (0, 0, 10, 10)
    layer_id = 1
    name = "group"
    visible = True
    kind = "group"

    def is_group(self) -> bool:
        return True

    def __iter__(self):
        return iter([FakePixelLayer()])


def test_convert_pixel_layer_does_not_iterate_non_group() -> None:
    node = _convert_layer(FakePixelLayer(), "1")

    assert node.layer_id == "10"
    assert node.children == []


def test_convert_group_layer_recurses_children() -> None:
    node = _convert_layer(FakeGroupLayer(), "1")

    assert node.kind == "group"
    assert len(node.children) == 1
    assert node.children[0].name == "pixel"
