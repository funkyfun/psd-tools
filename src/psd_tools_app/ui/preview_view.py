from __future__ import annotations


def pil_image_to_pixmap(image):
    from PySide6.QtGui import QImage, QPixmap

    rgba = image.convert("RGBA")
    width, height = rgba.size
    data = rgba.tobytes("raw", "RGBA")
    qimage = QImage(data, width, height, QImage.Format.Format_RGBA8888)
    return QPixmap.fromImage(qimage.copy())
