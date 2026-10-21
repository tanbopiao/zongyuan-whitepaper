"""YuanAgent 低侵入使用示例。

演示：锚定目标 → 步前校验（正常/漂移）→ 动作风控（死循环）→ 跨Agent协同 → 状态/锁档。
运行：python examples/demo.py
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from yuan_agent import YuanAgent  # noqa: E402


def main():
    agent = YuanAgent(datalake_root="./yuan_datalake")
    agent.anchor_goal({"text": "设计数据湖持久层，输出 L0-L4 分层架构与锁档方案"})

    steps = [
        "梳理数据湖 L0 到 L4 分层职责",
        "细化 L2 网关真值库只追加策略",
        "设计 Merkle 哈希锁档与根哈希校验",
        "今天午饭吃什么比较合适",              # 离题步 → 触发对齐/漂移
        "回到主题：补充 L4 应用资产镜像导出",
    ]
    for text in steps:
        r = agent.before_step(text)
        agent.record_action(text)  # 正常步签名互不相同
        print("step %-2d level=%s align=%.3f drift=%s"
              % (r["step"], r["level"], r["align"], r["drift"]["drift"]))

    # 构造真实死循环（不同文本 + 相同签名）
    for _ in range(3):
        agent.record_action("retry_search")

    # 跨 Agent 协同
    agent.spawn_child("子任务：复核根哈希一致性")

    import json
    print("\n=== status ===")
    print(json.dumps(agent.status(), ensure_ascii=False, indent=2, default=str))


if __name__ == "__main__":
    main()
