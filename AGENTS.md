# Repository Guidelines

## 项目结构与模块组织
本仓库用于开发一个支持 macOS 和 Windows 的跨平台桌面应用，核心能力包括解析 PSD 文件生成结构化 JSON、导出图片资源以及一键切图。建议将桌面应用入口放在 `src/`，PSD 解析与导出逻辑放在 `src/core/`，界面代码放在 `src/ui/`，平台相关适配放在 `src/platform/`。测试代码放在 `tests/`，脱敏后的 PSD 示例文件放在 `fixtures/`。

## 构建、测试与开发命令
当前仓库尚未固定技术栈，但贡献者应保持命令入口简洁且统一，至少覆盖本地开发、测试和打包验证：

- `python -m venv .venv && source .venv/bin/activate`：创建并激活本地虚拟环境。
- `pip install -r requirements.txt`：安装解析、导出和测试依赖。
- `pytest`：运行单元测试与集成测试。
- `ruff check .` 与 `ruff format .`：执行静态检查与代码格式化。
- `python -m src.main`：在入口文件存在后启动桌面应用。

如果后续改用 Electron、Tauri 或其他桌面运行时，请在 `README.md` 中补充对应的开发与打包命令，并确保 macOS 与 Windows 都可复现。

## 代码风格与命名规范
在未切换技术方向前，默认采用 Python 约定。统一使用 4 个空格缩进、UTF-8 编码，并保持单个模块职责清晰。模块名使用 `snake_case`，类名使用 `PascalCase`，常量使用 `UPPER_SNAKE_CASE`。PSD 领域模型、JSON 序列化、资源导出流程应拆分为独立模块，避免将 UI 逻辑与解析逻辑混写。

## 测试规范
新增测试统一使用 `pytest`。测试文件命名为 `test_<feature>.py`，测试函数命名为 `test_<behavior>()`。重点覆盖 PSD 解析边界情况、图层树转 JSON、切图命名规则以及跨平台文件路径处理。测试用 PSD 应保持体积小、内容脱敏、可稳定复现，优先保障核心解析链路和资源导出链路的覆盖质量。

## 提交与合并请求规范
当前工作区没有可参考的 Git 历史，提交信息请使用简洁的祈使句风格，例如 `Add PSD metadata parser` 或 `Fix layer export error`。每次提交应聚焦单一改动，便于审查。Pull Request 需要包含变更摘要、修改原因、测试依据（例如 `pytest` 结果），若涉及界面或导出结果变化，应附上截图或示例输出。

## 配置与安全说明
不要提交商业 PSD 源文件、密钥或本地虚拟环境。测试示例素材仅在必要时放入 `fixtures/`，并确保已经脱敏且体积可控。导出目录应做成可配置项，避免硬编码 macOS 或 Windows 的本地路径，确保两端行为一致。
