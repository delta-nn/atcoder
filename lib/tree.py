class Tree:
    """根付き木。G は隣接リスト。order は根から順（逆順に見れば葉から処理できる）。"""

    def __init__(self, G, root=0):
        n = len(G)
        self.parent = parent = [-1] * n
        self.depth = depth = [0] * n
        self.order = order = [root]
        for v in order:
            for u in G[v]:
                if u != parent[v]:
                    parent[u] = v
                    depth[u] = depth[v] + 1
                    order.append(u)
        self.size = size = [1] * n
        for v in reversed(order[1:]):
            size[parent[v]] += size[v]
        # HL分解。head[v] は v を含む重い道の先頭
        heavy = [-1] * n
        for v in order[1:]:
            p = parent[v]
            if heavy[p] == -1 or size[v] > size[heavy[p]]:
                heavy[p] = v
        self.head = head = [0] * n
        for v in order:
            p = parent[v]
            head[v] = head[p] if p != -1 and heavy[p] == v else v

    def lca(self, u, v):
        """最小共通祖先。O(log N)"""
        head, depth, parent = self.head, self.depth, self.parent
        while head[u] != head[v]:
            if depth[head[u]] < depth[head[v]]:
                u, v = v, u
            u = parent[head[u]]
        return u if depth[u] < depth[v] else v

    def dist(self, u, v):
        """u-v 間の辺の本数。O(log N)"""
        return self.depth[u] + self.depth[v] - 2 * self.depth[self.lca(u, v)]


def rerooting(G, op, e, lift):
    """全方位木DP。すべての頂点について、そこを根としたときのDP値を返す。

    op(a, b): 子の寄与の合成（結合的・可換）、e: 単位元
    lift(x, v, u): v を根とする部分木の合成値 x を、親 u への寄与に変える
    返り値 ans[v] は、v の全方向の寄与を op でまとめた値。
    """
    t = Tree(G)
    n = len(G)
    down = [e] * n
    for v in reversed(t.order[1:]):
        p = t.parent[v]
        down[p] = op(down[p], lift(down[v], v, p))
    up = [e] * n  # 親方向からの寄与
    ans = [e] * n
    for v in t.order:
        ch = [u for u in G[v] if u != t.parent[v]]
        vals = [lift(down[u], u, v) for u in ch]
        right = [e] * (len(ch) + 1)
        for i in range(len(ch) - 1, -1, -1):
            right[i] = op(vals[i], right[i + 1])
        left = up[v]
        ans[v] = op(left, right[0])
        for i, u in enumerate(ch):
            up[u] = lift(op(left, right[i + 1]), v, u)
            left = op(left, vals[i])
    return ans
