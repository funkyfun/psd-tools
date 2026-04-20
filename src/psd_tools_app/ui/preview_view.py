from __future__ import annotations


def pil_image_to_pixmap(image):
    from PySide6.QtGui import QImage, QPixmap

    rgba = image.convert("RGBA")
    width, height = rgba.size
    data = rgba.tobytes("raw", "RGBA")
    qimage = QImage(data, width, height, QImage.Format.Format_RGBA8888)
    return QPixmap.fromImage(qimage.copy())


class PreviewView:
    MIN_ZOOM = 0.05
    MAX_ZOOM = 8.0
    ZOOM_STEP = 1.2

    def __init__(self) -> None:
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QGraphicsScene, QGraphicsView

        self._view = QGraphicsView()
        self._scene = QGraphicsScene(self._view)
        self._view.setScene(self._scene)
        self._view.setBackgroundBrush(Qt.GlobalColor.darkGray)
        self._view.setDragMode(QGraphicsView.DragMode.ScrollHandDrag)
        self._view.setTransformationAnchor(QGraphicsView.ViewportAnchor.AnchorUnderMouse)
        self._view.setResizeAnchor(QGraphicsView.ViewportAnchor.AnchorViewCenter)
        self._view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self._view.setMinimumWidth(520)

        self._pixmap_item = None
        self._zoom = 1.0
        self._zoom_changed = None
        self._set_placeholder("请选择一个 PSD 文件")

    @property
    def widget(self):
        return self._view

    @property
    def zoom_percent(self) -> int:
        return round(self._zoom * 100)

    def set_zoom_changed_callback(self, callback) -> None:
        self._zoom_changed = callback

    def set_image(self, image) -> None:
        self._scene.clear()
        self._pixmap_item = self._scene.addPixmap(pil_image_to_pixmap(image))
        self._scene.setSceneRect(self._pixmap_item.boundingRect())
        self.reset_zoom()

    def zoom_in(self) -> None:
        self.set_zoom(self._zoom * self.ZOOM_STEP)

    def zoom_out(self) -> None:
        self.set_zoom(self._zoom / self.ZOOM_STEP)

    def reset_zoom(self) -> None:
        self.set_zoom(1.0)

    def fit_to_view(self) -> None:
        if self._pixmap_item is None:
            return

        from PySide6.QtCore import Qt

        self._view.fitInView(self._pixmap_item, Qt.AspectRatioMode.KeepAspectRatio)
        self._zoom = self._view.transform().m11()
        self._emit_zoom_changed()

    def set_zoom(self, zoom: float) -> None:
        next_zoom = max(self.MIN_ZOOM, min(self.MAX_ZOOM, zoom))
        self._zoom = next_zoom
        self._view.resetTransform()
        self._view.scale(next_zoom, next_zoom)
        self._emit_zoom_changed()

    def install_wheel_zoom(self) -> None:
        self._view.wheelEvent = self._wheel_event

    def _wheel_event(self, event) -> None:
        from PySide6.QtCore import Qt

        if event.modifiers() & Qt.KeyboardModifier.ControlModifier:
            if event.angleDelta().y() > 0:
                self.zoom_in()
            else:
                self.zoom_out()
            event.accept()
            return
        type(self._view).wheelEvent(self._view, event)

    def _set_placeholder(self, text: str) -> None:
        self._scene.clear()
        placeholder = self._scene.addText(text)
        self._scene.setSceneRect(placeholder.boundingRect())
        self._pixmap_item = None

    def _emit_zoom_changed(self) -> None:
        if self._zoom_changed is not None:
            self._zoom_changed(self.zoom_percent)
