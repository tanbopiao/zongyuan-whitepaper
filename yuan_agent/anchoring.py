"""目标结构化锚定算子：只读锁档 + 目标对齐校验。

- 运行期目标以只读方式锚定（ROM-DNA 纪律），禁止改写；
- 对齐相似度 < threshold（默认 0.75）判为偏离，上报熔断 L1。
"""
import copy

from .similarity import cosine

ANCHOR = "Ω₀⊂⊙∞⊂Ω"
DID = "DID-BR-000002"


class GoalStore:
    """只读目标锁档：anchor 一次，运行期禁改。"""

    def __init__(self):
        self._goal = None

    def anchor(self, goal):
        if self._goal is not None:
            raise RuntimeError("goal already anchored (read-only lock)")
        self._goal = copy.deepcopy(goal)
        return self.get()

    def get(self):
        return copy.deepcopy(self._goal)

    def update(self, *args, **kwargs):
        raise RuntimeError("GoalStore is read-only; re-anchor only via drift-feedback flow")


class GoalAnchorOperator:
    def __init__(self, provider, threshold=0.75):
        self.provider = provider
        self.threshold = threshold
        self.store = GoalStore()
        self._goal_vec = None

    def anchor(self, goal):
        g = self.store.anchor(goal)
        text = goal.get("text") or goal.get("intent") or ""
        self._goal_vec = self.provider.encode_one(text)
        return g

    def align(self, step_text):
        v = self.provider.encode_one(step_text)
        return cosine(self._goal_vec, v)

    def check(self, step_text):
        s = self.align(step_text)
        return s, (s >= self.threshold)
