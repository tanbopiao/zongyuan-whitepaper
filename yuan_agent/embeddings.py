"""嵌入提供者：词法降级（零依赖）+ 可选 BGE-m3（懒加载，缺失自动回退）。

核心引擎零硬依赖；生产环境语义判别力建议接入 BGE-m3（已内置懒加载通道）。
"""
import hashlib
import re


class EmbeddingProvider:
    """嵌入提供者抽象接口。"""

    name = "base"

    def encode_one(self, text):
        raise NotImplementedError

    def encode(self, texts):
        return [self.encode_one(t) for t in texts]


class LexicalEmbeddingProvider(EmbeddingProvider):
    """哈希桶词频向量（词法降级，零依赖）。

    中文按二元切分、英文按词切分，MD5 哈希到固定维度的词频向量。
    作为信息性降级方案，不保证语义判别力达标；生产请接 BGE-m3。
    """

    name = "lexical"

    def __init__(self, dim=256):
        self.dim = dim

    @staticmethod
    def _tokenize(text):
        text = (text or "").lower()
        en = re.findall(r"[a-z0-9]+", text)
        zh = re.findall(r"[\u4e00-\u9fff]", text)
        toks = list(en)
        toks += ["".join(zh[i:i + 2]) for i in range(0, max(len(zh) - 1, 0), 2)]
        return toks

    def encode_one(self, text):
        vec = [0.0] * self.dim
        for tok in self._tokenize(text):
            h = int(hashlib.md5(tok.encode("utf-8")).hexdigest(), 16)
            vec[h % self.dim] += 1.0
        return vec


class BGEM3EmbeddingProvider(EmbeddingProvider):
    """BAAI/bge-m3 生产嵌入（懒加载，不可用时 available=False）。"""

    name = "bge-m3"

    def __init__(self, model="BAAI/bge-m3"):
        self.model = model
        self._m = None
        self.available = self._try_load()

    def _try_load(self):
        try:
            from sentence_transformers import SentenceTransformer  # noqa
            self._m = SentenceTransformer(self.model)
            return True
        except Exception:
            return False

    def encode_one(self, text):
        if not self.available:
            raise RuntimeError("bge-m3 unavailable; use LexicalEmbeddingProvider")
        return self._m.encode(text, normalize_embeddings=True).tolist()


def default_provider():
    """优先 BGE-m3，缺失则词法降级。"""
    bge = BGEM3EmbeddingProvider()
    if bge.available:
        return bge
    return LexicalEmbeddingProvider()
