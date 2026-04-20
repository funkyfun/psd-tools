# PSD Tools App

跨平台桌面端 PSD 工具，面向 macOS 和 Windows。MVP 目标是解析 PSD 图层树、预览画布、重命名图层、一键切图，并导出 `cocos_layout.json` 与 `images/` 资源包。

## 本地开发

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
PYTHONPATH=src python -m psd_tools_app.main
PYTHONPATH=src python -m psd_tools_app.cli fixtures/1.psd /tmp/export.zip
PYTHONPATH=src python -m psd_tools_app.cli fixtures/1_2.psd /tmp/export-all.zip --export-hidden-layers
pytest
ruff check .
ruff format .
pyinstaller psd-tools-app.spec
```

Windows 请使用对应的虚拟环境激活命令，例如 `.venv\Scripts\activate`。

`PYTHONPATH=src python -m psd_tools_app.cli <input.psd> <output.zip>` 可用于不开启桌面界面时验证 PSD 解析与资源包导出。安装项目后也可以使用脚本入口 `psd-tools-export <input.psd> <output.zip>`。

默认只切出 PSD 中可见的图层。若 PSD 将大量素材图层设为隐藏，但仍希望全部切出，使用 `--export-hidden-layers`，或在桌面端勾选“导出隐藏图层”。

## Cocos Creator 扩展开发

Creator 扩展位于 `creator-extension/`，用于把桌面端导出的 `export.zip` 或解压目录导入 Cocos Creator 3.x 项目，并在当前场景生成节点树。

```bash
cd creator-extension
npm install
npm run build
npm test
```

本地调试时，将 `creator-extension/` 复制或软链接到 Cocos 项目的 `extensions/psd-tools-importer/`，然后在 Creator 中通过 `Extension / PSD Tools / Import Layout Package` 打开面板。

## 打包测试

安装开发依赖后执行：

```bash
pip install -r requirements-dev.txt
pyinstaller psd-tools-app.spec
```

macOS 输出位于 `dist/PSD Tools.app`，Windows 输出位于 `dist/PSD Tools/`。打包前建议先运行 CLI 验证真实 PSD：

```bash
PYTHONPATH=src python -m psd_tools_app.cli fixtures/1.psd /tmp/export.zip
```

## 当前结构

```text
src/psd_tools_app/
  main.py
  cli.py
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
creator-extension/
  package.json
  source/
    main.ts
    scene.ts
    importer.ts
    prefab-builder.ts
    asset-resolver.ts
```

核心规则优先保持可测试、可复用；Qt UI 只负责交互和展示。
