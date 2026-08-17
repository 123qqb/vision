import cv2

from .base import VisionModuleBase
from .registry import ModuleRegistry
from .common import extract_image, gray_image, output_packet, odd


class ImageInputModule(VisionModuleBase):
    input_ports = ["图像"]
    output_ports = ["图像"]

    def require_image(self, input_data):
        image = extract_image(input_data)
        if image is None:
            raise ValueError("没有收到上游图像")
        return image


@ModuleRegistry.register
class ROIModule(ImageInputModule):
    module_type = "ROI截取"
    category = "图像预处理"

    def configure_defaults(self):
        self.params.update({
            "X": 0,
            "Y": 0,
            "宽": 200,
            "高": 200,
        })

    def run(self, input_data):
        image = self.require_image(input_data)
        height, width = image.shape[:2]
        x = max(0, min(int(self.params["X"]), width - 1))
        y = max(0, min(int(self.params["Y"]), height - 1))
        w = max(1, min(int(self.params["宽"]), width - x))
        h = max(1, min(int(self.params["高"]), height - y))
        roi = image[y:y + h, x:x + w].copy()
        self.result = {"X": x, "Y": y, "宽": w, "高": h}
        return output_packet(image=roi, roi=self.result, result=self.result)


@ModuleRegistry.register
class GrayModule(ImageInputModule):
    module_type = "灰度化"
    category = "图像预处理"

    def run(self, input_data):
        image = gray_image(self.require_image(input_data))
        self.result = {"状态": "灰度化完成"}
        return output_packet(image=image, result=self.result)


@ModuleRegistry.register
class ThresholdModule(ImageInputModule):
    module_type = "二值化"
    category = "图像预处理"

    def configure_defaults(self):
        self.params.update({
            "阈值方式": "手动",
            "阈值": 128,
            "最大灰度值": 255,
            "反转": False,
        })

    def run(self, input_data):
        gray = gray_image(self.require_image(input_data))
        threshold_type = (
            cv2.THRESH_BINARY_INV
            if self.params["反转"]
            else cv2.THRESH_BINARY
        )
        if self.params["阈值方式"] == "OTSU自动":
            threshold_type |= cv2.THRESH_OTSU
        used, binary = cv2.threshold(
            gray,
            float(self.params["阈值"]),
            float(self.params["最大灰度值"]),
            threshold_type,
        )
        self.result = {"实际阈值": float(used)}
        return output_packet(image=binary, threshold=used, result=self.result)


@ModuleRegistry.register
class GaussianModule(ImageInputModule):
    module_type = "高斯滤波"
    category = "图像预处理"

    def configure_defaults(self):
        self.params.update({"核大小": 5, "SigmaX": 0.0})

    def run(self, input_data):
        image = self.require_image(input_data)
        k = odd(self.params["核大小"], 1)
        output = cv2.GaussianBlur(
            image,
            (k, k),
            float(self.params["SigmaX"]),
        )
        self.result = {"核大小": k}
        return output_packet(image=output, result=self.result)


@ModuleRegistry.register
class MedianModule(ImageInputModule):
    module_type = "中值滤波"
    category = "图像预处理"

    def configure_defaults(self):
        self.params.update({"核大小": 5})

    def run(self, input_data):
        image = self.require_image(input_data)
        k = odd(self.params["核大小"], 3)
        output = cv2.medianBlur(image, k)
        self.result = {"核大小": k}
        return output_packet(image=output, result=self.result)


@ModuleRegistry.register
class MorphologyModule(ImageInputModule):
    module_type = "形态学处理"
    category = "图像预处理"

    def configure_defaults(self):
        self.params.update({
            "操作类型": "开运算",
            "核形状": "矩形",
            "核大小": 3,
        })

    def run(self, input_data):
        image = self.require_image(input_data)
        operations = {
            "腐蚀": "erode",
            "膨胀": "dilate",
            "开运算": cv2.MORPH_OPEN,
            "闭运算": cv2.MORPH_CLOSE,
        }
        shapes = {
            "矩形": cv2.MORPH_RECT,
            "椭圆": cv2.MORPH_ELLIPSE,
            "十字": cv2.MORPH_CROSS,
        }
        k = odd(self.params["核大小"], 1)
        kernel = cv2.getStructuringElement(
            shapes[self.params["核形状"]],
            (k, k),
        )
        operation = operations[self.params["操作类型"]]
        if operation == "erode":
            output = cv2.erode(image, kernel)
        elif operation == "dilate":
            output = cv2.dilate(image, kernel)
        else:
            output = cv2.morphologyEx(image, operation, kernel)
        self.result = {"操作": self.params["操作类型"], "核大小": k}
        return output_packet(image=output, result=self.result)


@ModuleRegistry.register
class RotateModule(ImageInputModule):
    module_type = "图像旋转"
    category = "图像预处理"

    def configure_defaults(self):
        self.params.update({
            "旋转角度": 0.0,
            "缩放比例": 1.0,
            "插值方式": "线性",
        })

    def run(self, input_data):
        image = self.require_image(input_data)
        h, w = image.shape[:2]
        interpolation = {
            "最近邻": cv2.INTER_NEAREST,
            "线性": cv2.INTER_LINEAR,
            "三次": cv2.INTER_CUBIC,
        }[self.params["插值方式"]]
        matrix = cv2.getRotationMatrix2D(
            (w / 2.0, h / 2.0),
            float(self.params["旋转角度"]),
            float(self.params["缩放比例"]),
        )
        output = cv2.warpAffine(
            image,
            matrix,
            (w, h),
            flags=interpolation,
        )
        self.result = {"角度": float(self.params["旋转角度"])}
        return output_packet(image=output, result=self.result)
