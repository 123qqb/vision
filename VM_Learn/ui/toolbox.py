from PyQt5.QtCore import Qt, QMimeData
from PyQt5.QtGui import QDrag
from PyQt5.QtWidgets import QTreeWidget, QTreeWidgetItem

MIME_TYPE = "application/x-vmlearn-module"


class Toolbox(QTreeWidget):
    def __init__(self, registry, parent=None):
        super().__init__(parent)
        self.registry = registry
        self.setHeaderLabel("算子库")
        self.setDragEnabled(True)
        self.populate()

    def populate(self):
        self.clear()
        order = [
            "图像源",
            "图像预处理",
            "定位",
            "测量",
            "检测",
            "通讯与输出",
        ]
        categories = self.registry.categories()
        for category in order:
            root = QTreeWidgetItem([category])
            root.setFlags(root.flags() & ~Qt.ItemIsDragEnabled)
            self.addTopLevelItem(root)
            for module_name in categories.get(category, []):
                item = QTreeWidgetItem([module_name])
                item.setData(0, Qt.UserRole, module_name)
                root.addChild(item)
            root.setExpanded(True)

    def startDrag(self, supported_actions):
        item = self.currentItem()
        if item is None:
            return
        module_type = item.data(0, Qt.UserRole)
        if not module_type:
            return
        mime = QMimeData()
        mime.setData(MIME_TYPE, module_type.encode("utf-8"))
        drag = QDrag(self)
        drag.setMimeData(mime)
        drag.exec_(Qt.CopyAction)
