from pathlib import Path

import pytest

from psd_tools_app.core.parser import parse_psd
from psd_tools_app.core.resource_exporter import export_resource_package
from psd_tools_app.core.slicer import PsdToolsLayerImageProvider


def test_fixture_1_psd_can_parse_and_export(tmp_path) -> None:
    fixture_path = Path("fixtures/1.psd")
    if not fixture_path.exists():
        pytest.skip("fixtures/1.psd is not available")

    parsed = parse_psd(fixture_path)
    result = export_resource_package(
        parsed.roots,
        canvas=parsed.canvas,
        psd_path=parsed.path,
        zip_path=tmp_path / "export.zip",
        image_provider=PsdToolsLayerImageProvider(),
    )

    assert parsed.canvas.width > 0
    assert parsed.canvas.height > 0
    assert parsed.roots
    assert result.zip_path.exists()
    assert result.image_files
