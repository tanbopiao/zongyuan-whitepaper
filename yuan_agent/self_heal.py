"""自愈引擎：按熔断/事件分发恢复策略 + 工单记录。"""


class SelfHealEngine:
    DEFAULT_STRATEGIES = {
        "align": "reanchor",
        "drift": "reanchor",
        "over_steps": "checkpoint_and_replan",
        "dead_loop": "pause_and_diversify",
        "context_saturation": "trim_context",
        "resource_severe": "throttle",
        "l2": "restrict_tools",
        "l3": "halt_and_report",
    }

    def __init__(self, strategies=None):
        self.strategies = dict(self.DEFAULT_STRATEGIES)
        if strategies:
            self.strategies.update(strategies)
        self.actions = []

    def handle(self, event, context=None):
        strategy = self.strategies.get(event, "noop")
        self.actions.append({"event": event, "strategy": strategy, "context": context})
        return strategy
