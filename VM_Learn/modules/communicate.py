import csv
import json
import socket
from datetime import datetime
from pathlib import Path

from .base import VisionModuleBase
from .registry import ModuleRegistry


def flatten_result(data):
    if not isinstance(data, dict):
        return {"Value": data}
    result = {}
    for key, value in data.items():
        if key == "image":
            continue
        if isinstance(value, (str, int, float, bool)) or value is None:
            result[key] = value
        else:
            result[key] = json.dumps(
                value, ensure_ascii=False, default=str
            )
    return result


@ModuleRegistry.register
class TCPClientModule(VisionModuleBase):
    module_type = "TCP客户端通讯"
    category = "通讯与输出"
    input_ports = ["数据"]
    output_ports = ["结果"]

    def configure_defaults(self):
        self.params.update({
            "目标IP": "127.0.0.1",
            "端口": 9000,
            "连接超时秒": 3.0,
            "运行时自动发送": True,
        })

    def format_message(self, data):
        parts = []
        if isinstance(data, dict):
            matches = data.get("matches", [])
            if matches:
                first = matches[0]
                parts.extend([
                    f'X:{first["center_x"]:.2f}',
                    f'Y:{first["center_y"]:.2f}',
                    f'Angle:{first["angle"]:.2f}',
                    f'Score:{first["score"]:.3f}',
                ])
            if "ok" in data:
                parts.append("OK" if data["ok"] else "NG")
            if not parts:
                flat = flatten_result(data)
                parts = [f"{key}:{value}" for key, value in flat.items()]
        else:
            parts.append(str(data))
        return ",".join(parts)

    def run(self, input_data):
        message = self.format_message(input_data)
        sent = False
        if self.params["运行时自动发送"]:
            with socket.create_connection(
                (
                    str(self.params["目标IP"]),
                    int(self.params["端口"]),
                ),
                timeout=float(self.params["连接超时秒"]),
            ) as client:
                client.sendall((message + "\r\n").encode("utf-8"))
                sent = True
        self.result = {
            "发送状态": "成功" if sent else "未启用自动发送",
            "发送内容": message,
        }
        output = dict(input_data) if isinstance(input_data, dict) else {}
        output.update({"tcp_message": message, "result": self.result})
        return output


@ModuleRegistry.register
class ResultSaveModule(VisionModuleBase):
    module_type = "结果保存"
    category = "通讯与输出"
    input_ports = ["数据"]
    output_ports = ["结果"]

    def configure_defaults(self):
        self.params.update({
            "保存路径": "output",
            "文件名前缀": "result",
        })

    def run(self, input_data):
        folder = Path(str(self.params["保存路径"]))
        folder.mkdir(parents=True, exist_ok=True)
        file_path = folder / (
            str(self.params["文件名前缀"]) + ".csv"
        )
        flattened = flatten_result(input_data)
        row = {
            "timestamp": datetime.now().isoformat(
                sep=" ", timespec="milliseconds"
            ),
            **flattened,
        }
        exists = file_path.exists() and file_path.stat().st_size > 0
        with file_path.open("a", newline="", encoding="utf-8-sig") as stream:
            writer = csv.DictWriter(stream, fieldnames=list(row.keys()))
            if not exists:
                writer.writeheader()
            writer.writerow(row)
        self.result = {"保存状态": "成功", "文件": str(file_path)}
        output = dict(input_data) if isinstance(input_data, dict) else {}
        output.update({"saved_file": str(file_path), "result": self.result})
        return output
