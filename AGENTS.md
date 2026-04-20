# Repository Guidelines

## 项目目标
本仓库用于开发一个跨平台桌面端 PSD 工具，目标平台为 macOS 和 Windows。核心能力包括打开 PSD、解析图层树、预览画布、重命名图层、一键切图、导出 `cocos_layout.json + images/` 资源包，并为 Cocos Creator 3.x 预制体生成提供稳定中间协议。

`requirements.md` 是产品需求的唯一事实来源。实现细节与需求冲突时，先更新或澄清需求，再改代码。

## 技术栈
默认采用 Python 技术栈：

- `Python + PySide6/Qt`：桌面端 UI。
- `psd-tools`：PSD 解析、图层树读取、图层合成。
- `Pillow`：预览图、PNG 编码和图像写入。
- `zipfile`：资源包打包。
- `dataclasses`：内部模型，例如 `LayerNode`、`BBox`、导出配置。
- `PyInstaller`：macOS / Windows 桌面打包。
- `Node.js + TypeScript`：Cocos Creator 3.x 编辑器扩展。

不要引入 Electron、React、Tauri 或 Web 前端，除非 `requirements.md` 明确变更。Creator 扩展应保持为独立 Node/TypeScript 项目，不依赖 Python 运行时。

## 项目结构
保持 UI、核心业务和导出流程分离：

```text
src/psd_tools_app/
  main.py
  cli.py
  core/
    layer_model.py
    parser.py
    naming.py
    coordinates.py
    cocos_exporter.py
    resource_exporter.py
    slicer.py
    zipper.py
  ui/
    main_window.py
    layer_tree_model.py
    preview_view.py
tests/
fixtures/
creator-extension/
  package.json
  tsconfig.json
  source/
    main.ts
    importer.ts
    prefab-builder.ts
    asset-resolver.ts
requirements.md
psd-tools-app.spec
```

`ui/` 只负责交互和展示，不应直接实现 PSD 解析、坐标转换、切图或 zip 打包规则。
`creator-extension/` 只负责 Cocos Creator 内部导入、AssetDB 刷新、SpriteFrame 解析和 prefab 生成，不应放入 Python 代码。

## 核心领域规则
解析后的图层必须归一化为 `LayerNode`，至少保留 `layer_id`、`original_name`、`current_name`、`kind`、`visible`、`bbox`、`children`。内部逻辑始终使用 `layer_id` 作为稳定标识，避免重命名后丢失关联。

名称导出前必须清洗并全局去重。合法字符为 `a-z`、`A-Z`、`0-9`、`_`；非法字符替换为 `_`，连续 `_` 压缩，空名使用 `layer_001` 等兜底，冲突名追加数字后缀。

## Cocos 导出规则
JSON 文件固定命名为 `cocos_layout.json`，图片固定放入 `images/`。`elements` 使用递归树结构，不使用平铺结构。

类型推导规则：

- 名称以 `btn_` 或 `btn-` 开头时导出为 `button`。
- `kind` 为 `pixel`、`smartobject`、`shape`、`text` 时导出为 `sprite`。
- 其他节点导出为 `node`。

`button` 优先级高于 `sprite`。只有实际产出 PNG 的节点才写入 `image_file`，且 JSON 必须引用最终真实文件名。

坐标转换只在桌面端导出阶段完成：PSD 左上原点、Y 向下；Cocos 中心原点、Y 向上。Creator 扩展读取 `cocos_position` 时不要再次翻转坐标。

## Cocos Creator 3.x 扩展约定
生成 prefab 的推荐方式是在 Cocos Creator 3.x 内实现编辑器扩展，读取桌面工具导出的资源包并调用 Creator 编辑器能力生成节点树和 prefab。

不要在 Python 端直接手写 `.prefab` 或 `.meta` 文件。Creator 的 prefab 序列化、UUID、SpriteFrame 引用和 `.meta` 内容与具体版本强相关，离线拼接风险高。

扩展应将资源导入到类似 `assets/psd_generated/<psd_name>/` 的独立目录，刷新 AssetDB 后再解析 SpriteFrame 引用，并递归生成 `Node + UITransform`、`Sprite`、`Button`。首版只要求支持 `node`、`sprite`、`button`。

允许在当前仓库内开发 `creator-extension/`，但它必须是独立 Node/TypeScript 工程。调试时可以复制或软链接到 Cocos 项目的 `extensions/psd-tools-importer/`。不要提交 `node_modules/`、`dist/`、Creator 本地缓存或测试项目业务资源。

## 开发命令
常用命令：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
PYTHONPATH=src python -m psd_tools_app.main
PYTHONPATH=src python -m psd_tools_app.cli fixtures/1.psd /tmp/export.zip
pytest
ruff check .
ruff format .
pyinstaller -y psd-tools-app.spec
```

Windows 使用对应的虚拟环境激活命令，例如 `.venv\Scripts\activate`。macOS 打包产物位于 `dist/PSD Tools.app`。

Creator 扩展命令应在 `creator-extension/` 内执行，例如：

```bash
cd creator-extension
npm install
npm run build
```

如果后续增加同步脚本，命令应明确目标 Cocos 测试项目路径，并避免覆盖用户项目业务资源。

## 测试规范
使用 `pytest`。优先覆盖名称清洗、冲突去重、PSD bbox 到 Cocos 坐标转换、递归 JSON 结构、类型推导、`image_file` 规则、zip 包结构和真实 PSD 集成导出。

测试文件命名为 `test_<feature>.py`，测试函数命名为 `test_<behavior>()`。真实 PSD fixture 必须小、脱敏、可提交；商业 PSD 或大体积素材不要入库。

## 代码风格
使用 4 空格缩进、UTF-8、`snake_case` 模块和函数、`PascalCase` 类名、`UPPER_SNAKE_CASE` 常量。保持模块职责小而清晰。

解析、命名、坐标转换、切图和打包逻辑必须可在不启动 Qt UI 的情况下测试。UI 代码只调用 `core/` 中的高层服务。

## 仓库卫生与安全
不要提交虚拟环境、构建产物、导出 zip、本地缓存、商业 PSD 或敏感素材。`build/`、`dist/`、本地导出目录应保持未跟踪。

同时不要提交 `creator-extension/node_modules/`、`creator-extension/dist/`、Creator 自动生成缓存或测试 Cocos 项目的业务资源。

编辑时保护用户改动，不要重置或回滚无关文件。如果改动会影响导出 JSON schema、文件名、坐标或 Creator 兼容性，先确认需求。

## 提交与 PR
提交信息使用简洁祈使句，例如 `Add prefab import requirements`、`Fix preview zoom behavior`。每个提交聚焦单一改动。

PR 应包含变更摘要、修改原因、测试结果；涉及 UI、导出结构或 prefab 生成时，附截图、示例 zip 结构或 Creator 验证说明。
