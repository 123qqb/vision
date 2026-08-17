from collections import OrderedDict
import uuid


class VisionModuleBase:
    module_type = "基础模块"
    category = "其他"
    input_ports = ["输入"]
    output_ports = ["输出"]

    def __init__(self):
        self.module_id = str(uuid.uuid4())
        self.name = self.module_type
        self.params = OrderedDict()
        self.result = {}
        self.last_output = None
        self.configure_defaults()

    def configure_defaults(self):
        self.params.clear()

    def setup_ui(self):
        return None

    def run(self, input_data):
        raise NotImplementedError(
            f"{self.__class__.__name__} 必须实现 run()"
        )

    def serialize(self):
        return {
            "module_id": self.module_id,
            "module_type": self.module_type,
            "name": self.name,
            "category": self.category,
            "params": dict(self.params),
        }

    def restore(self, data):
        self.module_id = data.get("module_id", self.module_id)
        self.name = data.get("name", self.name)
        self.params.update(data.get("params", {}))
