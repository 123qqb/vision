import json

from modules.registry import ModuleRegistry


def save_project(path, node_items, connections):
    payload = {
        "version": 1,
        "nodes": [],
        "connections": list(connections),
    }
    for node_id, node_item in node_items.items():
        module_data = node_item.module.serialize()
        module_data["position"] = [
            node_item.pos().x(),
            node_item.pos().y(),
        ]
        payload["nodes"].append(module_data)

    with open(path, "w", encoding="utf-8") as stream:
        json.dump(payload, stream, ensure_ascii=False, indent=2)


def load_project(path):
    with open(path, "r", encoding="utf-8") as stream:
        payload = json.load(stream)

    modules = []
    for item in payload.get("nodes", []):
        module = ModuleRegistry.create(item["module_type"])
        module.restore(item)
        modules.append((module, item.get("position", [0, 0])))

    return modules, payload.get("connections", [])
