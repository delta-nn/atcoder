from collections import deque
from heapq import heappop, heappush


def bfs(G, starts):
    """重みなし最短距離。G[v] は隣接頂点のリスト、starts は始点のリスト。届かない点は -1。O(N+M)"""
    dist = [-1] * len(G)
    for s in starts:
        dist[s] = 0
    q = deque(starts)
    while q:
        v = q.popleft()
        for u in G[v]:
            if dist[u] == -1:
                dist[u] = dist[v] + 1
                q.append(u)
    return dist


def dijkstra(G, start, inf=1 << 60):
    """非負重みの最短距離。G[v] は (隣接頂点, 重み) のリスト。(dist, prev) を返す。O((N+M) log M)"""
    dist = [inf] * len(G)
    prev = [-1] * len(G)
    dist[start] = 0
    hq = [(0, start)]
    while hq:
        d, v = heappop(hq)
        if d > dist[v]:
            continue
        for u, w in G[v]:
            nd = d + w
            if nd < dist[u]:
                dist[u] = nd
                prev[u] = v
                heappush(hq, (nd, u))
    return dist, prev


def restore_path(prev, goal):
    """dijkstra の prev から、始点から goal までの頂点列を作る。goal に届くときだけ使う。"""
    path = [goal]
    while prev[path[-1]] != -1:
        path.append(prev[path[-1]])
    return path[::-1]


def topological_sort(G):
    """有向グラフのトポロジカル順。閉路があれば None。O(N+M)"""
    deg = [0] * len(G)
    for g in G:
        for u in g:
            deg[u] += 1
    order = [v for v in range(len(G)) if deg[v] == 0]
    for v in order:
        for u in G[v]:
            deg[u] -= 1
            if deg[u] == 0:
                order.append(u)
    return order if len(order) == len(G) else None
