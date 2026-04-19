from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from psd_tools_app.core.errors import ExportError


def write_layout_json(layout: dict, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    layout_path = output_dir / "cocos_layout.json"
    layout_path.write_text(
        json.dumps(layout, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return layout_path


def package_export(export_dir: Path, zip_path: Path) -> Path:
    if not export_dir.exists():
        raise ExportError(f"导出目录不存在: {export_dir}")

    layout_path = export_dir / "cocos_layout.json"
    images_dir = export_dir / "images"
    if not layout_path.exists():
        raise ExportError("缺少 cocos_layout.json，无法打包")

    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(zip_path, "w", compression=ZIP_DEFLATED) as archive:
        archive.write(layout_path, "cocos_layout.json")
        if images_dir.exists():
            for image_path in sorted(images_dir.rglob("*.png")):
                archive.write(image_path, image_path.relative_to(export_dir).as_posix())
    return zip_path
