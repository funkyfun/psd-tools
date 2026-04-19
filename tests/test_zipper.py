import json
from zipfile import ZipFile

from psd_tools_app.core.zipper import package_export, write_layout_json


def test_write_layout_json_and_package_export(tmp_path) -> None:
    export_dir = tmp_path / "export"
    images_dir = export_dir / "images"
    images_dir.mkdir(parents=True)
    (images_dir / "icon.png").write_bytes(b"png")
    layout = {"metadata": {"psd_name": "design.psd"}, "elements": []}

    layout_path = write_layout_json(layout, export_dir)
    zip_path = package_export(export_dir, tmp_path / "export.zip")

    assert json.loads(layout_path.read_text(encoding="utf-8")) == layout
    with ZipFile(zip_path) as archive:
        assert sorted(archive.namelist()) == ["cocos_layout.json", "images/icon.png"]
