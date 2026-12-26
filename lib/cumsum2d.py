class CumSum2D:
    """二次元累積和。前計算 O(HW)"""

    def __init__(self, A):
        h, w = len(A), len(A[0])
        self.s = s = [[0] * (w + 1) for _ in range(h + 1)]
        for i in range(h):
            row = 0
            for j in range(w):
                row += A[i][j]
                s[i + 1][j + 1] = s[i][j + 1] + row

    def sum(self, i1, j1, i2, j2):
        """i1 <= i < i2, j1 <= j < j2 の合計。O(1)"""
        s = self.s
        return s[i2][j2] - s[i1][j2] - s[i2][j1] + s[i1][j1]
