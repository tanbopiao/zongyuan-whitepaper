"""YuanAgent 门面：编排五大算子 + 数据湖持久层，构成高阶自治智能体内核。"""
from .anchoring import ANCHOR, DID, GoalAnchorOperator
from .behavior import BehaviorRiskMonitor
from .circuit import LEVEL_L3, CircuitBreaker
from .cross_agent import CrossAgentValidator
from .datalake import DataLake
from .drift import SemanticDriftMonitor
from .embeddings import default_provider
from .self_heal import SelfHealEngine


class YuanAgent:
    """高阶自治智能体：目标锚定 → 步前校验 → 动作风控 → 跨Agent协同 → 三级熔断 → 数据湖锁档。"""

    def __init__(self, datalake_root="./yuan_datalake", provider=None, thresholds=None):
        t = thresholds or {}
        self.provider = provider or default_provider()
        self.anchor = GoalAnchorOperator(self.provider, t.get("align", 0.75))
        self.drift = SemanticDriftMonitor(
            self.provider,
            t.get("drift_delta", 0.3),
            t.get("drift_abs", 0.5),
            t.get("max_steps", 20),
        )
        self.behavior = BehaviorRiskMonitor(
            t.get("repeat", 3),
            t.get("ctx_sat", 0.90),
            t.get("resource_budget"),
        )
        self.cross = CrossAgentValidator(self.provider, t.get("child", 0.6))
        self.breaker = CircuitBreaker(t.get("l1_to_l2", 2), t.get("l2_to_l3", 3))
        self.heal = SelfHealEngine()
        self.lake = DataLake(datalake_root)
        self.step_count = 0

    # ---- 目标锚定 ----
    def anchor_goal(self, goal):
        g = self.anchor.anchor(goal)
        self.lake.append("L1_detail", "goal", g)
        return g

    # ---- 推理步前置校验 ----
    def before_step(self, step_text):
        self.step_count += 1
        self.lake.append("L0_raw", "step-%d" % self.step_count, step_text)
        align, ok = self.anchor.check(step_text)
        d = self.drift.check_step(step_text)
        reasons = []
        if not ok:
            reasons.append("align")
        if d["drift"]:
            reasons.append("drift")
        if d["over_steps"]:
            reasons.append("over_steps")
        if reasons:
            key = "drift" if "drift" in reasons else ("align" if "align" in reasons else "over_steps")
            self.breaker.trigger_l1("+".join(reasons))
            self.heal.handle(key, {"step": self.step_count})
        else:
            self.breaker.recover_l1()
        return {
            "step": self.step_count,
            "align": round(align, 6),
            "drift": d,
            "level": self.breaker.level,
            "blocked": self.breaker.level == LEVEL_L3,
        }

    # ---- 动作风控 ----
    def record_action(self, signature, **resource):
        r = self.behavior.record_action(signature)
        if r["dead_loop"]:
            self.breaker.trigger_l2("dead_loop")
            self.heal.handle("dead_loop")
        acc = self.behavior.account(**resource) if resource else None
        if acc and acc["severe"]:
            self.heal.handle("resource_severe", acc)
        return {"dead_loop": r["dead_loop"], "resource": acc, "level": self.breaker.level}

    def check_context(self, used, capacity):
        c = self.behavior.check_context(used, capacity)
        if c["reanchor"]:
            self.heal.handle("context_saturation", c)
        return c

    # ---- 跨 Agent 协同 ----
    def spawn_child(self, subtask):
        return self.cross.spawn_child(self.anchor.store.get(), subtask)

    def validate_child(self, child_output):
        return self.cross.validate(self.anchor.store.get(), child_output)

    # ---- 状态 / 锁档 ----
    def status(self):
        root, _ = self.lake.merkle_root()
        return {
            "anchor": ANCHOR,
            "did": DID,
            "level": self.breaker.level,
            "steps": self.step_count,
            "datalake_root_hash": root,
            "breaker_history": self.breaker.history[-5:],
            "self_heal_actions": self.heal.actions[-5:],
        }

    def lock(self):
        return self.lake.lock()
