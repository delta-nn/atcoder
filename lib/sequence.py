from bisect import bisect_left, bisect_right


def compress(A):
    """座標圧縮。(各要素の順位, 順位から元の値へのリスト) を返す。O(N log N)"""
    vals = sorted(set(A))
    idx = {x: i for i, x in enumerate(vals)}
    return [idx[x] for x in A], vals


def run_length(A):
    """連長圧縮。[(値, 連続数), ...] O(N)"""
    res = []
    for x in A:
        if res and res[-1][0] == x:
            res[-1][1] += 1
        else:
            res.append([x, 1])
    return [(x, c) for x, c in res]


def lis(A, strict=True):
    """最長増加部分列の1つを、添字のリストで返す。strict=False なら広義。O(N log N)"""
    find = bisect_left if strict else bisect_right
    last, at = [], []
    prev = [-1] * len(A)
    for i, x in enumerate(A):
        k = find(last, x)
        if k:
            prev[i] = at[k - 1]
        if k == len(last):
            last.append(x)
            at.append(i)
        else:
            last[k] = x
            at[k] = i
    res = []
    i = at[-1] if at else -1
    while i != -1:
        res.append(i)
        i = prev[i]
    return res[::-1]


def inversions(A):
    """転倒数（i < j かつ A[i] > A[j] の組の数）。O(N log N)"""
    B, vals = compress(A)
    n = len(vals)
    bit = [0] * (n + 1)
    total = 0
    for seen, x in enumerate(B):
        i, le = x + 1, 0
        while i:
            le += bit[i]
            i &= i - 1
        total += seen - le
        i = x + 1
        while i <= n:
            bit[i] += 1
            i += i & -i
    return total
