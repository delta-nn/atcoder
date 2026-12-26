from random import randrange


class RollingHash:
    """文字列や整数列の部分列ハッシュ。基数は実行ごとに乱数で、全インスタンス共通。"""

    MOD = (1 << 61) - 1
    BASE = randrange(1 << 32, MOD - 1)
    _pow = [1]

    def __init__(self, s):
        mod, base = self.MOD, self.BASE
        self.h = h = [0]
        for c in s:
            h.append((h[-1] * base + (ord(c) if isinstance(c, str) else c) + 1) % mod)
        p = self._pow
        while len(p) < len(h):
            p.append(p[-1] * base % mod)

    def get(self, l, r):
        """[l, r) のハッシュ値。O(1)"""
        return (self.h[r] - self.h[l] * self._pow[r - l]) % self.MOD


def lcp(a, i, b, j):
    """a[i:] と b[j:] の最長共通接頭辞の長さ（a, b は RollingHash）。O(log N)"""
    ok, ng = 0, min(len(a.h) - i, len(b.h) - j)
    while ng - ok > 1:
        m = (ok + ng) // 2
        if a.get(i, i + m) == b.get(j, j + m):
            ok = m
        else:
            ng = m
    return ok
