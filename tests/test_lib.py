"""ライブラリを愚直解と比べるテスト。実行: python -m unittest discover tests"""
import sys
import unittest
from itertools import combinations
from math import comb
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from lib.comb import Comb
from lib.cumsum2d import CumSum2D
from lib.graph import bfs, dijkstra, restore_path, topological_sort
from lib.primes import divisors, factorize, min_factor_table
from lib.rolling_hash import RollingHash, lcp
from lib.search import binary_search
from lib.sequence import compress, inversions, lis, run_length
from lib.tree import Tree, rerooting
from lib.weighted_dsu import WeightedDSU
from lib.xor_basis import XorBasis

R = Random(1)


def random_tree(n):
    G = [[] for _ in range(n)]
    label = list(range(n))
    R.shuffle(label)
    for i in range(1, n):
        a, b = label[i], label[R.randrange(i)]
        G[a].append(b)
        G[b].append(a)
    return G


class TestLib(unittest.TestCase):
    def test_graph(self):
        for _ in range(200):
            n = R.randint(1, 8)
            E = [(R.randrange(n), R.randrange(n), R.randint(0, 9)) for _ in range(R.randint(0, 14))]
            for unit in (False, True):
                INF = 1 << 60
                D = [[0 if i == j else INF for j in range(n)] for i in range(n)]
                G = [[] for _ in range(n)]
                W = {}
                for a, b, c in E:
                    c = 1 if unit else c
                    G[a].append((b, c))
                    D[a][b] = min(D[a][b], c)
                    W[a, b] = min(W.get((a, b), INF), c)
                for k in range(n):
                    for i in range(n):
                        for j in range(n):
                            D[i][j] = min(D[i][j], D[i][k] + D[k][j])
                dist, prev = dijkstra(G, 0)
                self.assertEqual(dist, D[0])
                for v in range(n):
                    if dist[v] < INF:
                        p = restore_path(prev, v)
                        self.assertEqual((p[0], p[-1]), (0, v))
                        self.assertEqual(sum(W[x] for x in zip(p, p[1:])), dist[v])
                if unit:
                    H = [[u for u, _ in g] for g in G]
                    S = [0, n - 1]
                    want = [min(D[s][v] for s in S) for v in range(n)]
                    self.assertEqual(bfs(H, S), [-1 if x == INF else x for x in want])
                    order = topological_sort(H)
                    cyclic = any(a == b or (D[a][b] < INF and D[b][a] < INF) for a, b, _ in E)
                    self.assertEqual(order is None, cyclic)
                    if order:
                        self.assertEqual(sorted(order), list(range(n)))
                        self.assertTrue(all(order.index(a) < order.index(b) for a, b, _ in E))

    def test_tree(self):
        for _ in range(150):
            n = R.randint(1, 12)
            G = random_tree(n)
            D = [bfs(G, [s]) for s in range(n)]
            root = R.randrange(n)
            t = Tree(G, root)
            for u in range(n):
                self.assertEqual(t.size[u], sum(D[root][v] == D[root][u] + D[u][v] for v in range(n)))
                for v in range(n):
                    self.assertEqual(t.dist(u, v), D[u][v])
                    lca = t.lca(u, v)
                    self.assertEqual(D[u][lca] + D[lca][v], D[u][v])
                    self.assertEqual(D[root][lca] * 2, D[root][u] + D[root][v] - D[u][v])
            ecc = rerooting(G, max, 0, lambda x, v, u: x + 1)
            self.assertEqual(ecc, [max(d) for d in D])
            # 重み w[v] が子側と親側で違っても正しいか（距離の総和）
            w = [R.randint(1, 9) for _ in range(n)]
            f = rerooting(
                G,
                lambda a, b: (a[0] + b[0], a[1] + b[1]),
                (0, 0),
                lambda x, v, u: (x[0] + x[1] + w[v], x[1] + w[v]),
            )
            self.assertEqual([x[0] for x in f], [sum(d * c for d, c in zip(r, w)) for r in D])

    def test_weighted_dsu(self):
        for _ in range(200):
            n = R.randint(1, 8)
            uf = WeightedDSU(n)
            comp = [{i: 0} for i in range(n)]  # 愚直: 連結成分ごとの値
            for _ in range(20):
                a, b, d = R.randrange(n), R.randrange(n), R.randint(-2, 2)
                if R.random() < 0.6:
                    A, B = comp[a], comp[b]
                    if A is B:
                        self.assertEqual(uf.merge(a, b, d), B[b] - A[a] == d)
                    else:
                        self.assertTrue(uf.merge(a, b, d))
                        s = A[a] + d - B[b]
                        A.update({k: x + s for k, x in B.items()})
                        for k in A:
                            comp[k] = A
                want = comp[a][b] - comp[a][a] if b in comp[a] else None
                self.assertEqual(uf.diff(a, b), want)

    def test_math(self):
        c = Comb(40, 1009)
        for n in range(21):
            for r in range(-1, 21):
                want = comb(n, r) if 0 <= r <= n else 0
                self.assertEqual(c.C(n, r), want % 1009)
                f = 1
                for i in range(max(r, 0)):
                    f *= n - i
                self.assertEqual(c.P(n, r), f % 1009 if 0 <= r <= n else 0)
                if r >= 0:
                    self.assertEqual(c.H(n, r), (comb(n + r - 1, r) if n else int(r == 0)) % 1009)
        t = min_factor_table(500)
        for n in range(1, 501):
            d = [i for i in range(1, n + 1) if n % i == 0]
            self.assertEqual(divisors(n), d)
            f = factorize(n)
            self.assertEqual(f, factorize(n, t))
            x = 1
            for p, e in f.items():
                self.assertEqual(len(divisors(p)), 2)
                x *= p**e
            self.assertEqual(x, n)

    def test_sequence(self):
        for _ in range(300):
            A = [R.randint(-3, 4) for _ in range(R.randint(0, 8))]
            n = len(A)
            B, vals = compress(A)
            self.assertEqual([vals[i] for i in B], A)
            self.assertEqual(vals, sorted(set(A)))
            rl = run_length(A)
            self.assertEqual([x for x, k in rl for _ in range(k)], A)
            self.assertTrue(all(p[0] != q[0] for p, q in zip(rl, rl[1:])))
            self.assertEqual(inversions(A), sum(x > y for x, y in combinations(A, 2)))
            for strict in (True, False):
                good = lambda s: all(x < y or (not strict and x == y) for x, y in zip(s, s[1:]))
                best = max(k for k in range(n + 1) if any(good(s) for s in combinations(A, k)))
                got = lis(A, strict)
                self.assertEqual(len(got), best)
                self.assertEqual(got, sorted(set(got)))
                self.assertTrue(good([A[i] for i in got]))

    def test_others(self):
        for _ in range(200):
            h, w = R.randint(1, 5), R.randint(1, 5)
            A = [[R.randint(-9, 9) for _ in range(w)] for _ in range(h)]
            i1, i2 = sorted((R.randint(0, h), R.randint(0, h)))
            j1, j2 = sorted((R.randint(0, w), R.randint(0, w)))
            self.assertEqual(CumSum2D(A).sum(i1, j1, i2, j2), sum(sum(r[j1:j2]) for r in A[i1:i2]))

            x = R.randint(0, 50)
            self.assertEqual(binary_search(-1, 51, lambda m: m <= x), x)
            self.assertEqual(binary_search(51, -1, lambda m: m >= x), x)

            s = "".join(R.choice("ab") for _ in range(8))
            t = "".join(R.choice("ab") for _ in range(6))
            a, b = RollingHash(s), RollingHash(t)
            i, j = R.randint(0, 8), R.randint(0, 6)
            k = 0
            while i + k < 8 and j + k < 6 and s[i + k] == t[j + k]:
                k += 1
            self.assertEqual(lcp(a, i, b, j), k)
            self.assertEqual(a.get(i, i + k), b.get(j, j + k))

            V = [R.randint(0, 31) for _ in range(R.randint(0, 5))]
            span = {0}
            for v in V:
                span |= {y ^ v for y in span}
            xb = XorBasis(V)
            self.assertEqual({y for y in range(32) if y in xb}, span)
            self.assertEqual(2 ** len(xb.basis), len(span))
            self.assertEqual(xb.max(), max(span))


if __name__ == "__main__":
    unittest.main()
