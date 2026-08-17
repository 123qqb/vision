import os

from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QToolBar,
    QAction,
    QFileDialog,
    QMessageBox,
    QLabel,
)

from modules.registry import ModuleRegistry
from core.executor import FlowExecutor
from core.project import save_project, load_project
from .toolbox import Toolbox
from .flow_scene import FlowScene, FlowView
from .property_panel import PropertyPanel
from .image_viewer import ImageViewer
from .log_window import LogWindow


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VM-Learn 视觉学习平台")
        self.resize(1500, 900)
        self.current_project = ""
        self.current_image = None

        self.scene = FlowScene(ModuleRegistry)
        self.flow_view = FlowView(self.scene)
        self.toolbox = Toolbox(ModuleRegistry)
        self.properties = PropertyPanel()
        self.image_viewer = ImageViewer()
        self.log_window = LogWindow()

        self.executor = FlowExecutor(
            self.log_window.write_log,
            self.show_image,
        )

        self.create_menu()
        self.create_toolbar()
        self.create_layout()
        self.connect_signals()
        self.statusBar().showMessage("就绪")
        self.log_window.write_log("信息", "VM-Learn 启动完成")

    def create_menu(self):
        file_menu = self.menuBar().addMenu("文件")
        actions = [
            ("新建方案", self.new_project),
            ("打开方案", self.open_project),
            ("保存方案", self.save_project),
            ("另存为", self.save_project_as),
            ("导出运行日志", self.export_log),
        ]
        for text, callback in actions:
            action = file_menu.addAction(text)
            action.triggered.connect(callback)

        self.menuBar().addMenu("编辑")
        self.menuBar().addMenu("视图")
        self.menuBar().addMenu("工具")
        help_menu = self.menuBar().addMenu("帮助")
        about = help_menu.addAction("关于")
        about.triggered.connect(lambda: QMessageBox.information(
            self,
            "关于",
            "VM-Learn 视觉学习平台\n"
            "Python + PyQt5 + OpenCV\n"
            "原创学习用途工业视觉界面",
        ))

    def create_toolbar(self):
        toolbar = QToolBar("运行工具栏")
        toolbar.setMovable(False)
        self.addToolBar(toolbar)

        for text, callback in [
            ("▶ 运行", self.run_flow),
            ("➜ 单步运行", self.step_flow),
            ("■ 停止", self.stop_flow),
        ]:
            action = QAction(text, self)
            action.triggered.connect(callback)
            toolbar.addAction(action)

        toolbar.addSeparator()
        toolbar.addAction("连接相机")
        toolbar.addAction("断开相机")

        save_image = QAction("保存当前图像", self)
        save_image.triggered.connect(self.save_current_image)
        toolbar.addAction(save_image)

        toolbar.addSeparator()
        fit_action = QAction("适应窗口", self)
        fit_action.triggered.connect(
            lambda: self.image_viewer.set_image(self.current_image)
            if self.current_image is not None else None
        )
        toolbar.addAction(fit_action)

        one_action = QAction("1:1显示", self)
        one_action.triggered.connect(self.show_one_to_one)
        toolbar.addAction(one_action)

    def create_layout(self):
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(3, 3, 3, 3)

        top = QSplitter(Qt.Horizontal)
        top.addWidget(self.toolbox)
        top.addWidget(self.flow_view)
        top.addWidget(self.properties)
        top.setSizes([230, 900, 330])

        bottom = QSplitter(Qt.Horizontal)
        log_container = QWidget()
        log_layout = QVBoxLayout(log_container)
        log_layout.setContentsMargins(0, 0, 0, 0)
        log_layout.addWidget(QLabel("运行日志"))
        log_layout.addWidget(self.log_window)

        image_container = QWidget()
        image_layout = QVBoxLayout(image_container)
        image_layout.setContentsMargins(0, 0, 0, 0)
        image_layout.addWidget(QLabel("图像显示"))
        image_layout.addWidget(self.image_viewer)

        bottom.addWidget(log_container)
        bottom.addWidget(image_container)
        bottom.setSizes([500, 1000])

        main_splitter = QSplitter(Qt.Vertical)
        main_splitter.addWidget(top)
        main_splitter.addWidget(bottom)
        main_splitter.setSizes([570, 300])

        layout.addWidget(main_splitter)
        self.setCentralWidget(central)

    def connect_signals(self):
        self.scene.node_selected.connect(self.properties.show_node)
        self.properties.request_roi.connect(self.start_roi)
        self.image_viewer.roi_selected.connect(self.finish_roi)

    def node_modules(self):
        return {
            node_id: item.module
            for node_id, item in self.scene.nodes.items()
        }

    def reset_node_states(self):
        for item in self.scene.nodes.values():
            item.set_execution_state("normal")

    def run_flow(self):
        if not self.scene.nodes:
            self.log_window.write_log("警告", "流程中没有节点")
            return
        self.reset_node_states()
        try:
            self.executor.prepare(
                self.node_modules(),
                self.scene.connection_data(),
            )
            while self.executor.step_index < len(self.executor.order):
                result = self.executor.execute_one(
                    self.node_modules(),
                    self.scene.connection_data(),
                )
                if result is None:
                    break
                node_id, output = result
                node = self.scene.nodes[node_id]
                node.set_execution_state("success")
                if self.properties.node is node:
                    self.properties.update_result(node.module.result)
            self.log_window.write_log("信息", "流程运行完成")
        except Exception as exc:
            self.handle_execution_error(exc)

    def step_flow(self):
        try:
            if (
                not self.executor.order
                or self.executor.step_index >= len(self.executor.order)
            ):
                self.reset_node_states()
                self.executor.prepare(
                    self.node_modules(),
                    self.scene.connection_data(),
                )
            result = self.executor.execute_one(
                self.node_modules(),
                self.scene.connection_data(),
            )
            if result:
                node_id, output = result
                node = self.scene.nodes[node_id]
                node.set_execution_state("running")
                self.properties.show_node(node)
                self.properties.update_result(node.module.result)
            else:
                self.log_window.write_log("信息", "单步执行已结束")
        except Exception as exc:
            self.handle_execution_error(exc)

    def handle_execution_error(self, exc):
        self.log_window.write_log("错误", str(exc))
        if (
            self.executor.order
            and self.executor.step_index < len(self.executor.order)
        ):
            node_id = self.executor.order[self.executor.step_index]
            if node_id in self.scene.nodes:
                self.scene.nodes[node_id].set_execution_state("error")
        QMessageBox.critical(self, "运行错误", str(exc))

    def stop_flow(self):
        self.executor.stop()
        self.log_window.write_log("警告", "已请求停止流程")

    def show_image(self, image):
        self.current_image = image.copy()
        self.image_viewer.set_image(image)

    def start_roi(self, module):
        if self.current_image is None:
            QMessageBox.warning(self, "提示", "请先运行图像源节点")
            return
        self.roi_target_module = module
        self.image_viewer.enable_roi(True)
        self.log_window.write_log(
            "信息", f"请在图像窗口中框选：{module.module_type}"
        )

    def finish_roi(self, rect):
        module = getattr(self, "roi_target_module", None)
        if module is None:
            return
        x, y, w, h = rect
        if module.module_type == "ROI截取":
            module.params.update({"X": x, "Y": y, "宽": w, "高": h})
        elif module.module_type == "亮度检测":
            module.params.update({
                "ROI X": x,
                "ROI Y": y,
                "ROI宽": w,
                "ROI高": h,
            })
        elif module.module_type == "模板匹配":
            module.set_template_from_image(self.current_image, rect)
        self.properties.show_node(self.properties.node)
        self.log_window.write_log(
            "信息", f"框选完成：X={x}, Y={y}, W={w}, H={h}"
        )

    def new_project(self):
        self.scene.clear_flow()
        self.current_project = ""
        self.current_image = None
        self.image_viewer.original = None
        self.image_viewer.update()
        self.properties.show_node(None)
        self.log_window.write_log("信息", "已新建方案")

    def open_project(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "打开方案", "", "VM-Learn方案 (*.json)"
        )
        if not path:
            return
        try:
            modules, connections = load_project(path)
            self.scene.clear_flow()
            for module, position in modules:
                self.scene.add_existing_module(module, position)
            for connection in connections:
                source = self.scene.nodes.get(connection["source"])
                target = self.scene.nodes.get(connection["target"])
                if source and target:
                    self.scene.connect_nodes(source, target)
            self.current_project = path
            self.log_window.write_log("信息", f"已打开方案：{path}")
        except Exception as exc:
            QMessageBox.critical(self, "打开失败", str(exc))

    def save_project(self):
        if not self.current_project:
            return self.save_project_as()
        self.write_project(self.current_project)

    def save_project_as(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "保存方案", "方案.json", "VM-Learn方案 (*.json)"
        )
        if path:
            self.current_project = path
            self.write_project(path)

    def write_project(self, path):
        try:
            save_project(
                path,
                self.scene.nodes,
                self.scene.connection_data(),
            )
            self.log_window.write_log("信息", f"方案已保存：{path}")
        except Exception as exc:
            QMessageBox.critical(self, "保存失败", str(exc))

    def export_log(self):
        path, _ = QFileDialog.getSaveFileName(
            self, "导出运行日志", "运行日志.html", "HTML (*.html)"
        )
        if path:
            with open(path, "w", encoding="utf-8") as stream:
                stream.write(self.log_window.toHtml())

    def save_current_image(self):
        if self.current_image is None:
            QMessageBox.warning(self, "提示", "当前没有图像")
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "保存当前图像", "result.png",
            "PNG (*.png);;JPEG (*.jpg);;BMP (*.bmp)"
        )
        if path:
            import cv2
            extension = os.path.splitext(path)[1] or ".png"
            ok, data = cv2.imencode(extension, self.current_image)
            if ok:
                data.tofile(path)

    def show_one_to_one(self):
        if self.current_image is not None:
            self.image_viewer.scale_factor = 1.0
            self.image_viewer.offset_x = 0
            self.image_viewer.offset_y = 0
            self.image_viewer.update()
