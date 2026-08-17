import cv2
import numpy as np

from .base import VisionModuleBase
from .registry import ModuleRegistry
from .common import extract_image, gray_image, output_packet


@ModuleRegistry.register
class TemplateMatchModule(VisionModuleBase):
    module_type = "模板匹配"
    category = "定位"
    input_ports = ["图像"]
    output_ports = ["图像", "结果"]

    def configure_defaults(self):
        self.params.update({
            "模板X": 0,
            "模板Y": 0,
            "模板宽": 100,
            "模板高": 100,
            "最小匹配分数": 0.80,
            "最大匹配数量": 5,
            "金字塔层数": 3,
            "最小角度": 0.0,
            "最大角度": 0.0,
            "角度步长": 5.0,
            "绘制结果框": True,
            "绘制十字中心": True,
        })
        self.template = None

    def set_template_from_image(self, image, rect):
        if image is None:
            raise ValueError("当前没有可用于创建模板的图像")
        x, y, w, h = [int(v) for v in rect]
        ih, iw = image.shape[:2]
        x = max(0, min(x, iw - 1))
        y = max(0, min(y, ih - 1))
        w = max(1, min(w, iw - x))
        h = max(1, min(h, ih - y))
        self.params["模板X"] = x
        self.params["模板Y"] = y
        self.params["模板宽"] = w
        self.params["模板高"] = h
        self.template = image[y:y + h, x:x + w].copy()

    def rotated_template(self, template, angle):
        h, w = template.shape[:2]
        matrix = cv2.getRotationMatrix2D(
            (w / 2.0, h / 2.0), angle, 1.0
        )
        cos = abs(matrix[0, 0])
        sin = abs(matrix[0, 1])
        nw = int(h * sin + w * cos)
        nh = int(h * cos + w * sin)
        matrix[0, 2] += nw / 2.0 - w / 2.0
        matrix[1, 2] += nh / 2.0 - h / 2.0
        return cv2.warpAffine(template, matrix, (nw, nh))

    def run(self, input_data):
        image = extract_image(input_data)
        if image is None:
            raise ValueError("模板匹配没有收到图像")

        if self.template is None:
            x = int(self.params["模板X"])
            y = int(self.params["模板Y"])
            w = int(self.params["模板宽"])
            h = int(self.params["模板高"])
            ih, iw = image.shape[:2]
            if x < 0 or y < 0 or x + w > iw or y + h > ih:
                raise ValueError("模板区域超出图像范围")
            self.template = image[y:y + h, x:x + w].copy()

        source_gray = gray_image(image)
        template_gray = gray_image(self.template)
        minimum = float(self.params["最小角度"])
        maximum = float(self.params["最大角度"])
        step = max(0.1, abs(float(self.params["角度步长"])))

        if maximum < minimum:
            minimum, maximum = maximum, minimum

        if abs(maximum - minimum) < 1e-9:
            angles = [minimum]
        else:
            angles = list(np.arange(minimum, maximum + step * 0.5, step))

        candidates = []
        score_limit = float(self.params["最小匹配分数"])

        for angle in angles:
            rotated = self.rotated_template(template_gray, float(angle))
            th, tw = rotated.shape[:2]
            if th > source_gray.shape[0] or tw > source_gray.shape[1]:
                continue
            response = cv2.matchTemplate(
                source_gray,
                rotated,
                cv2.TM_CCOEFF_NORMED,
            )
            work = response.copy()
            max_count = int(self.params["最大匹配数量"]) * 3
            for _ in range(max_count):
                _, score, _, location = cv2.minMaxLoc(work)
                if score < score_limit:
                    break
                x, y = location
                candidates.append({
                    "x": x,
                    "y": y,
                    "width": tw,
                    "height": th,
                    "center_x": x + tw / 2.0,
                    "center_y": y + th / 2.0,
                    "angle": float(angle),
                    "score": float(score),
                })
                x1 = max(0, x - tw // 2)
                y1 = max(0, y - th // 2)
                x2 = min(work.shape[1], x + tw // 2)
                y2 = min(work.shape[0], y + th // 2)
                work[y1:y2, x1:x2] = -1.0

        candidates.sort(key=lambda item: item["score"], reverse=True)
        matches = []
        for candidate in candidates:
            duplicate = False
            for accepted in matches:
                distance = np.hypot(
                    candidate["center_x"] - accepted["center_x"],
                    candidate["center_y"] - accepted["center_y"],
                )
                if distance < min(
                    candidate["width"], candidate["height"]
                ) * 0.4:
                    duplicate = True
                    break
            if not duplicate:
                matches.append(candidate)
            if len(matches) >= int(self.params["最大匹配数量"]):
                break

        overlay = image.copy()
        for match in matches:
            x = int(match["x"])
            y = int(match["y"])
            w = int(match["width"])
            h = int(match["height"])
            cx = int(match["center_x"])
            cy = int(match["center_y"])
            if self.params["绘制结果框"]:
                cv2.rectangle(
                    overlay, (x, y), (x + w, y + h), (0, 255, 0), 2
                )
            if self.params["绘制十字中心"]:
                cv2.line(overlay, (cx - 12, cy), (cx + 12, cy),
                         (0, 0, 255), 2)
                cv2.line(overlay, (cx, cy - 12), (cx, cy + 12),
                         (0, 0, 255), 2)
            cv2.putText(
                overlay,
                f'{match["score"]:.3f} A:{match["angle"]:.1f}',
                (x, max(18, y - 5)),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 255),
                1,
                cv2.LINE_AA,
            )

        self.result = {
            "匹配数量": len(matches),
            "matches": matches,
        }
        return output_packet(
            image=overlay,
            matches=matches,
            match_count=len(matches),
            result=self.result,
        )


@ModuleRegistry.register
class BlobModule(VisionModuleBase):
    module_type = "Blob斑点分析"
    category = "定位"
    input_ports = ["图像"]
    output_ports = ["图像", "结果"]

    def configure_defaults(self):
        self.params.update({
            "二值化阈值": 128,
            "最小面积": 100.0,
            "最大面积": 1000000.0,
            "填充孔洞": False,
        })

    def run(self, input_data):
        image = extract_image(input_data)
        if image is None:
            raise ValueError("Blob分析没有收到图像")
        gray = gray_image(image)
        _, binary = cv2.threshold(
            gray,
            int(self.params["二值化阈值"]),
            255,
            cv2.THRESH_BINARY,
        )
        if self.params["填充孔洞"]:
            contours, _ = cv2.findContours(
                binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            binary[:] = 0
            cv2.drawContours(binary, contours, -1, 255, -1)

        contours, _ = cv2.findContours(
            binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
        )
        overlay = (
            cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            if len(image.shape) == 2
            else image.copy()
        )
        blobs = []
        for contour in contours:
            area = float(cv2.contourArea(contour))
            if not (
                float(self.params["最小面积"])
                <= area
                <= float(self.params["最大面积"])
            ):
                continue
            x, y, w, h = cv2.boundingRect(contour)
            moments = cv2.moments(contour)
            if moments["m00"]:
                cx = moments["m10"] / moments["m00"]
                cy = moments["m01"] / moments["m00"]
            else:
                cx, cy = x + w / 2.0, y + h / 2.0
            blob = {
                "center_x": cx,
                "center_y": cy,
                "area": area,
                "width": w,
                "height": h,
                "aspect_ratio": w / max(1.0, float(h)),
            }
            blobs.append(blob)
            cv2.rectangle(
                overlay, (x, y), (x + w, y + h), (0, 255, 0), 2
            )
            cv2.circle(
                overlay, (int(cx), int(cy)), 4, (0, 0, 255), -1
            )

        self.result = {"斑点数量": len(blobs), "blobs": blobs}
        return output_packet(
            image=overlay,
            blobs=blobs,
            blob_count=len(blobs),
            result=self.result,
        )
