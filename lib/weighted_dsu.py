class WeightedDSU:
    """重み付きUnionFind。各頂点の値 x の差を管理する。"""

    def __init__(self, n):
        self.par = [-1] * n
        self.w = [0] * n  # w[v] = x[v] - x[親]

    def leader(self, v):
        path = []
        while self.par[v] >= 0:
            path.append(v)
            v = self.par[v]
        acc = 0
        for u in reversed(path):
            acc += self.w[u]
            self.w[u] = acc
            self.par[u] = v
        return v

    def merge(self, a, b, d):
        """x[b] - x[a] = d を追加する。既存の情報と矛盾したら False。"""
        ra, rb = self.leader(a), self.leader(b)
        if ra == rb:
            return self.w[b] - self.w[a] == d
        d += self.w[a] - self.w[b]  # x[rb] - x[ra]
        if self.par[ra] > self.par[rb]:
            ra, rb, d = rb, ra, -d
        self.par[ra] += self.par[rb]
        self.par[rb] = ra
        self.w[rb] = d
        return True

    def diff(self, a, b):
        """x[b] - x[a]。まだ決まらないときは None。"""
        if self.leader(a) != self.leader(b):
            return None
        return self.w[b] - self.w[a]
