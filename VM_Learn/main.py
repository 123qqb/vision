import sys
import os

from PyQt5.QtWidgets import QApplication

import modules.load_all
from ui.main_window import MainWindow
from ui.theme import DARK_STYLE

# 修复：opencv-python 导入时会覆盖 QT_QPA_PLATFORM_PLUGIN_PATH，
# 导致 PyQt5 找不到 xcb 平台插件。这里恢复为 PyQt5 自带插件路径。
import PyQt5
_pyqt_plugins = os.path.join(
    os.path.dirname(PyQt5.__file__), "Qt5", "plugins", "platforms"
)
if os.path.isdir(_pyqt_plugins):
    os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = _pyqt_plugins


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("VM-Learn")
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_STYLE)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
