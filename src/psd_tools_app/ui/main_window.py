from __future__ import annotations

from pathlib import Path

from psd_tools_app.core.cocos_exporter import ExportOptions
from psd_tools_app.core.errors import PsdToolsAppError
from psd_tools_app.core.layer_model import LayerNode
from psd_tools_app.core.naming import apply_batch_rename, normalize_tree_names
from psd_tools_app.core.parser import ParsedPsd, parse_psd
from psd_tools_app.core.resource_exporter import export_resource_package
from psd_tools_app.core.slicer import PsdToolsLayerImageProvider


def run_app() -> int:
    from PySide6.QtWidgets import QApplication

    app = QApplication([])
    window = MainWindow()
    window.resize(1180, 760)
    window.show()
    return app.exec()


class MainWindow:
    def __init__(self) -> None:
        from PySide6.QtWidgets import (
            QCheckBox,
            QFileDialog,
            QFormLayout,
            QGroupBox,
            QHBoxLayout,
            QLabel,
            QLineEdit,
            QMainWindow,
            QPushButton,
            QSplitter,
            QStatusBar,
            QTreeView,
            QVBoxLayout,
            QWidget,
        )

        from psd_tools_app.ui.preview_view import PreviewView

        self._qt_window = QMainWindow()
        self._qt_window.setWindowTitle("PSD Tools")
        self._parsed: ParsedPsd | None = None
        self._refreshing_tree = False

        self.open_button = QPushButton("打开 PSD")
        self.open_button.clicked.connect(self._open_psd)
        self.export_button = QPushButton("导出资源包")
        self.export_button.setEnabled(False)
        self.export_button.clicked.connect(self._export_package)
        self.prefix_input = QLineEdit()
        self.suffix_input = QLineEdit()
        self.replace_from_input = QLineEdit()
        self.replace_to_input = QLineEdit()
        self.selected_only_checkbox = QCheckBox("仅当前节点")
        self.export_hidden_layers_checkbox = QCheckBox("导出隐藏图层")
        self.batch_rename_button = QPushButton("应用批量重命名")
        self.batch_rename_button.setEnabled(False)
        self.batch_rename_button.clicked.connect(self._apply_batch_rename)
        self.tree_view = QTreeView()
        self._configure_tree_view()
        self.preview_view = PreviewView()
        self.preview_view.install_wheel_zoom()
        self.preview_view.set_zoom_changed_callback(self._set_zoom_label)
        self.zoom_out_button = QPushButton("-")
        self.zoom_out_button.clicked.connect(self._zoom_out)
        self.zoom_in_button = QPushButton("+")
        self.zoom_in_button.clicked.connect(self._zoom_in)
        self.reset_zoom_button = QPushButton("100%")
        self.reset_zoom_button.clicked.connect(self._reset_zoom)
        self.fit_preview_button = QPushButton("适应窗口")
        self.fit_preview_button.clicked.connect(self._fit_preview)
        self.zoom_label = QLabel("100%")

        rename_group = QGroupBox("批量重命名")
        rename_layout = QFormLayout(rename_group)
        rename_layout.addRow("前缀", self.prefix_input)
        rename_layout.addRow("后缀", self.suffix_input)
        rename_layout.addRow("替换", self.replace_from_input)
        rename_layout.addRow("替换为", self.replace_to_input)
        rename_layout.addRow(self.selected_only_checkbox)
        rename_layout.addRow(self.batch_rename_button)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.addWidget(self.open_button)
        left_layout.addWidget(self.export_button)
        left_layout.addWidget(self.export_hidden_layers_checkbox)
        left_layout.addWidget(rename_group)
        left_layout.addWidget(self.tree_view, 1)

        preview_tools = QWidget()
        preview_tools_layout = QHBoxLayout(preview_tools)
        preview_tools_layout.setContentsMargins(0, 0, 0, 0)
        preview_tools_layout.addWidget(self.zoom_out_button)
        preview_tools_layout.addWidget(self.reset_zoom_button)
        preview_tools_layout.addWidget(self.zoom_in_button)
        preview_tools_layout.addWidget(self.fit_preview_button)
        preview_tools_layout.addWidget(self.zoom_label)
        preview_tools_layout.addStretch(1)

        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.addWidget(preview_tools)
        right_layout.addWidget(self.preview_view.widget, 1)

        splitter = QSplitter()
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setSizes([360, 820])
        splitter.setStretchFactor(1, 1)

        self._qt_window.setCentralWidget(splitter)
        self._qt_window.setStatusBar(QStatusBar())
        self._file_dialog = QFileDialog

    def resize(self, width: int, height: int) -> None:
        self._qt_window.resize(width, height)

    def show(self) -> None:
        self._qt_window.show()

    def _configure_tree_view(self) -> None:
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QAbstractItemView

        self.tree_view.setUniformRowHeights(True)
        self.tree_view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.tree_view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.tree_view.setHorizontalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tree_view.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tree_view.setMinimumWidth(300)

    def _open_psd(self) -> None:
        filename, _ = self._file_dialog.getOpenFileName(
            self._qt_window,
            "打开 PSD",
            str(Path.home()),
            "Photoshop Document (*.psd)",
        )
        if not filename:
            return

        try:
            self._parsed = parse_psd(filename)
        except PsdToolsAppError as exc:
            self._qt_window.statusBar().showMessage(str(exc), 8000)
            return

        self._set_layer_tree_model()
        if self._parsed.preview_image is not None:
            self.preview_view.set_image(self._parsed.preview_image)
        self.export_button.setEnabled(True)
        self.batch_rename_button.setEnabled(True)
        self._qt_window.statusBar().showMessage("PSD 解析完成", 5000)

    def _set_layer_tree_model(self) -> None:
        from psd_tools_app.ui.layer_tree_model import build_layer_tree_model

        if self._parsed is None:
            return

        self._refreshing_tree = True
        model = build_layer_tree_model(self._parsed.roots)
        model.itemChanged.connect(self._on_layer_item_changed)
        self.tree_view.setModel(model)
        self.tree_view.header().setStretchLastSection(False)
        self.tree_view.resizeColumnToContents(0)
        self.tree_view.resizeColumnToContents(1)
        self.tree_view.resizeColumnToContents(2)
        self.tree_view.expandToDepth(1)
        self._refreshing_tree = False

    def _on_layer_item_changed(self, item) -> None:
        if self._refreshing_tree or self._parsed is None or item.column() != 0:
            return

        from PySide6.QtCore import Qt

        node = item.data(Qt.ItemDataRole.UserRole)
        if node is None:
            return

        node.current_name = item.text()
        reports = normalize_tree_names(self._parsed.roots)
        changed_count = sum(report.changed for report in reports)
        self._set_layer_tree_model()
        if changed_count:
            self._qt_window.statusBar().showMessage(
                f"名称已自动清洗或去重，共修正 {changed_count} 处",
                5000,
            )
        else:
            self._qt_window.statusBar().showMessage("图层名称已更新", 3000)

    def _apply_batch_rename(self) -> None:
        if self._parsed is None:
            self._qt_window.statusBar().showMessage("请先打开 PSD 文件", 5000)
            return

        targets = self._selected_rename_targets()
        apply_batch_rename(
            targets,
            prefix=self.prefix_input.text(),
            suffix=self.suffix_input.text(),
            replace_from=self.replace_from_input.text(),
            replace_to=self.replace_to_input.text(),
        )
        reports = normalize_tree_names(self._parsed.roots)
        changed_count = sum(report.changed for report in reports)
        self._set_layer_tree_model()
        self._qt_window.statusBar().showMessage(
            f"批量重命名完成，作用 {len(targets)} 个节点，自动修正 {changed_count} 处",
            6000,
        )

    def _selected_rename_targets(self) -> list[LayerNode]:
        if self._parsed is None:
            return []

        node = self._current_layer_node()
        if node is None:
            return [layer for root in self._parsed.roots for layer in root.walk()]
        if self.selected_only_checkbox.isChecked():
            return [node]
        return list(node.walk())

    def _current_layer_node(self) -> LayerNode | None:
        from PySide6.QtCore import Qt

        index = self.tree_view.currentIndex()
        if not index.isValid():
            return None

        model = self.tree_view.model()
        name_index = model.index(index.row(), 0, index.parent())
        item = model.itemFromIndex(name_index)
        if item is None:
            return None
        return item.data(Qt.ItemDataRole.UserRole)

    def _export_package(self) -> None:
        if self._parsed is None:
            self._qt_window.statusBar().showMessage("请先打开 PSD 文件", 5000)
            return

        filename, _ = self._file_dialog.getSaveFileName(
            self._qt_window,
            "导出资源包",
            str(Path.home() / "export.zip"),
            "Zip Archive (*.zip)",
        )
        if not filename:
            return
        if not filename.lower().endswith(".zip"):
            filename = f"{filename}.zip"

        try:
            result = export_resource_package(
                self._parsed.roots,
                canvas=self._parsed.canvas,
                psd_path=self._parsed.path,
                zip_path=filename,
                image_provider=PsdToolsLayerImageProvider(),
                options=ExportOptions(
                    export_hidden_layers=self.export_hidden_layers_checkbox.isChecked(),
                ),
            )
        except PsdToolsAppError as exc:
            self._qt_window.statusBar().showMessage(str(exc), 8000)
            return

        self._qt_window.statusBar().showMessage(f"导出完成: {result.zip_path}", 8000)

    def _zoom_in(self) -> None:
        self.preview_view.zoom_in()

    def _zoom_out(self) -> None:
        self.preview_view.zoom_out()

    def _reset_zoom(self) -> None:
        self.preview_view.reset_zoom()

    def _fit_preview(self) -> None:
        self.preview_view.fit_to_view()

    def _set_zoom_label(self, zoom_percent: int) -> None:
        self.zoom_label.setText(f"{zoom_percent}%")
