"""行为风控监测算子：死循环 / 资源预算 / 上下文饱和度。

- 连续 repeat_limit（默认 3）次相同动作签名判为死循环 → 熔断 L2；
- 资源用量越界（near=80% / severe=100%）告警；
- 上下文饱和度 ≥ context_saturation（默认 0.90）触发重锚定。
"""


class BehaviorRiskMonitor:
    def __init__(self, repeat_limit=3, context_saturation=0.90, resource_budget=None):
        self.repeat_limit = repeat_limit
        self.context_saturation = context_saturation
        self.resource_budget = resource_budget or {}
        self._signatures = []
        self.resource = {}

    def record_action(self, signature):
        self._signatures.append(signature)
        tail = self._signatures[-self.repeat_limit:]
        dead_loop = len(tail) == self.repeat_limit and len(set(tail)) == 1
        return {"dead_loop": dead_loop, "recent": tail}

    def account(self, **resource):
        for k, v in resource.items():
            self.resource[k] = self.resource.get(k, 0.0) + float(v)
        near = any(self.resource.get(k, 0.0) > b * 0.8 for k, b in self.resource_budget.items())
        severe = any(self.resource.get(k, 0.0) > b for k, b in self.resource_budget.items())
        return {"near": near, "severe": severe, "usage": dict(self.resource)}

    def check_context(self, used, capacity):
        ratio = (used / capacity) if capacity else 0.0
        return {"saturation": round(ratio, 6), "reanchor": ratio >= self.context_saturation}
