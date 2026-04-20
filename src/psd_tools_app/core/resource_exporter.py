from __future__ import annotations

import shutil
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from psd_tools_app.core.cocos_exporter import ExportOptions, build_cocos_layout
from psd_tools_app.core.errors import ExportError
from psd_tools_app.core.layer_model import CanvasSize, LayerNode
from psd_tools_app.core.naming import RenameReport, normalize_tree_names
from psd_tools_app.core.slicer import (
    LayerImageProvider,
    collect_exportable_layers,
    export_layer_images,
)
from psd_tools_app.core.zipper import package_export, write_layout_json


@dataclass(frozen=True, slots=True)
class ResourceExportResult:
    zip_path: Path
    image_files: dict[str, str]
    rename_reports: list[RenameReport] = field(default_factory=list)


def export_resource_package(
    roots: list[LayerNode],
    *,
    canvas: CanvasSize,
    psd_path: str | Path,
    zip_path: str | Path,
    image_provider: LayerImageProvider,
    options: ExportOptions | None = None,
) -> ResourceExportResult:
    export_options = options or ExportOptions()
    target_zip = Path(zip_path)
    temp_dir = Path(tempfile.mkdtemp(prefix="psd_tools_export_"))
    temp_zip = temp_dir / "export.zip"

    try:
        rename_reports = normalize_tree_names(roots)
        image_files = export_layer_images(
            collect_exportable_layers(
                roots,
                skip_text_layers=export_options.skip_text_layers,
                export_hidden_layers=export_options.export_hidden_layers,
            ),
            output_dir=temp_dir / "images",
            provider=image_provider,
        )
        layout = build_cocos_layout(
            roots,
            canvas=canvas,
            psd_path=psd_path,
            options=export_options,
            image_files=image_files,
        )
        write_layout_json(layout, temp_dir)
        package_export(temp_dir, temp_zip)
        target_zip.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(temp_zip), target_zip)
    except Exception as exc:
        if isinstance(exc, ExportError):
            raise
        raise ExportError(f"资源导出失败: {exc}") from exc
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)

    return ResourceExportResult(
        zip_path=target_zip,
        image_files=image_files,
        rename_reports=rename_reports,
    )
