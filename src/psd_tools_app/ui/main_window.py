from __future__ import annotations

from pathlib import Path

from psd_tools_app.core.cocos_exporter import ExportOptions
from psd_tools_app.core.errors import PsdToolsAppError
from psd_tools_app.core.naming import normalize_tree_names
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
            QFileDialog,
            QLabel,
            QMainWindow,
            QPushButton,
            QSplitter,
            QStatusBar,
            QTreeView,
            QVBoxLayout,
            QWidget,
        )

        self._qt_window = QMainWindow()
        self._qt_window.setWindowTitle("PSD Tools")
        self._parsed: ParsedPsd | None = None
        self._refreshing_tree = False

        self.open_button = QPushButton("打开 PSD")
        self.open_button.clicked.connect(self._open_psd)
        self.export_button = QPushButton("导出资源包")
        self.export_button.setEnabled(False)
        self.export_button.clicked.connect(self._export_package)
        self.tree_view = QTreeView()
        self.preview_label = QLabel("请选择一个 PSD 文件")
        self.preview_label.setMinimumWidth(520)
        self.preview_label.setScaledContents(True)

        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.addWidget(self.open_button)
        left_layout.addWidget(self.export_button)
        left_layout.addWidget(self.tree_view)

        splitter = QSplitter()
        splitter.addWidget(left)
        splitter.addWidget(self.preview_label)
        splitter.setStretchFactor(1, 1)

        self._qt_window.setCentralWidget(splitter)
        self._qt_window.setStatusBar(QStatusBar())
        self._file_dialog = QFileDialog

    def resize(self, width: int, height: int) -> None:
        self._qt_window.resize(width, height)

    def show(self) -> None:
        self._qt_window.show()

    def _open_psd(self) -> None:
        from psd_tools_app.ui.preview_view import pil_image_to_pixmap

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
            self.preview_label.setPixmap(pil_image_to_pixmap(self._parsed.preview_image))
        self.export_button.setEnabled(True)
        self._qt_window.statusBar().showMessage("PSD 解析完成", 5000)

    def _set_layer_tree_model(self) -> None:
        from psd_tools_app.ui.layer_tree_model import build_layer_tree_model

        if self._parsed is None:
            return

        self._refreshing_tree = True
        model = build_layer_tree_model(self._parsed.roots)
        model.itemChanged.connect(self._on_layer_item_changed)
        self.tree_view.setModel(model)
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
                options=ExportOptions(),
            )
        except PsdToolsAppError as exc:
            self._qt_window.statusBar().showMessage(str(exc), 8000)
            return

        self._qt_window.statusBar().showMessage(f"导出完成: {result.zip_path}", 8000)
