def binary_search(ok, ng, pred):
    """整数の二分探索。pred(ok) は真、pred(ng) は偽とみなし、境界のok側を返す。ok > ng でもよい。"""
    while abs(ok - ng) > 1:
        mid = (ok + ng) // 2
        if pred(mid):
            ok = mid
        else:
            ng = mid
    return ok
