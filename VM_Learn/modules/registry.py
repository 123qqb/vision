class ModuleRegistry:
    _classes = {}

    @classmethod
    def register(cls, module_class):
        cls._classes[module_class.module_type] = module_class
        return module_class

    @classmethod
    def create(cls, module_type):
        if module_type not in cls._classes:
            raise KeyError(f"没有注册模块：{module_type}")
        return cls._classes[module_type]()

    @classmethod
    def get(cls, module_type):
        return cls._classes.get(module_type)

    @classmethod
    def all(cls):
        return dict(cls._classes)

    @classmethod
    def categories(cls):
        result = {}
        for name, module_class in cls._classes.items():
            result.setdefault(module_class.category, []).append(name)
        return result
