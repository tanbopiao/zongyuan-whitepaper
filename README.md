# YuanAgent · ZONGYUAN-ROOT 高阶自治智能体内核（数据湖持久层）

> 确权标识：Ω₀⊂⊙∞⊂Ω ｜ DID：DID-BR-000002 ｜ 本体主权根：Ω-TAN-7-001
> 提炼自 ZONGYUAN-ROOT 元极恒一自治体系的高价值架构，以**可控自治**为核心的高阶智能体内核。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Zero-dep core](https://img.shields.io/badge/core-zero--dependency-brightgreen.svg)]()

**YuanAgent** 是一套面向大模型 Agent 多步推理的**意图漂移防控 + 数据湖持久层**内核。它把「目标锚定 → 语义漂移监测 → 行为风控 → 跨 Agent 协同 → 三级熔断自愈」与「L0–L4 分层持久化 + Merkle 哈希锁档」收敛为一个可插拔、低侵入、可观测的自治智能体，解决多步推理中的目标跑偏、死循环、无效推理、上下文熵增与故障不可恢复问题。

## 核心能力（五大算子 + 数据湖持久层）

| 模块 | 能力 | 关键阈值 |
|------|------|----------|
| `anchoring` | 目标结构化锚定（只读锁档，运行期禁改） | 对齐相似度 < 0.75 → L1 |
| `drift` | 语义漂移监测（相邻步距离差 / 绝对距离 + 步数管控） | 差 > 0.3 或 绝对 > 0.5；步数 ≤ 20 |
| `behavior` | 行为风控（死循环 / 资源预算 / 上下文饱和度） | 连续 3 次重复 → L2；上下文 ≥ 90% 重锚定 |
| `cross_agent` | 跨 Agent 协同（父目标完整传递 + 一致性校验 + 血缘溯源） | 子输出相似度 < 0.6 → 拦截 |
| `circuit` | 三级熔断自愈（L1 预警 / L2 限制 / L3 终止） | 连续 2×L1→L2；连续 3×L2→L3 |
| `datalake` | L0–L4 分层持久层 + Merkle-DAG 哈希锁档 + Ω 锚点确权 | 只追加不删不改；改写即失配回退 |

## 架构

```
                 ┌───────────────────────────────────────────┐
   推理步 ─────▶ │  YuanAgent 门面（agent.py）                │
                 │  ─────────────────────────────────────── │
                 │  ① anchoring  目标只读锚定 + 对齐校验      │
                 │  ② drift      语义漂移 + 步数管控          │
                 │  ③ behavior   死循环 / 资源 / 上下文饱和度 │
                 │  ④ cross_agent 父子目标一致性              │
                 │  ⑤ circuit    三级熔断 + self_heal 自愈    │
                 │  ⑥ datalake   L0–L4 持久化 + Merkle 锁档   │
                 └───────────────────┬───────────────────────┘
                                     │  append / merkle_root / lock
                                     ▼
                       数据湖持久层（datalake/）
                       L0_raw→L1_detail→L2_summary→L3_labels→L4_app
```

## 安装

```bash
git clone <this-repo>
cd zongyuan-root-agent
# 核心零依赖，直接可用；可选接入 BGE-m3 提升语义判别力（见 requirements.txt）
```

## 快速开始

### 作为库使用

```python
from yuan_agent import YuanAgent

agent = YuanAgent(datalake_root="./yuan_datalake")
agent.anchor_goal({"text": "设计数据湖持久层，输出 L0-L4 分层架构与锁档方案"})

r = agent.before_step("梳理数据湖 L0 到 L4 分层职责")
print(r["level"], r["align"])          # NORMAL 0.xx

agent.record_action("retry_search")     # 连续 3 次相同签名 → 死循环 → L2

print(agent.status())                   # 状态快照（含数据湖根哈希）
print(agent.lock())                     # 全域锁档（Merkle 根哈希）
```

### 命令行

```bash
python -m yuan_agent.cli demo    # 内置场景：正常 / 漂移 / 死循环 → 熔断
python -m yuan_agent.cli status
python -m yuan_agent.cli lock
```

### 作为 MCP 智能体工具（stdio JSON-RPC）

```bash
python -m yuan_agent.mcp_server
# 支持 initialize / tools/list / tools/call，
# 暴露 anchor_goal / before_step / record_action / check_context /
#      spawn_child / validate_child / status / lock 八个工具。
```

## 自测

```bash
python tests/test_agent.py
# 覆盖：Merkle 稳定性、只读锚定、L2 只追加不覆盖、死循环检测、L2/L3 连续升级、端到端管线
```

## 设计哲学

- **可控自治**：每一步推理都经目标对齐与漂移校验，熔断分级递进，不带病运行。
- **可追溯 / 可恢复**：数据湖分层只追加 + Merkle 哈希锁档，任何改写即失配回退。
- **低侵入 / 可插拔**：算子解耦，`provider`（嵌入）可替换（词法降级 ↔ BGE-m3）。
- **零硬依赖核心**：核心引擎纯标准库；生产语义判别力可选接入 BGE-m3。

## 目录结构

```
yuan_agent/
  __init__.py      # 导出 YuanAgent / DataLake / 常量
  similarity.py    # 余弦相似度（纯标准库）
  embeddings.py    # 词法降级 + 可选 BGE-m3（懒加载）
  anchoring.py     # 目标锚定算子（只读锁档）
  drift.py         # 语义漂移监测算子
  behavior.py      # 行为风控监测算子
  cross_agent.py   # 跨 Agent 协同校验算子
  circuit.py       # 三级熔断调度算子
  self_heal.py     # 自愈引擎
  datalake.py      # 数据湖持久层（L0-L4 + Merkle 锁档）
  agent.py         # YuanAgent 门面
  mcp_server.py    # MCP stdio JSON-RPC 服务
  cli.py           # 命令行
tests/  examples/  requirements.txt  LICENSE
```

## 许可证

[MIT](LICENSE)
