class Comb:
    """mod 素数での階乗・二項係数。0 <= n <= max_n < mod で使う。前計算 O(max_n)"""

    def __init__(self, max_n, mod=998244353):
        self.mod = mod
        self.fact = f = [1] * (max_n + 1)
        for i in range(1, max_n + 1):
            f[i] = f[i - 1] * i % mod
        self.inv_fact = g = [1] * (max_n + 1)
        g[max_n] = pow(f[max_n], mod - 2, mod)
        for i in range(max_n, 0, -1):
            g[i - 1] = g[i] * i % mod

    def C(self, n, r):
        """n個からr個を選ぶ。範囲外は0。"""
        if r < 0 or r > n:
            return 0
        return self.fact[n] * self.inv_fact[r] % self.mod * self.inv_fact[n - r] % self.mod

    def P(self, n, r):
        """n個からr個を並べる。範囲外は0。"""
        if r < 0 or r > n:
            return 0
        return self.fact[n] * self.inv_fact[n - r] % self.mod

    def H(self, n, r):
        """n種類から重複を許してr個を選ぶ。n+r-1 <= max_n が必要。"""
        if n == 0:
            return 1 if r == 0 else 0
        return self.C(n + r - 1, r)
