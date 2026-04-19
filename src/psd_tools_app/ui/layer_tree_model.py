from __future__ import annotations

from psd_tools_app.core.layer_model import LayerNode


def build_layer_tree_model(roots: list[LayerNode]):
    from PySide6.QtGui import QStandardItem, QStandardItemModel

    model = QStandardItemModel()
    model.setHorizontalHeaderLabels(["图层", "类型", "可见", "BBox"])
    for root in roots:
        model.appendRow(_node_to_items(root))
    return model


def _node_to_items(node: LayerNode):
    from PySide6.QtGui import QStandardItem

    items = [
        QStandardItem(node.name),
        QStandardItem(node.kind),
        QStandardItem("是" if node.visible else "否"),
        QStandardItem(str(node.bbox.to_list())),
    ]
    for child in node.children:
        items[0].appendRow(_node_to_items(child))
    return items
