"""MCP 风格 stdio JSON-RPC 服务（纯标准库）：把 YuanAgent 暴露为智能体工具。

支持 initialize / tools/list / tools/call，可被任意 MCP 客户端以子进程方式接入。
用法：python -m yuan_agent.mcp_server
"""
import json
import sys

from .agent import YuanAgent

TOOLS = {
    "anchor_goal": "锚定只读目标（运行期禁改）",
    "before_step": "推理步前置校验：目标对齐 / 语义漂移 / 步数 / 三级熔断",
    "record_action": "记录动作：死循环检测 / 资源预算风控",
    "check_context": "上下文饱和度校验（≥90% 触发重锚定）",
    "spawn_child": "派生子 Agent（父目标完整传递 + 血缘溯源）",
    "validate_child": "校验子 Agent 输出与父目标一致性（<0.6 拦截）",
    "status": "智能体状态快照",
    "lock": "数据湖全域锁档（Merkle 根哈希）",
}


def handle(agent, req):
    mid = req.get("id")
    method = req.get("method")
    params = req.get("params") or {}

    def ok(result):
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    def err(message):
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32000, "message": message}}

    try:
        if method == "initialize":
            return ok({
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "yuan-agent", "version": "1.0.0"},
            })
        if method == "tools/list":
            return ok({"tools": [
                {"name": k, "description": v, "inputSchema": {"type": "object"}}
                for k, v in TOOLS.items()
            ]})
        if method == "tools/call":
            name = params.get("name")
            args = params.get("arguments") or {}
            fn = getattr(agent, name, None)
            if not callable(fn):
                return err("unknown tool: %s" % name)
            result = fn(**args)
            return ok({"content": [{"type": "text",
                                    "text": json.dumps(result, ensure_ascii=False, default=str)}]})
        return err("unknown method: %s" % method)
    except Exception as exc:  # noqa: BLE001
        return err(str(exc))


def main():
    agent = YuanAgent()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except Exception:
            continue
        resp = handle(agent, req)
        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
