"""ZONGYUAN-ROOT 数据湖持久层：L0-L4 分层只追加 + Merkle 哈希锁档 + 锚点确权。

分层语义：
    L0_raw    原始观测 / 快照（只追加）
    L1_detail 明细真值（只追加）
    L2_summary 网关真值（只追加不删除不覆盖）
    L3_labels 标签 / 索引（可由下层重建）
    L4_app    应用资产 / 镜像（业务写入）

核心纪律：只追加不删除不覆盖；Merkle-DAG 根哈希固化，任何改写即失配回退。
"""
import hashlib
import json
import os
import time

ANCHOR = "Ω₀⊂⊙∞⊂Ω"
DID = "DID-BR-000002"

LAYERS = ["L0_raw", "L1_detail", "L2_summary", "L3_labels", "L4_app"]

WRITE_POLICY = {
    "L0_raw": "append_only",
    "L1_detail": "append_only",
    "L2_summary": "append_only_no_overwrite",
    "L3_labels": "rebuildable",
    "L4_app": "business_write",
}


def _sha256(b):
    return hashlib.sha256(b).hexdigest()


class DataLake:
    """分层数据湖持久层。"""

    def __init__(self, root):
        self.root = root
        os.makedirs(root, exist_ok=True)
        for layer in LAYERS:
            os.makedirs(os.path.join(root, layer), exist_ok=True)
        self._manifest = {layer: [] for layer in LAYERS}
        self._rebuild_manifest()

    def _layer_file(self, layer):
        return os.path.join(self.root, layer, "records.ndjson")

    def _rebuild_manifest(self):
        for layer in LAYERS:
            path = self._layer_file(layer)
            if not os.path.exists(path):
                continue
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    rec = json.loads(line)
                    self._manifest[layer].append((rec.get("key", ""), _sha256(line.encode("utf-8"))))

    def append(self, layer, key, value):
        if layer not in LAYERS:
            raise ValueError("unknown layer: %s" % layer)
        policy = WRITE_POLICY[layer]
        if policy == "append_only_no_overwrite":
            for existing_key, _ in self._manifest[layer]:
                if existing_key == key:
                    raise RuntimeError("L2 只追加不覆盖：key 已存在 %s" % key)
        rec = {
            "layer": layer,
            "key": key,
            "value": value,
            "anchor": ANCHOR,
            "did": DID,
            "ts": round(time.time(), 3),
        }
        line = json.dumps(rec, ensure_ascii=False)
        with open(self._layer_file(layer), "a", encoding="utf-8") as f:
            f.write(line + "\n")
        self._manifest[layer].append((key, _sha256(line.encode("utf-8"))))
        return rec

    def read(self, layer, key=None):
        out = []
        path = self._layer_file(layer)
        if not os.path.exists(path):
            return out
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                rec = json.loads(line)
                if key is None or rec.get("key") == key:
                    out.append(rec)
        return out

    def merkle_root(self):
        """Merkle-DAG 根哈希：逐层记录哈希两两合并，再合并层根。"""
        layer_roots = {}
        for layer in LAYERS:
            hashes = [h for _, h in self._manifest[layer]]
            layer_roots[layer] = self._merkle(hashes)
        combined = "".join(layer_roots[layer] for layer in LAYERS)
        return _sha256(combined.encode("utf-8")), layer_roots

    @staticmethod
    def _merkle(hashes):
        if not hashes:
            return _sha256(b"")
        level = list(hashes)
        while len(level) > 1:
            nxt = []
            for i in range(0, len(level) - 1, 2):
                nxt.append(_sha256((level[i] + level[i + 1]).encode("utf-8")))
            if len(level) % 2 == 1:
                nxt.append(level[-1])
            level = nxt
        return level[0]

    def lock(self):
        """全域锁档：导出根哈希与资产统计（ROM-DNA 固化）。"""
        root, layer_roots = self.merkle_root()
        return {
            "anchor": ANCHOR,
            "did": DID,
            "root_hash": root,
            "layer_roots": layer_roots,
            "records": sum(len(v) for v in self._manifest.values()),
            "locked_at": round(time.time(), 3),
        }
