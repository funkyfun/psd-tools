# Repository Guidelines

## Project Goal
This repository builds a cross-platform desktop tool for PSD-to-Cocos asset export. The MVP must let users open one PSD file, inspect the layer tree, preview the full canvas, rename layers, validate names, slice visible layers to PNG, and export a zip containing `cocos_layout.json` plus an `images/` directory.

Use `requirements.md` as the product source of truth. If implementation details conflict with the requirements, update or clarify the requirements before changing behavior.

## Technology Stack
The default stack is Python-first:

- `Python + PySide6/Qt` for the desktop application.
- `psd-tools` for PSD parsing, layer tree extraction, compositing, and layer pixel access.
- `Pillow` for preview generation, PNG cropping/encoding, and image writes.
- Python stdlib `zipfile` for final zip packaging.
- `dataclasses` or `pydantic` for internal models such as `LayerNode`, export config, and Cocos JSON payloads.
- `PyInstaller` for desktop packaging.

Do not introduce Electron, React, Tauri, or a web frontend unless the requirements are explicitly changed.

## Suggested Project Structure
Keep UI, domain logic, and export logic separated:

```text
src/
  psd_tools_app/
    main.py
    ui/
      main_window.py
      layer_tree_model.py
      preview_view.py
    core/
      layer_model.py
      parser.py
      naming.py
      cocos_exporter.py
      slicer.py
      zipper.py
      errors.py
tests/
  test_naming.py
  test_cocos_exporter.py
  test_coordinates.py
fixtures/
  README.md
```

`ui/` should call high-level services from `core/`. Avoid putting PSD parsing, coordinate conversion, or file export rules directly inside Qt widgets.

## Core Domain Rules
Every parsed node should be normalized into an internal `LayerNode`-like model with at least:

- `layerId`
- `originalName`
- `currentName`
- `kind`
- `visible`
- `bbox`
- `children`

Use `layerId` as the stable internal identity. `currentName` is user-editable and may be cleaned or deduplicated.

The MVP supports ordinary layers, groups, text layers, Shape, and Smart Object basic metadata. Masks, clipping groups, layer effects, and Adjustment Layers may be parsed and displayed, but export does not need full Photoshop fidelity. Warn users before export when unsupported PSD features may affect output.

## Naming Rules
Layer names must be globally unique within the current project.

Valid exported names use only `a-z`, `A-Z`, `0-9`, and `_`. Replace spaces, Chinese characters, hyphens, dots, and other invalid characters with `_`; collapse repeated `_`; trim leading/trailing `_`; generate fallback names such as `layer_001` for empty results.

Resolve conflicts by appending numeric suffixes like `name_1` and `name_2`. Surface automatic cleanup and suffixing in the UI so users are not surprised by exported filenames.

Batch rename must support prefix, suffix, and text replacement. The default scope is the selected node and its subtree, with an option to apply only to selected nodes.

## Cocos JSON Export
Always export the JSON file as `cocos_layout.json`.

`elements` is a recursive root-node array, not a flat list. For MVP, `id` and `name` both use the final cleaned `currentName`.

Type inference:

- `button` when the cleaned name starts with `btn_` or the original/current name starts with `btn-`.
- `sprite` when `kind` is one of `pixel`, `smartobject`, `shape`, or `text`.
- `node` otherwise.

`button` takes priority over `sprite`. Only nodes that actually produce PNG files should include `image_file`, with paths like `images/<name>.png`. Include `children` only when a node has exported child nodes.

Coordinate conversion is based on PSD `bbox=[x1,y1,x2,y2]`:

```text
center_x = (x1 + x2) / 2
center_y = (y1 + y2) / 2
cocos_abs_x = center_x - canvas_width / 2
cocos_abs_y = canvas_height / 2 - center_y
local_x = cocos_abs_x - parent_cocos_abs_x
local_y = cocos_abs_y - parent_cocos_abs_y
```

Use the exported tree parent as the local coordinate parent. If an intermediate PSD node is not exported, position children relative to the nearest exported ancestor. `cocos_anchor` is fixed to `{ "x": 0.5, "y": 0.5 }` for MVP.

## Slicing And Packaging
Default slicing exports all visible `sprite` nodes to PNG. Groups are structural by default and should not be exported as merged images unless the optional “only export groups” mode is implemented.

If “skip text layers” is enabled, keep text nodes in the structure but do not write `image_file`. If text layers are not skipped, rasterize them as sprites.

Before writing images, run a final filename dedupe pass to prevent overwrites. The final JSON must reference the actual filenames written to `images/`.

Export flow:

```text
choose save path
create temporary export directory
write cocos_layout.json
write images/*.png
package zip
clean temporary files when safe
```

Use an all-or-nothing export policy for key failures: if parsing, slicing, JSON writing, or zip packaging fails, do not produce a final zip. Keep the editing session intact so the user can fix issues and retry.

## UI Expectations
MVP UI should include:

- PSD open flow with `.psd` extension validation and a 200MB recommended limit.
- Left-side tree view for all parsed layers, including hidden layers and empty groups.
- Right-side full-canvas preview with basic zoom and pan.
- Single-layer rename and batch rename controls.
- Real-time naming validation and visible notices for automatic cleanup.
- Export button with progress/loading state and readable errors.

Use `QTreeView` or equivalent model/view APIs for the layer tree, and `QGraphicsView` or equivalent for preview zoom/pan. Keep long-running parsing and export work off the UI thread.

## Testing
Use `pytest` for unit and integration tests. Prioritize tests for:

- Name cleaning and conflict suffixing.
- PSD bbox to Cocos coordinate conversion.
- Recursive JSON export shape.
- Type inference for `button`, `sprite`, and `node`.
- `image_file` inclusion rules.
- Zip package structure.
- Cross-platform path handling.

Fixtures must be small, sanitized, and safe to commit. Do not commit commercial PSDs. If real PSD files are too large or sensitive, use synthetic models for unit tests and keep integration fixtures minimal.

## Development Commands
Keep command entry points simple and reproducible. Recommended commands once project files exist:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m psd_tools_app.main
pytest
ruff check .
ruff format .
pyinstaller psd-tools.spec
```

On Windows, use the platform-appropriate virtual environment activation command. Document any changed commands in `README.md`.

## Code Style
Use Python conventions: 4-space indentation, UTF-8, `snake_case` modules/functions, `PascalCase` classes, and `UPPER_SNAKE_CASE` constants. Prefer small modules with clear responsibilities.

Keep parsing, naming, coordinate conversion, slicing, and zip packaging deterministic and testable without launching the Qt UI. UI code should translate user actions into calls to these core services.

## Safety And Repository Hygiene
Do not commit virtual environments, build outputs, local exports, generated zip files, or sensitive PSD assets. Keep export destinations user-selected or temporary; do not hard-code local machine paths.

When editing this repository, preserve user changes. Do not reset or revert unrelated work. If a requirement is ambiguous and affects exported JSON or file output compatibility, ask for clarification before implementing.

## Commit And PR Guidance
Use concise imperative commit messages such as `Add layer naming rules` or `Implement Cocos coordinate export`.

Pull requests should include the change summary, reason, test evidence, and screenshots or sample export structure when UI or exported assets change.
