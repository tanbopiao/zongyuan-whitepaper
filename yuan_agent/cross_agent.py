"""跨 Agent 协同校验算子：父子目标完整传递与一致性校验。

- spawn_child：子 Agent 完整携带父目标（深拷贝 + 子任务），并记入血缘溯源；
- validate：子输出与父目标相似度 < threshold（默认 0.6）判为偏离，拦截。
"""
import copy

from .similarity import cosine


class CrossAgentValidator:
    def __init__(self, provider, threshold=0.6):
        self.provider = provider
        self.threshold = threshold
        self.lineage = []

    def spawn_child(self, parent_goal, subtask):
        child = copy.deepcopy(parent_goal)
        child["subtask"] = subtask
        self.lineage.append({
            "parent": parent_goal.get("text", "") if isinstance(parent_goal, dict) else str(parent_goal),
            "child": subtask,
        })
        return child

    def validate(self, parent_goal, child_output):
        parent_text = parent_goal.get("text", "") if isinstance(parent_goal, dict) else str(parent_goal)
        pv = self.provider.encode_one(parent_text)
        cv = self.provider.encode_one(child_output)
        s = cosine(pv, cv)
        return {"similarity": round(s, 6), "block": s < self.threshold}
