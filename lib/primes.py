def min_factor_table(n):
    """0..n の最小素因数の表。i が素数なら t[i] == i（i >= 2）。O(n log log n)"""
    t = list(range(n + 1))
    i = 2
    while i * i <= n:
        if t[i] == i:
            for j in range(i * i, n + 1, i):
                if t[j] == j:
                    t[j] = i
        i += 1
    return t


def factorize(n, table=None):
    """素因数分解 {素数: 指数}。table を渡すと O(log n)、なければ O(√n)"""
    res = {}
    if table is not None:
        while n > 1:
            p = table[n]
            res[p] = res.get(p, 0) + 1
            n //= p
        return res
    p = 2
    while p * p <= n:
        while n % p == 0:
            res[p] = res.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        res[n] = 1
    return res


def divisors(n):
    """約数の昇順リスト。O(√n)"""
    small, large = [], []
    i = 1
    while i * i <= n:
        if n % i == 0:
            small.append(i)
            if i * i != n:
                large.append(n // i)
        i += 1
    return small + large[::-1]
