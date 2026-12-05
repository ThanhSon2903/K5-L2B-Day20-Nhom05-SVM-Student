"""Hình học thuần thư viện chuẩn: IoU hộp, IoU polygon chính xác theo dải ngang, độ lệch polyline."""
from __future__ import annotations

import math

Point = tuple[float, float]


def box_iou(a: list[Point], b: list[Point]) -> float:
    """IoU của hai hộp, mỗi hộp là [(xtl, ytl), (xbr, ybr)]."""
    (ax1, ay1), (ax2, ay2) = a[0], a[1]
    (bx1, by1), (bx2, by2) = b[0], b[1]
    iw = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    ih = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih
    union = (ax2 - ax1) * (ay2 - ay1) + (bx2 - bx1) * (by2 - by1) - inter
    return inter / union if union > 0 else 0.0


def _row_intervals(poly: list[Point], y: float) -> list[tuple[float, float]]:
    """Các khoảng x nằm trong polygon trên đường ngang y (quy tắc chẵn-lẻ)."""
    xs = []
    n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if (y1 <= y < y2) or (y2 <= y < y1):
            xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    xs.sort()
    return [(xs[i], xs[i + 1]) for i in range(0, len(xs) - 1, 2)]


def _overlap(a: list[tuple[float, float]], b: list[tuple[float, float]]) -> float:
    total, i, j = 0.0, 0, 0
    while i < len(a) and j < len(b):
        lo, hi = max(a[i][0], b[j][0]), min(a[i][1], b[j][1])
        if hi > lo:
            total += hi - lo
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return total


def _edges(poly: list[Point]) -> list[tuple[Point, Point]]:
    return [(poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))]


def _crossing_y(e: tuple[Point, Point], f: tuple[Point, Point]) -> float | None:
    """Tọa độ y nơi hai đoạn thẳng cắt nhau (None nếu song song hoặc không cắt)."""
    (x1, y1), (x2, y2) = e
    (x3, y3), (x4, y4) = f
    d = (x2 - x1) * (y4 - y3) - (y2 - y1) * (x4 - x3)
    if d == 0:
        return None
    t = ((x3 - x1) * (y4 - y3) - (y3 - y1) * (x4 - x3)) / d
    u = ((x3 - x1) * (y2 - y1) - (y3 - y1) * (x2 - x1)) / d
    if 0 <= t <= 1 and 0 <= u <= 1:
        return y1 + t * (y2 - y1)
    return None


def polygon_iou(a: list[Point], b: list[Point]) -> float:
    """IoU chính xác của hai polygon (lõm cũng được, quy tắc chẵn-lẻ).

    Chia mặt phẳng thành các dải ngang tại mọi y của đỉnh và của giao điểm giữa các cạnh. Trong một dải,
    thứ tự các cạnh không đổi nên độ dài khoảng cắt là hàm tuyến tính theo y: lấy giá trị ở giữa dải
    nhân bề cao dải là đúng tuyệt đối, không phụ thuộc lưới pixel.
    """
    if len(a) < 3 or len(b) < 3:
        return 0.0
    edges = _edges(a) + _edges(b)
    ys = {p[1] for p in a + b}
    for i in range(len(edges)):
        for j in range(i + 1, len(edges)):
            y = _crossing_y(edges[i], edges[j])
            if y is not None:
                ys.add(y)
    ys_sorted = sorted(ys)
    area_a = area_b = inter = 0.0
    for lo, hi in zip(ys_sorted, ys_sorted[1:]):
        h = hi - lo
        if h <= 0:
            continue
        y = (lo + hi) / 2
        ia, ib = _row_intervals(a, y), _row_intervals(b, y)
        area_a += h * sum(r - l for l, r in ia)
        area_b += h * sum(r - l for l, r in ib)
        if ia and ib:
            inter += h * _overlap(ia, ib)
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0


def _value_at(line: list[Point], t: float, axis: int) -> float | None:
    """Giá trị trục còn lại tại tọa độ t trên trục `axis`.

    Nếu đường cắt t ở nhiều điểm khác nhau (đường gấp khúc quay đầu, hình chữ U) thì trả None:
    lấy trung bình các nhánh sẽ cho một vị trí giả không nằm trên đường nào.
    """
    other = 1 - axis
    vals = []
    for (p, q) in zip(line, line[1:]):
        lo, hi = sorted((p[axis], q[axis]))
        if lo <= t <= hi:
            if hi == lo:
                vals.append((p[other] + q[other]) / 2)
            else:
                vals.append(p[other] + (t - p[axis]) * (q[other] - p[other]) / (q[axis] - p[axis]))
    if not vals:
        return None
    if max(vals) - min(vals) > 1e-6:
        return None
    return vals[0]


def _extent(line: list[Point], axis: int) -> tuple[float, float]:
    vals = [p[axis] for p in line]
    return min(vals), max(vals)


def polyline_deviation(a: list[Point], b: list[Point], min_overlap: float = 0.5) -> float:
    """Độ lệch trung bình (px) giữa hai polyline cùng một vạch.

    Vạch dọc (làn, vỉa) đo theo từng hàng ảnh: |x_a(y) − x_b(y)|. Vạch nằm ngang (stop_line) đo theo
    từng cột: |y_a(x) − y_b(x)|. Trả về inf khi hai đường chồng nhau ít hơn `min_overlap` của đường ngắn.
    """
    if len(a) < 2 or len(b) < 2:
        return math.inf
    ax0, ax1 = _extent(a, 0)
    ay0, ay1 = _extent(a, 1)
    bx0, bx1 = _extent(b, 0)
    by0, by1 = _extent(b, 1)
    # Chọn trục quét: trục mà cả hai đường trải dài hơn.
    axis = 1 if (ay1 - ay0) + (by1 - by0) >= (ax1 - ax0) + (bx1 - bx0) else 0
    lo_a, hi_a = (ay0, ay1) if axis == 1 else (ax0, ax1)
    lo_b, hi_b = (by0, by1) if axis == 1 else (bx0, bx1)
    lo, hi = max(lo_a, lo_b), min(hi_a, hi_b)
    shorter = min(hi_a - lo_a, hi_b - lo_b)
    if hi - lo < 1 or (shorter > 0 and (hi - lo) / shorter < min_overlap):
        return math.inf
    diffs = []
    t = math.ceil(lo)
    while t <= hi:
        va, vb = _value_at(a, t, axis), _value_at(b, t, axis)
        if va is not None and vb is not None:
            diffs.append(abs(va - vb))
        t += 1
    return sum(diffs) / len(diffs) if diffs else math.inf


def centroid(points: list[Point]) -> Point:
    n = len(points)
    return (sum(p[0] for p in points) / n, sum(p[1] for p in points) / n)


def similarity(kind: str, a: list[Point], b: list[Point]) -> float:
    """Độ giống cho box/polygon: IoU (0–1)."""
    if kind == "rectangle":
        return box_iou(a, b)
    if kind == "polygon":
        return polygon_iou(a, b)
    raise ValueError(f"không có IoU cho kiểu {kind}")
