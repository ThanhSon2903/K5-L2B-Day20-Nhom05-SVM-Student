"""Ghép cặp chi phí nhỏ nhất (thuật toán Hungarian / Kuhn–Munkres), thuần Python, O(n³)."""
from __future__ import annotations


def solve(cost: list[list[float]]) -> list[tuple[int, int]]:
    """Trả về các cặp (hàng, cột) có tổng chi phí nhỏ nhất. Ma trận chữ nhật được đệm thành vuông.

    Chỉ trả về cặp thật (không trả cặp với hàng/cột đệm).
    """
    n_rows = len(cost)
    n_cols = len(cost[0]) if n_rows else 0
    if n_rows == 0 or n_cols == 0:
        return []
    n = max(n_rows, n_cols)
    big = max(max(r) for r in cost) + 1.0
    a = [[0.0] * (n + 1)]
    for i in range(n):
        row = [0.0]
        for j in range(n):
            row.append(cost[i][j] if i < n_rows and j < n_cols else big)
        a.append(row)

    inf = float("inf")
    u = [0.0] * (n + 1)
    v = [0.0] * (n + 1)
    p = [0] * (n + 1)
    way = [0] * (n + 1)
    for i in range(1, n + 1):
        p[0] = i
        j0 = 0
        minv = [inf] * (n + 1)
        used = [False] * (n + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], inf, 0
            for j in range(1, n + 1):
                if not used[j]:
                    cur = a[i0][j] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(n + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while True:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
            if j0 == 0:
                break
    pairs = []
    for j in range(1, n + 1):
        i = p[j]
        if i and i <= n_rows and j <= n_cols:
            pairs.append((i - 1, j - 1))
    return sorted(pairs)
