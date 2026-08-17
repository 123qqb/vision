import cv2

from .base import VisionModuleBase
from .registry import ModuleRegistry
from .common import extract_image, gray_image, output_packet, scalar_from_data


@ModuleRegistry.register
class PresenceModule(VisionModuleBase):
    module_type = "存在性检测"
    category = "检测"
    input_ports = ["数据"]
    output_ports = ["结果"]

    def configure_defaults(self):
        self.params.update({
            "判断条件": "大于",
            "阈值": 0.0,
        })

    def run(self, input_data):
        value = scalar_from_data(input_data)
        threshold = float(self.params["阈值"])
        condition = self.params["判断条件"]
        if condition == "大于":
            ok = value > threshold
        elif condition == "小于":
            ok = value < threshold
        else:
            ok = abs(value - threshold) < 1e-9
        self.result = {
            "检测结果": "OK" if ok else "NG",
            "实际值": value,
            "阈值": threshold,
        }
        output = dict(input_data) if isinstance(input_data, dict) else {}
        output.update({"ok": ok, "value": value, "result": self.result})
        return output


@ModuleRegistry.register
class BrightnessModule(VisionModuleBase):
    module_type = "亮度检测"
    category = "检测"
    input_ports = ["图像"]
    output_ports = ["图像", "结果"]

    def configure_defaults(self):
        self.params.update({
            "ROI X": 0,
            "ROI Y": 0,
            "ROI宽": 200,
            "ROI高": 200,
            "最小亮度": 0.0,
            "最大亮度": 255.0,
        })

    def run(self, input_data):
        image = extract_image(input_data)
        if image is None:
            raise ValueError("亮度检测没有收到图像")
        gray = gray_image(image)
        h, w = gray.shape[:2]
        x = max(0, min(int(self.params["ROI X"]), w - 1))
        y = max(0, min(int(self.params["ROI Y"]), h - 1))
        rw = max(1, min(int(self.params["ROI宽"]), w - x))
        rh = max(1, min(int(self.params["ROI高"]), h - y))
        mean = float(gray[y:y + rh, x:x + rw].mean())
        ok = (
            float(self.params["最小亮度"])
            <= mean
            <= float(self.params["最大亮度"])
        )
        overlay = (
            cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            if len(image.shape) == 2
            else image.copy()
        )
        color = (0, 255, 0) if ok else (0, 0, 255)
        cv2.rectangle(overlay, (x, y), (x + rw, y + rh), color, 2)
        cv2.putText(
            overlay,
            f'Mean:{mean:.2f} {"OK" if ok else "NG"}',
            (x, max(18, y - 5)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            color,
            2,
        )
        self.result = {
            "平均亮度": mean,
            "检测结果": "OK" if ok else "NG",
        }
        return output_packet(
            image=overlay,
            brightness=mean,
            ok=ok,
            result=self.result,
        )
