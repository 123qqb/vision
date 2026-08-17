from PyQt5.QtCore import QLineF
from PyQt5.QtGui import QColor, QPen
from PyQt5.QtWidgets import QGraphicsLineItem, QGraphicsItem


class ConnectionItem(QGraphicsLineItem):
    def __init__(self, source_node, target_node):
        super().__init__()
        self.source_node = source_node
        self.target_node = target_node
        self.setFlags(QGraphicsItem.ItemIsSelectable)
        self.setZValue(-1)
        self.update_position()

    def update_position(self):
        start = self.source_node.output_scene_position()
        end = self.target_node.input_scene_position()
        self.setLine(QLineF(start, end))
        color = QColor("#31a8ff") if self.isSelected() else QColor("#8b949e")
        self.setPen(QPen(color, 2))

    def paint(self, painter, option, widget=None):
        self.update_position()
        super().paint(painter, option, widget)
