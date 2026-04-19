# PSD Tools App

跨平台桌面端 PSD 工具，面向 macOS 和 Windows。MVP 目标是解析 PSD 图层树、预览画布、重命名图层、一键切图，并导出 `cocos_layout.json` 与 `images/` 资源包。

## 本地开发

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m psd_tools_app.main
pytest
ruff check .
ruff format .
```

Windows 请使用对应的虚拟环境激活命令，例如 `.venv\Scripts\activate`。

## 当前结构

```text
src/psd_tools_app/
  main.py
  core/
    layer_model.py
    naming.py
    coordinates.py
    cocos_exporter.py
    parser.py
    slicer.py
    zipper.py
    errors.py
  ui/
    main_window.py
    layer_tree_model.py
    preview_view.py
tests/
fixtures/
```

核心规则优先保持可测试、可复用；Qt UI 只负责交互和展示。
