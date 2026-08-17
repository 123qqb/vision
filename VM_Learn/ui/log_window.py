from datetime import datetime

from PyQt5.QtWidgets import QTextBrowser


class LogWindow(QTextBrowser):
    COLORS = {
        "信息": "#eeeeee",
        "警告": "#ffd43b",
        "错误": "#ff5c5c",
    }

    def write_log(self, level, text):
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        color = self.COLORS.get(level, "#eeeeee")
        self.append(
            f'<span style="color:{color}">'
            f'[{timestamp}] [{level}] {text}</span>'
        )
