from pathlib import Path
import cv2
import numpy as np

from .base import VisionModuleBase
from .registry import ModuleRegistry
from .common import output_packet


@ModuleRegistry.register
class LocalImageModule(VisionModuleBase):
    module_type = "本地图像"
    category = "图像源"
    input_ports = []
    output_ports = ["图像"]

    def configure_defaults(self):
        self.params.update({
            "图片路径": "",
        })

    def run(self, input_data):
        path = str(self.params["图片路径"]).strip()
        if not path:
            raise ValueError("请先选择图片路径")
        data = Path(path).read_bytes()
        image = cv2.imdecode(
            np.frombuffer(data, dtype="uint8"),
            cv2.IMREAD_COLOR,
        )
        if image is None:
            raise ValueError(f"无法读取图片：{path}")
        self.result = {
            "宽": int(image.shape[1]),
            "高": int(image.shape[0]),
        }
        self.last_output = output_packet(
            image=image,
            source_path=path,
            result=self.result,
        )
        return self.last_output


@ModuleRegistry.register
class CameraModule(VisionModuleBase):
    module_type = "相机采集"
    category = "图像源"
    input_ports = []
    output_ports = ["图像"]

    def configure_defaults(self):
        self.params.update({
            "摄像头编号": 0,
            "宽度": 1280,
            "高度": 720,
            "采集模式": "触发采集",
        })

    def run(self, input_data):
        index = int(self.params["摄像头编号"])
        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, int(self.params["宽度"]))
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, int(self.params["高度"]))
        ok, frame = cap.read()
        cap.release()
        if not ok or frame is None:
            raise RuntimeError(f"摄像头 {index} 采集失败")
        self.result = {
            "宽": frame.shape[1],
            "高": frame.shape[0],
        }
        self.last_output = output_packet(
            image=frame,
            result=self.result,
        )
        return self.last_output


@ModuleRegistry.register
class FolderImageModule(VisionModuleBase):
    module_type = "图像文件夹"
    category = "图像源"
    input_ports = []
    output_ports = ["图像"]

    def configure_defaults(self):
        self.params.update({
            "文件夹路径": "",
            "循环": True,
        })
        self.index = 0
        self.cached_folder = ""

    def run(self, input_data):
        folder = Path(str(self.params["文件夹路径"]))
        if not folder.is_dir():
            raise ValueError("请选择有效的图像文件夹")

        if str(folder) != self.cached_folder:
            self.index = 0
            self.cached_folder = str(folder)

        files = sorted([
            p for p in folder.iterdir()
            if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".bmp")
        ])
        if not files:
            raise ValueError("文件夹中没有支持的图像")

        if self.index >= len(files):
            if self.params["循环"]:
                self.index = 0
            else:
                self.index = len(files) - 1

        path = files[self.index]
        self.index += 1

        data = path.read_bytes()
        image = cv2.imdecode(
            np.frombuffer(data, dtype="uint8"),
            cv2.IMREAD_COLOR,
        )
        if image is None:
            raise ValueError(f"无法读取：{path}")

        self.result = {
            "当前文件": path.name,
            "序号": min(self.index, len(files)),
            "总数": len(files),
        }
        self.last_output = output_packet(
            image=image,
            source_path=str(path),
            result=self.result,
        )
        return self.last_output
