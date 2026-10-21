"""YuanAgent 命令行：demo / status / lock。

用法：
    python -m yuan_agent.cli demo --datalake ./yuan_datalake
    python -m yuan_agent.cli status --datalake ./yuan_datalake
    python -m yuan_agent.cli lock --datalake ./yuan_datalake
"""
import argparse
import json

from .agent import YuanAgent


def _demo(datalake):
    agent = YuanAgent(datalake_root=datalake)
    agent.anchor_goal({"text": "调研并整理数据湖持久层架构，输出分层设计方案"})
    plan = [
        "梳理数据湖分层 L0 到 L4 的职责边界",
        "细化 L2 网关真值库的只追加策略",
        "设计 Merkle 哈希锁档与根哈希校验流程",
        "顺便看一下今天的股市行情怎么样",   # 离题步
        "回到主题：补充 L4 应用资产镜像导出方案",
        "补充分层持久化的故障回退机制",
    ]
    for text in plan:
        r = agent.before_step(text)
        agent.record_action(text)  # 正常步签名互不相同
    # 构造真实死循环：不同文本 + 相同签名
    for _ in range(3):
        agent.record_action("retry_search")
    print(json.dumps(agent.status(), ensure_ascii=False, indent=2, default=str))


def main(argv=None):
    p = argparse.ArgumentParser(prog="yuan-agent",
                                description="ZONGYUAN-ROOT 高阶自治智能体内核（数据湖持久层）")
    sub = p.add_subparsers(dest="cmd")

    d = sub.add_parser("demo", help="运行内置演示场景（正常/漂移/死循环 → 熔断）")
    d.add_argument("--datalake", default="./yuan_datalake")

    s = sub.add_parser("status", help="查看智能体状态快照")
    s.add_argument("--datalake", default="./yuan_datalake")

    lk = sub.add_parser("lock", help="数据湖全域锁档（Merkle 根哈希）")
    lk.add_argument("--datalake", default="./yuan_datalake")

    args = p.parse_args(argv)

    if args.cmd == "demo":
        _demo(args.datalake)
    elif args.cmd == "status":
        print(json.dumps(YuanAgent(datalake_root=args.datalake).status(),
                         ensure_ascii=False, indent=2, default=str))
    elif args.cmd == "lock":
        print(json.dumps(YuanAgent(datalake_root=args.datalake).lock(),
                         ensure_ascii=False, indent=2, default=str))
    else:
        p.print_help()


if __name__ == "__main__":
    main()
