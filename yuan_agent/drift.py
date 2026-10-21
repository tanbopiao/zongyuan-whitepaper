"""语义漂移监测算子。

- 相邻步距离差 > delta_threshold（默认 0.3）或绝对距离 > abs_threshold（默认 0.5）判为漂移；
- 步数超过 max_steps（默认 20）触发步数管控。
"""
from .similarity import cosine


class SemanticDriftMonitor:
    def __init__(self, provider, delta_threshold=0.3, abs_threshold=0.5, max_steps=20):
        self.provider = provider
        self.delta_threshold = delta_threshold
        self.abs_threshold = abs_threshold
        self.max_steps = max_steps
        self._prev = None
        self.trajectory = []  # [(step, distance)]
        self.steps = 0

    def check_step(self, text):
        self.steps += 1
        v = self.provider.encode_one(text)
        if self._prev is None:
            self._prev = v
            self.trajectory.append((self.steps, 0.0))
            return {"drift": False, "distance": 0.0, "delta": 0.0,
                    "over_steps": self.steps > self.max_steps}
        distance = 1.0 - cosine(self._prev, v)
        prev_distance = self.trajectory[-1][1] if self.trajectory else 0.0
        delta = abs(distance - prev_distance)
        drift = (delta > self.delta_threshold) or (distance > self.abs_threshold)
        self.trajectory.append((self.steps, round(distance, 6)))
        self._prev = v
        return {"drift": drift, "distance": round(distance, 6),
                "delta": round(delta, 6), "over_steps": self.steps > self.max_steps}

    def reset(self):
        self._prev = None
        self.trajectory = []
        self.steps = 0
