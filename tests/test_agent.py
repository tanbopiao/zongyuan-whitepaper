"""YuanAgent 自测套件（纯标准库，直接运行：python tests/test_agent.py）。

聚焦确定性行为：数据湖 Merkle 稳定性、只读锚定、L2 只追加不覆盖、
死循环检测、三级熔断连续升级、MCP 工具分发。
"""
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from yuan_agent import DataLake, GoalAnchorOperator, YuanAgent  # noqa: E402
from yuan_agent.circuit import LEVEL_L1, LEVEL_L2, LEVEL_L3  # noqa: E402
from yuan_agent.embeddings import LexicalEmbeddingProvider  # noqa: E402


def test_datalake_merkle_and_lock():
    root = tempfile.mkdtemp(prefix="yl_")
    try:
        lake = DataLake(root)
        lake.append("L0_raw", "s1", "obs-1")
        lake.append("L1_detail", "goal", {"text": "x"})
        r1, _ = lake.merkle_root()
        lock = lake.lock()
        assert lock["root_hash"] == r1 and lock["records"] == 2
        assert lock["anchor"] == "Ω₀⊂⊙∞⊂Ω" and lock["did"] == "DID-BR-000002"
        # 追加后根哈希应变化
        lake.append("L0_raw", "s2", "obs-2")
        r2, _ = lake.merkle_root()
        assert r2 != r1
        print("[PASS] datalake merkle + lock")
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_l2_no_overwrite():
    root = tempfile.mkdtemp(prefix="yl_")
    try:
        lake = DataLake(root)
        lake.append("L2_summary", "truth-1", "v1")
        try:
            lake.append("L2_summary", "truth-1", "v2")
            raise AssertionError("should have raised")
        except RuntimeError:
            pass
        print("[PASS] L2 append-only-no-overwrite")
    finally:
        shutil.rmtree(root, ignore_errors=True)


def test_goal_readonly():
    op = GoalAnchorOperator(LexicalEmbeddingProvider())
    op.anchor({"text": "目标"})
    try:
        op.store.update({"text": "改目标"})
        raise AssertionError("should have raised")
    except RuntimeError:
        pass
    print("[PASS] goal read-only anchor")


def test_deadloop_and_escalation():
    agent = YuanAgent(datalake_root=tempfile.mkdtemp(prefix="yl_"),
                      provider=LexicalEmbeddingProvider())
    agent.anchor_goal({"text": "执行数据湖分层持久化设计任务"})
    # 连续 3 次相同签名 → 死循环 → L2
    for _ in range(3):
        r = agent.record_action("retry_search")
    assert r["dead_loop"] is True
    assert agent.breaker.level == LEVEL_L2
    # 连续 3 次 L2 → L3
    for _ in range(6):
        agent.record_action("retry_search")
    assert agent.breaker.level == LEVEL_L3
    print("[PASS] dead-loop detection + L2/L3 escalation")


def test_pipeline_runs():
    agent = YuanAgent(datalake_root=tempfile.mkdtemp(prefix="yl_"),
                      provider=LexicalEmbeddingProvider())
    agent.anchor_goal({"text": "整理数据湖持久层架构并输出分层设计"})
    for text in ["梳理 L0 原始观测层", "细化 L2 真值库策略", "设计 Merkle 锁档流程"]:
        out = agent.before_step(text)
        assert "level" in out and "align" in out
    st = agent.status()
    assert st["steps"] == 3 and st["datalake_root_hash"]
    child = agent.spawn_child("子任务：校验锁档")
    assert child["subtask"] == "子任务：校验锁档"
    print("[PASS] end-to-end pipeline")


def main():
    test_datalake_merkle_and_lock()
    test_l2_no_overwrite()
    test_goal_readonly()
    test_deadloop_and_escalation()
    test_pipeline_runs()
    print("\nALL TESTS PASSED ✅")


if __name__ == "__main__":
    main()
