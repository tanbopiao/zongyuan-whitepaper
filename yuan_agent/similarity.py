"""余弦相似度 / 距离（纯标准库，零硬依赖）。"""
import math


def cosine(a, b):
    """两个稠密向量的余弦相似度；空向量或零范数返回 0.0。"""
    if not a or not b:
        return 0.0
    n = min(len(a), len(b))
    dot = 0.0
    na = 0.0
    nb = 0.0
    for i in range(n):
        dot += a[i] * b[i]
    for x in a:
        na += x * x
    for x in b:
        nb += x * x
    if na == 0.0 or nb == 0.0:
        return 0.0
    return dot / (math.sqrt(na) * math.sqrt(nb))


def cosine_distance(a, b):
    """余弦距离 = 1 - 余弦相似度，范围 [0, 2]。"""
    return 1.0 - cosine(a, b)
