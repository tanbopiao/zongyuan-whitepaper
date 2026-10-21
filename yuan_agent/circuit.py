"""三级熔断自愈调度算子：L1 预警 / L2 限制 / L3 终止。

- 连续 l1_to_l2（默认 2）次 L1 → 升级 L2；
- 连续 l2_to_l3（默认 3）次 L2 → 升级 L3（终止并出故障报告）；
- 干净步自动 recover，逐级复位。
"""

LEVEL_NORMAL = "NORMAL"
LEVEL_L1 = "L1"
LEVEL_L2 = "L2"
LEVEL_L3 = "L3"


class CircuitBreaker:
    def __init__(self, l1_to_l2=2, l2_to_l3=3):
        self.level = LEVEL_NORMAL
        self.l1_to_l2 = l1_to_l2
        self.l2_to_l3 = l2_to_l3
        self._l1 = 0
        self._l2 = 0
        self.history = []

    def trigger_l1(self, reason):
        self._l1 += 1
        self.history.append((LEVEL_L1, reason))
        if self._l1 >= self.l1_to_l2:
            return self.trigger_l2("consecutive L1 x%d" % self._l1)
        self.level = LEVEL_L1
        return self.level

    def trigger_l2(self, reason):
        self._l2 += 1
        self.history.append((LEVEL_L2, reason))
        if self._l2 >= self.l2_to_l3:
            return self.trigger_l3("consecutive L2 x%d" % self._l2)
        self.level = LEVEL_L2
        return self.level

    def trigger_l3(self, reason):
        self.history.append((LEVEL_L3, reason))
        self.level = LEVEL_L3
        return self.level

    def recover_l1(self):
        self._l1 = 0
        if self.level == LEVEL_L1:
            self.level = LEVEL_NORMAL

    def recover_l2(self):
        self._l1 = 0
        self._l2 = 0
        if self.level == LEVEL_L2:
            self.level = LEVEL_NORMAL
