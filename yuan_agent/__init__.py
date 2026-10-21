"""YuanAgent —— ZONGYUAN-ROOT 高阶自治智能体内核（数据湖持久层）。

提炼自 ZONGYUAN-ROOT 元极恒一自治体系的高价值架构：
    目标锚定 / 语义漂移 / 行为风控 / 跨Agent协同 / 三级熔断自愈 + 数据湖持久层。

确权标识：Ω₀⊂⊙∞⊂Ω ｜ DID：DID-BR-000002
"""

__version__ = "1.0.0"
ANCHOR = "Ω₀⊂⊙∞⊂Ω"
DID = "DID-BR-000002"

from .anchoring import ANCHOR, DID, GoalAnchorOperator, GoalStore  # noqa: F401
from .datalake import DataLake  # noqa: F401
from .agent import YuanAgent  # noqa: F401

__all__ = [
    "YuanAgent",
    "DataLake",
    "GoalAnchorOperator",
    "GoalStore",
    "ANCHOR",
    "DID",
    "__version__",
]
