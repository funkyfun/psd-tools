import json
from zipfile import ZipFile

from psd_tools_app.core.cocos_exporter import ExportOptions
from psd_tools_app.core.layer_model import BBox, CanvasSize, LayerNode
from psd_tools_app.core.resource_exporter import export_resource_package


class FakeImageProvider:
    def save_layer_png(self, node: LayerNode, output_path) -> None:
        output_path.write_bytes(f"fake png for {node.name}".encode())


class FailingImageProvider:
    def save_layer_png(self, node: LayerNode, output_path) -> None:
        from psd_tools_app.core.errors import ExportError

        raise ExportError(f"cannot export {node.name}")


def test_export_resource_package_writes_zip_with_json_and_images(tmp_path) -> None:
    icon = LayerNode(
        layer_id="2",
        original_name="icon-user",
        kind="pixel",
        visible=True,
        bbox=BBox(20, 20, 60, 60),
    )
    root = LayerNode(
        layer_id="1",
        original_name="panel",
        kind="group",
        visible=True,
        bbox=BBox(0, 0, 100, 100),
        children=[icon],
        export_image=False,
    )

    result = export_resource_package(
        [root],
        canvas=CanvasSize(width=100, height=100),
        psd_path="design.psd",
        zip_path=tmp_path / "export.zip",
        image_provider=FakeImageProvider(),
    )

    assert result.zip_path.exists()
    assert result.image_files == {"2": "images/icon_user.png"}
    with ZipFile(result.zip_path) as archive:
        assert sorted(archive.namelist()) == ["cocos_layout.json", "images/icon_user.png"]
        layout = json.loads(archive.read("cocos_layout.json").decode("utf-8"))

    icon_element = layout["elements"][0]["children"][0]
    assert icon_element["image_file"] == "images/icon_user.png"


def test_export_resource_package_can_include_hidden_layers(tmp_path) -> None:
    hidden = LayerNode(
        layer_id="1",
        original_name="hidden-icon",
        kind="pixel",
        visible=False,
        bbox=BBox(0, 0, 20, 20),
    )

    result = export_resource_package(
        [hidden],
        canvas=CanvasSize(width=100, height=100),
        psd_path="design.psd",
        zip_path=tmp_path / "export-hidden.zip",
        image_provider=FakeImageProvider(),
        options=ExportOptions(export_hidden_layers=True),
    )

    assert result.image_files == {"1": "images/hidden_icon.png"}


def test_export_resource_package_skips_layers_that_fail_image_export(tmp_path) -> None:
    node = LayerNode(
        layer_id="1",
        original_name="shape",
        kind="shape",
        visible=True,
        bbox=BBox(0, 0, 20, 20),
    )

    result = export_resource_package(
        [node],
        canvas=CanvasSize(width=100, height=100),
        psd_path="design.psd",
        zip_path=tmp_path / "export-skip.zip",
        image_provider=FailingImageProvider(),
    )

    assert result.image_files == {}
