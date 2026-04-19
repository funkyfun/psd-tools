from __future__ import annotations

import sys


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    if "--smoke-test" in args:
        from psd_tools_app.core.cocos_exporter import ExportOptions

        ExportOptions()
        print("smoke test ok")
        return 0

    try:
        from psd_tools_app.ui.main_window import run_app
    except ImportError as exc:
        print(f"无法启动桌面端，请确认 PySide6 已安装: {exc}")
        return 1

    return run_app()


if __name__ == "__main__":
    raise SystemExit(main())
