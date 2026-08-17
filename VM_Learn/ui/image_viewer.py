import cv2

from PyQt5.QtCore import Qt, QRect, pyqtSignal
from PyQt5.QtGui import QImage, QPixmap, QPainter, QPen, QColor
from PyQt5.QtWidgets import QLabel, QSizePolicy


class ImageViewer(QLabel):
    roi_selected = pyqtSignal(tuple)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAlignment(Qt.AlignCenter)
        self.setStyleSheet("background:#111;")
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.original = None
        self.scale_factor = 1.0
        self.offset_x = 0
        self.offset_y = 0
        self.dragging = False
        self.roi_mode = False
        self.roi_start = None
        self.roi_end = None

    def set_image(self, image):
        self.original = image.copy()
        self.scale_factor = min(
            self.width() / max(1, image.shape[1]),
            self.height() / max(1, image.shape[0]),
        )
        self.scale_factor = max(0.05, self.scale_factor)
        self.offset_x = 0
        self.offset_y = 0
        self.update()

    def enable_roi(self, enabled=True):
        self.roi_mode = enabled
        self.roi_start = None
        self.roi_end = None
        self.setCursor(Qt.CrossCursor if enabled else Qt.ArrowCursor)

    def image_point(self, widget_point):
        if self.original is None:
            return 0, 0
        shown_w = self.original.shape[1] * self.scale_factor
        shown_h = self.original.shape[0] * self.scale_factor
        left = (self.width() - shown_w) / 2 + self.offset_x
        top = (self.height() - shown_h) / 2 + self.offset_y
        x = int((widget_point.x() - left) / self.scale_factor)
        y = int((widget_point.y() - top) / self.scale_factor)
        x = max(0, min(x, self.original.shape[1] - 1))
        y = max(0, min(y, self.original.shape[0] - 1))
        return x, y

    def wheelEvent(self, event):
        if self.original is None:
            return
        factor = 1.15 if event.angleDelta().y() > 0 else 1 / 1.15
        self.scale_factor = max(
            0.05, min(20.0, self.scale_factor * factor)
        )
        self.update()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and self.roi_mode:
            self.roi_start = event.pos()
            self.roi_end = event.pos()
            self.update()
        elif event.button() in (Qt.LeftButton, Qt.MiddleButton):
            self.dragging = True
            self.last_mouse = event.pos()

    def mouseMoveEvent(self, event):
        if self.roi_mode and self.roi_start is not None:
            self.roi_end = event.pos()
            self.update()
        elif self.dragging:
            delta = event.pos() - self.last_mouse
            self.offset_x += delta.x()
            self.offset_y += delta.y()
            self.last_mouse = event.pos()
            self.update()

    def mouseReleaseEvent(self, event):
        if self.roi_mode and self.roi_start is not None:
            p1 = self.image_point(self.roi_start)
            p2 = self.image_point(event.pos())
            x = min(p1[0], p2[0])
            y = min(p1[1], p2[1])
            w = abs(p2[0] - p1[0])
            h = abs(p2[1] - p1[1])
            self.roi_mode = False
            self.setCursor(Qt.ArrowCursor)
            if w > 1 and h > 1:
                self.roi_selected.emit((x, y, w, h))
            self.update()
        self.dragging = False

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.original is None:
            return
        image = self.original
        if len(image.shape) == 2:
            qimage = QImage(
                image.data,
                image.shape[1],
                image.shape[0],
                image.strides[0],
                QImage.Format_Grayscale8,
            )
        else:
            rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            qimage = QImage(
                rgb.data,
                rgb.shape[1],
                rgb.shape[0],
                rgb.strides[0],
                QImage.Format_RGB888,
            )
        width = int(image.shape[1] * self.scale_factor)
        height = int(image.shape[0] * self.scale_factor)
        pixmap = QPixmap.fromImage(qimage).scaled(
            width, height, Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        left = int((self.width() - width) / 2 + self.offset_x)
        top = int((self.height() - height) / 2 + self.offset_y)
        painter = QPainter(self)
        painter.drawPixmap(left, top, pixmap)
        if self.roi_start is not None and self.roi_end is not None:
            painter.setPen(QPen(QColor("#00ff66"), 2))
            painter.drawRect(QRect(
                self.roi_start, self.roi_end
            ).normalized())
