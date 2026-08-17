from collections import OrderedDict

from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFormLayout,
    QGroupBox,
    QScrollArea,
    QSpinBox,
    QDoubleSpinBox,
    QCheckBox,
    QComboBox,
    QLineEdit,
    QPushButton,
    QFileDialog,
    QTextBrowser,
)

ENUMS = {
    "采集模式": ["触发采集", "连续采集"],
    "阈值方式": ["手动", "OTSU自动"],
    "操作类型": ["腐蚀", "膨胀", "开运算", "闭运算"],
    "核形状": ["矩形", "椭圆", "十字"],
    "插值方式": ["最近邻", "线性", "三次"],
    "判断条件": ["大于", "小于", "等于"],
}


class PropertyPanel(QWidget):
    request_roi = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.node = None
        self.layout = QVBoxLayout(self)
        self.title = QLabel("参数配置")
        self.title.setStyleSheet(
            "font-size:15px;font-weight:bold;padding:6px;"
        )
        self.layout.addWidget(self.title)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.layout.addWidget(self.scroll, 1)

        self.result = QTextBrowser()
        self.result.setMaximumHeight(180)
        self.layout.addWidget(QLabel("运行结果"))
        self.layout.addWidget(self.result)
        self.show_node(None)

    def clear_layout(self, layout):
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            child = item.layout()
            if widget:
                widget.deleteLater()
            elif child:
                self.clear_layout(child)

    def show_node(self, node):
        self.node = node
        content = QWidget()
        vertical = QVBoxLayout(content)
        if node is None:
            vertical.addWidget(QLabel("请选择流程节点"))
            vertical.addStretch()
            self.title.setText("参数配置")
            self.scroll.setWidget(content)
            return

        module = node.module
        self.title.setText(f"{module.name}  ·  {module.category}")

        group = QGroupBox("基本参数")
        form = QFormLayout(group)
        for key, value in module.params.items():
            editor = self.create_editor(key, value)
            form.addRow(key, editor)
        vertical.addWidget(group)

        if module.module_type in ("ROI截取", "亮度检测"):
            button = QPushButton("在图像上框选 ROI")
            button.clicked.connect(lambda: self.request_roi.emit(module))
            vertical.addWidget(button)

        if module.module_type == "模板匹配":
            button = QPushButton("从当前图像框选模板")
            button.clicked.connect(lambda: self.request_roi.emit(module))
            vertical.addWidget(button)

        vertical.addStretch()
        self.scroll.setWidget(content)
        self.update_result(module.result)

    def create_editor(self, key, value):
        module = self.node.module

        if key in ENUMS:
            editor = QComboBox()
            editor.addItems(ENUMS[key])
            editor.setCurrentText(str(value))
            editor.currentTextChanged.connect(
                lambda text, k=key: module.params.__setitem__(k, text)
            )
            return editor

        if isinstance(value, bool):
            editor = QCheckBox()
            editor.setChecked(value)
            editor.toggled.connect(
                lambda checked, k=key:
                    module.params.__setitem__(k, checked)
            )
            return editor

        if isinstance(value, int):
            editor = QSpinBox()
            editor.setRange(-10000000, 10000000)
            editor.setValue(value)
            editor.valueChanged.connect(
                lambda number, k=key:
                    module.params.__setitem__(k, number)
            )
            return editor

        if isinstance(value, float):
            editor = QDoubleSpinBox()
            editor.setRange(-10000000.0, 10000000.0)
            editor.setDecimals(4)
            editor.setSingleStep(0.1)
            editor.setValue(value)
            editor.valueChanged.connect(
                lambda number, k=key:
                    module.params.__setitem__(k, number)
            )
            return editor

        container = QWidget()
        row = QVBoxLayout(container)
        row.setContentsMargins(0, 0, 0, 0)
        editor = QLineEdit(str(value))
        editor.textChanged.connect(
            lambda text, k=key: module.params.__setitem__(k, text)
        )
        row.addWidget(editor)

        if "路径" in key or "文件夹" in key:
            browse = QPushButton("浏览…")
            def choose():
                if "文件夹" in key or key == "保存路径":
                    selected = QFileDialog.getExistingDirectory(
                        self, "选择文件夹"
                    )
                else:
                    selected, _ = QFileDialog.getOpenFileName(
                        self,
                        "选择图像",
                        "",
                        "图像 (*.jpg *.jpeg *.png *.bmp);;所有文件 (*)",
                    )
                if selected:
                    editor.setText(selected)
            browse.clicked.connect(choose)
            row.addWidget(browse)

        return container

    def update_result(self, result):
        if not result:
            self.result.setPlainText("尚未运行")
            return
        lines = []
        for key, value in result.items():
            lines.append(f"{key}: {value}")
        self.result.setPlainText("\n".join(lines))
