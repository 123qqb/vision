from PyQt5.QtCore import QRectF, QPointF
from PyQt5.QtGui import QColor, QBrush, QPen, QFont
from PyQt5.QtWidgets import (
    QGraphicsItem,
    QGraphicsRectItem,
    QGraphicsTextItem,
    QGraphicsEllipseItem,
    QMenu,
    QInputDialog,
)

CATEGORY_COLORS = {
    "图像源": "#268bd2",
    "图像预处理": "#2aa198",
    "定位": "#b58900",
    "测量": "#6c71c4",
    "检测": "#859900",
    "通讯与输出": "#d33682",
}


class NodeItem(QGraphicsRectItem):
    WIDTH = 170
    HEIGHT = 82

    def __init__(self, module, scene_owner):
        super().__init__(0, 0, self.WIDTH, self.HEIGHT)
        self.module = module
        self.scene_owner = scene_owner
        self.connections = []
        self.setFlags(
            QGraphicsItem.ItemIsMovable
            | QGraphicsItem.ItemIsSelectable
            | QGraphicsItem.ItemSendsGeometryChanges
        )
        self.setBrush(QBrush(QColor("#343940")))
        self.setPen(QPen(QColor("#68707a"), 1.5))

        self.header = QGraphicsRectItem(0, 0, self.WIDTH, 28, self)
        self.header.setBrush(QBrush(QColor(
            CATEGORY_COLORS.get(module.category, "#657b83")
        )))
        self.header.setPen(QPen(QColor("#00000000")))

        self.title = QGraphicsTextItem(module.name, self)
        self.title.setDefaultTextColor(QColor("white"))
        font = QFont("Microsoft YaHei", 9)
        font.setBold(True)
        self.title.setFont(font)
        self.title.setPos(8, 3)

        self.input_port = QGraphicsEllipseItem(-6, 48, 12, 12, self)
        self.input_port.setBrush(QBrush(QColor("#32b5ff")))
        self.output_port = QGraphicsEllipseItem(
            self.WIDTH - 6, 48, 12, 12, self
        )
        self.output_port.setBrush(QBrush(QColor("#54d169")))

        self.status = QGraphicsTextItem(module.module_type, self)
        self.status.setDefaultTextColor(QColor("#c7ccd1"))
        self.status.setPos(8, 40)

    def input_scene_position(self):
        return self.mapToScene(QPointF(0, 54))

    def output_scene_position(self):
        return self.mapToScene(QPointF(self.WIDTH, 54))

    def set_execution_state(self, state):
        colors = {
            "normal": "#68707a",
            "running": "#31a8ff",
            "error": "#ff4d4f",
            "success": "#52c41a",
        }
        self.setPen(QPen(QColor(colors.get(state, "#68707a")), 3))

    def itemChange(self, change, value):
        if change == QGraphicsItem.ItemPositionHasChanged:
            for connection in self.connections:
                connection.update_position()
        if change == QGraphicsItem.ItemSelectedHasChanged:
            self.setPen(QPen(
                QColor("#31a8ff" if value else "#68707a"),
                3 if value else 1.5,
            ))
            if value:
                self.scene_owner.node_selected.emit(self)
        return super().itemChange(change, value)

    def mouseDoubleClickEvent(self, event):
        name, ok = QInputDialog.getText(
            None, "模块重命名", "名称：", text=self.module.name
        )
        if ok and name.strip():
            self.module.name = name.strip()
            self.title.setPlainText(self.module.name)
        super().mouseDoubleClickEvent(event)

    def contextMenuEvent(self, event):
        menu = QMenu()
        rename_action = menu.addAction("重命名")
        delete_action = menu.addAction("删除节点")
        selected = menu.exec_(event.screenPos())
        if selected == rename_action:
            self.mouseDoubleClickEvent(event)
        elif selected == delete_action:
            self.scene_owner.delete_node(self)
