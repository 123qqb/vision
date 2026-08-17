from collections import defaultdict, deque


class FlowExecutor:
    def __init__(self, log_callback=None, image_callback=None):
        self.log_callback = log_callback or (lambda level, text: None)
        self.image_callback = image_callback or (lambda image: None)
        self.stop_requested = False
        self.order = []
        self.step_index = 0
        self.outputs = {}

    def topological_sort(self, nodes, connections):
        indegree = {node_id: 0 for node_id in nodes}
        graph = defaultdict(list)
        for connection in connections:
            source = connection["source"]
            target = connection["target"]
            if source in nodes and target in nodes:
                graph[source].append(target)
                indegree[target] += 1

        queue = deque(
            node_id for node_id, degree in indegree.items()
            if degree == 0
        )
        order = []
        while queue:
            node_id = queue.popleft()
            order.append(node_id)
            for target in graph[node_id]:
                indegree[target] -= 1
                if indegree[target] == 0:
                    queue.append(target)

        if len(order) != len(nodes):
            raise ValueError("流程存在循环连线，无法执行")
        return order

    def prepare(self, nodes, connections):
        self.stop_requested = False
        self.order = self.topological_sort(nodes, connections)
        self.step_index = 0
        self.outputs.clear()

    def collect_input(self, node_id, connections):
        incoming = [
            item for item in connections
            if item["target"] == node_id
        ]
        if not incoming:
            return None
        if len(incoming) == 1:
            return self.outputs.get(incoming[0]["source"])
        return {
            item.get("target_port", f"输入{index + 1}"):
                self.outputs.get(item["source"])
            for index, item in enumerate(incoming)
        }

    def execute_one(self, nodes, connections):
        if self.stop_requested or self.step_index >= len(self.order):
            return None

        node_id = self.order[self.step_index]
        module = nodes[node_id]
        input_data = self.collect_input(node_id, connections)

        self.log_callback("信息", f"执行：{module.name}")
        output = module.run(input_data)
        self.outputs[node_id] = output
        self.step_index += 1

        if isinstance(output, dict) and output.get("image") is not None:
            self.image_callback(output["image"])

        return node_id, output

    def execute_all(self, nodes, connections):
        self.prepare(nodes, connections)
        results = []
        while not self.stop_requested and self.step_index < len(self.order):
            results.append(self.execute_one(nodes, connections))
        return results

    def stop(self):
        self.stop_requested = True
