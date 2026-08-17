from PyQt5.QtCore import Qt, pyqtSignal, QPointF
from PyQt5.QtGui import QColor, QPen, QPainter
from PyQt5.QtWidgets import QGraphicsScene, QGraphicsView

from .toolbox import MIME_TYPE
from .flow_node import NodeItem
from .flow_connection import ConnectionItem


class FlowScene(QGraphicsScene):
    node_selected = pyqtSignal(object)
    node_added = pyqtSignal(object)

    def __init__(self, registry, parent=None):
        super().__init__(parent)
        self.registry = registry
        self.nodes = {}
        self.connections = []
        self.setSceneRect(-3000, -3000, 6000, 6000)

    def add_module(self, module_type, position):
        module = self.registry.create(module_type)
        node = NodeItem(module, self)
        node.setPos(position)
        self.addItem(node)
        self.nodes[module.module_id] = node
        self.node_added.emit(node)
        return node

    def add_existing_module(self, module, position):
        node = NodeItem(module, self)
        node.setPos(QPointF(float(position[0]), float(position[1])))
        self.addItem(node)
        self.nodes[module.module_id] = node
        return node

    def connect_nodes(self, source, target):
        if source is target:
            return
        for connection in self.connections:
            if (
                connection.source_node is source
                and connection.target_node is target
            ):
                return
        item = ConnectionItem(source, target)
        self.addItem(item)
        self.connections.append(item)
        source.connections.append(item)
        target.connections.append(item)

    def delete_connection(self, connection):
        if connection in self.connections:
            self.connections.remove(connection)
        for node in (connection.source_node, connection.target_node):
            if connection in node.connections:
                node.connections.remove(connection)
        self.removeItem(connection)

    def delete_node(self, node):
        for connection in list(node.connections):
            self.delete_connection(connection)
        self.nodes.pop(node.module.module_id, None)
        self.removeItem(node)

    def clear_flow(self):
        self.clear()
        self.nodes.clear()
        self.connections.clear()

    def connection_data(self):
        return [{
            "source": item.source_node.module.module_id,
            "source_port": "输出",
            "target": item.target_node.module.module_id,
            "target_port": "输入",
        } for item in self.connections]


class FlowView(QGraphicsView):
    def __init__(self, scene, parent=None):
        super().__init__(scene, parent)
        self.flow_scene = scene
        self.setAcceptDrops(True)
        self.setRenderHint(QPainter.Antialiasing)
        self.setDragMode(QGraphicsView.RubberBandDrag)
        self.connection_source = None

    def drawBackground(self, painter, rect):
        painter.fillRect(rect, QColor("#d7d9dc"))
        painter.setPen(QPen(QColor("#b9bdc2"), 1))
        grid = 20
        left = int(rect.left()) - int(rect.left()) % grid
        top = int(rect.top()) - int(rect.top()) % grid
        x = left
        while x < rect.right():
            y = top
            while y < rect.bottom():
                painter.drawPoint(x, y)
                y += grid
            x += grid

    def dragEnterEvent(self, event):
        if event.mimeData().hasFormat(MIME_TYPE):
            event.acceptProposedAction()
        else:
            super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        if event.mimeData().hasFormat(MIME_TYPE):
            event.acceptProposedAction()
        else:
            super().dragMoveEvent(event)

    def dropEvent(self, event):
        if event.mimeData().hasFormat(MIME_TYPE):
            module_type = bytes(
                event.mimeData().data(MIME_TYPE)
            ).decode("utf-8")
            position = self.mapToScene(event.pos())
            self.flow_scene.add_module(module_type, position)
            event.acceptProposedAction()
        else:
            super().dropEvent(event)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            item = self.itemAt(event.pos())
            node = item
            while node is not None and not isinstance(node, NodeItem):
                node = node.parentItem()
            if isinstance(node, NodeItem):
                local = node.mapFromScene(self.mapToScene(event.pos()))
                if local.x() > node.WIDTH - 20:
                    self.connection_source = node
                    event.accept()
                    return
        super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if self.connection_source is not None:
            item = self.itemAt(event.pos())
            target = item
            while target is not None and not isinstance(target, NodeItem):
                target = target.parentItem()
            if isinstance(target, NodeItem):
                local = target.mapFromScene(self.mapToScene(event.pos()))
                if local.x() < 20:
                    self.flow_scene.connect_nodes(
                        self.connection_source, target
                    )
            self.connection_source = None
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Delete:
            for item in list(self.scene().selectedItems()):
                if isinstance(item, ConnectionItem):
                    self.flow_scene.delete_connection(item)
                elif isinstance(item, NodeItem):
                    self.flow_scene.delete_node(item)
            return
        super().keyPressEvent(event)
