from __future__ import annotations


def main() -> int:
    try:
        from psd_tools_app.ui.main_window import run_app
    except ImportError as exc:
        print(f"无法启动桌面端，请确认 PySide6 已安装: {exc}")
        return 1

    return run_app()


if __name__ == "__main__":
    raise SystemExit(main())
