DARK_STYLE = """
QMainWindow, QWidget {
    background: #25282d;
    color: #e7e7e7;
    font-family: "Microsoft YaHei", "Noto Sans CJK SC", "WenQuanYi Micro Hei", sans-serif;
    font-size: 9pt;
}
QMenuBar, QMenu, QToolBar {
    background: #202328;
    color: #e7e7e7;
    border: 0;
}
QMenuBar::item:selected, QMenu::item:selected {
    background: #1769aa;
}
QTreeWidget, QTextBrowser, QGraphicsView, QScrollArea {
    background: #30343a;
    color: #e7e7e7;
    border: 1px solid #17191d;
}
QTreeWidget::item:selected {
    background: #1769aa;
}
QGroupBox {
    border: 1px solid #4a4f57;
    border-radius: 3px;
    margin-top: 12px;
    padding-top: 8px;
}
QGroupBox::title {
    subcontrol-origin: margin;
    left: 8px;
}
QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background: #1f2226;
    color: #eeeeee;
    border: 1px solid #555b64;
    padding: 3px;
}
QPushButton {
    background: #3a4048;
    border: 1px solid #5b626d;
    padding: 5px 10px;
}
QPushButton:hover {
    background: #1769aa;
}
QSplitter::handle {
    background: #16181b;
}
"""
