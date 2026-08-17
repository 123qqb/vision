import cv2
import numpy as np

from .base import VisionModuleBase
from .registry import ModuleRegistry
from .common import extract_image, gray_image, output_packet


@ModuleRegistry.register
class DistanceModule(VisionModuleBase):
    module_type = "距离测量"
    category = "测量"
    input_ports = ["数据"]
    output_ports = ["结果"]

    def configure_defaults(self):
        self.params.update({
            "点1X": 0.0,
            "点1Y": 0.0,
            "点2X": 100.0,
            "点2Y": 100.0,
        })

    def run(self, input_data):
        x1 = float(self.params["点1X"])
        y1 = float(self.params["点1Y"])
        x2 = float(self.params["点2X"])
        y2 = float(self.params["点2Y"])

        if isinstance(input_data, dict):
            matches = input_data.get("matches", [])
            if len(matches) >= 2:
                x1 = matches[0]["center_x"]
                y1 = matches[0]["center_y"]
                x2 = matches[1]["center_x"]
                y2 = matches[1]["center_y"]
            blobs = input_data.get("blobs", [])
            if len(blobs) >= 2:
                x1 = blobs[0]["center_x"]
                y1 = blobs[0]["center_y"]
                x2 = blobs[1]["center_x"]
                y2 = blobs[1]["center_y"]

        distance = float(np.hypot(x2 - x1, y2 - y1))
        self.result = {
            "点1": [x1, y1],
            "点2": [x2, y2],
            "像素距离": distance,
        }
        output = dict(input_data) if isinstance(input_data, dict) else {}
        output.update({"distance": distance, "result": self.result})
        return output


@ModuleRegistry.register
class CircleModule(VisionModuleBase):
    module_type = "圆检测"
    category = "测量"
    input_ports = ["图像"]
    output_ports = ["图像", "结果"]

    def configure_defaults(self):
        self.params.update({
            "最小半径": 10,
            "最大半径": 200,
            "Hough阈值": 30.0,
            "圆心最小距离": 30.0,
        })

    def run(self, input_data):
        image = extract_image(input_data)
        if image is None:
            raise ValueError("圆检测没有收到图像")
        gray = cv2.medianBlur(gray_image(image), 5)
        circles = cv2.HoughCircles(
            gray,
            cv2.HOUGH_GRADIENT,
            dp=1.2,
            minDist=float(self.params["圆心最小距离"]),
            param1=100,
            param2=float(self.params["Hough阈值"]),
            minRadius=int(self.params["最小半径"]),
            maxRadius=int(self.params["最大半径"]),
        )
        result_circles = []
        overlay = (
            cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            if len(image.shape) == 2
            else image.copy()
        )
        if circles is not None:
            for x, y, radius in np.round(circles[0]).astype(int):
                result_circles.append({
                    "center_x": int(x),
                    "center_y": int(y),
                    "radius": int(radius),
                })
                cv2.circle(overlay, (x, y), radius, (0, 255, 0), 2)
                cv2.line(overlay, (x - 8, y), (x + 8, y),
                         (0, 0, 255), 2)
                cv2.line(overlay, (x, y - 8), (x, y + 8),
                         (0, 0, 255), 2)
        self.result = {
            "圆数量": len(result_circles),
            "circles": result_circles,
        }
        return output_packet(
            image=overlay,
            circles=result_circles,
            count=len(result_circles),
            result=self.result,
        )
