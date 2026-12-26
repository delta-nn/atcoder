class XorBasis:
    """XORの基底。len(b.basis) が次元で、作れる値は 2**次元 通り。"""

    def __init__(self, A=()):
        self.basis = []
        for x in A:
            self.add(x)

    def reduce(self, x):
        for b in self.basis:
            x = min(x, x ^ b)
        return x

    def add(self, x):
        """追加する。既に作れる値なら False。O(次元)"""
        x = self.reduce(x)
        if x == 0:
            return False
        self.basis.append(x)
        return True

    def __contains__(self, x):
        """x が部分集合のXORで作れるか（空集合の0を含む）"""
        return self.reduce(x) == 0

    def max(self):
        """作れる最大値"""
        r = 0
        for b in sorted(self.basis, reverse=True):
            r = max(r, r ^ b)
        return r
