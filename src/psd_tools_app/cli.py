from __future__ import annotations

import argparse
from pathlib import Path

from psd_tools_app.core.cocos_exporter import ExportOptions
from psd_tools_app.core.errors import PsdToolsAppError
from psd_tools_app.core.parser import parse_psd
from psd_tools_app.core.resource_exporter import export_resource_package
from psd_tools_app.core.slicer import PsdToolsLayerImageProvider


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Export PSD layers to a Cocos resource package.")
    parser.add_argument("psd", type=Path, help="Input PSD file path.")
    parser.add_argument("output", type=Path, help="Output zip file path.")
    parser.add_argument(
        "--export-hidden-layers",
        action="store_true",
        help="Export hidden sprite-capable layers as PNG files.",
    )
    parser.add_argument(
        "--skip-text-layers",
        action="store_true",
        help="Keep text layers in JSON but do not export them as PNG files.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        parsed = parse_psd(args.psd)
        result = export_resource_package(
            parsed.roots,
            canvas=parsed.canvas,
            psd_path=parsed.path,
            zip_path=args.output,
            image_provider=PsdToolsLayerImageProvider(),
            options=ExportOptions(
                skip_text_layers=args.skip_text_layers,
                export_hidden_layers=args.export_hidden_layers,
            ),
        )
    except PsdToolsAppError as exc:
        print(f"导出失败: {exc}")
        return 1

    print(f"导出完成: {result.zip_path}")
    print(f"画布: {int(parsed.canvas.width)}x{int(parsed.canvas.height)}")
    print(f"图层节点: {sum(1 for root in parsed.roots for _ in root.walk())}")
    print(f"图片数量: {len(result.image_files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
