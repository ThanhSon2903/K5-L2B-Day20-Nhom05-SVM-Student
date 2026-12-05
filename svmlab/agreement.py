"""Chỉ số đồng thuận: F1, Cohen's kappa, Krippendorff α nominal (có thiếu) và CI bootstrap."""
from __future__ import annotations

import random
from collections import Counter
from typing import Hashable, Optional, Sequence

Value = Optional[Hashable]


def f1_from_counts(tp: int, fp: int, fn: int) -> tuple[float, float, float]:
    """(precision, recall, F1). Không có nhãn nào ở cả hai bên thì trả (1, 1, 1)."""
    if tp + fp + fn == 0:
        return 1.0, 1.0, 1.0
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * tp / (2 * tp + fp + fn)
    return precision, recall, f1


def f1_from_totals(n_a: int, n_b: int, n_matched: int) -> float:
    """F1 giữa hai người khi biết số nhãn mỗi người và số cặp khớp (vd. 20, 16, 12 → 0,67)."""
    return f1_from_counts(n_matched, n_b - n_matched, n_a - n_matched)[2]


def cohen_kappa(a: Sequence[Hashable], b: Sequence[Hashable]) -> float | None:
    """Cohen's kappa giữa hai chuỗi giá trị cùng độ dài. None nếu rỗng.

    Khi cả hai người dùng đúng một giá trị duy nhất (p_e = 1), kappa không xác định: trả None
    ("không đủ biến thiên"), không coi là đồng thuận hoàn hảo.
    """
    if len(a) != len(b):
        raise ValueError("hai chuỗi phải cùng độ dài")
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    if pe >= 1.0:
        return None
    return (po - pe) / (1 - pe)


def _pairable(units: Sequence[Sequence[Value]]) -> list[list[Hashable]]:
    out = []
    for u in units:
        vals = [v for v in u if v is not None]
        if len(vals) >= 2:
            out.append(vals)
    return out


def krippendorff_alpha_nominal(units: Sequence[Sequence[Value]]) -> float | None:
    """Krippendorff α nominal. Mỗi đơn vị là danh sách giá trị của từng người; None là thiếu.

    Đơn vị có ít hơn 2 giá trị bị bỏ (không ghép cặp được). None nếu không đủ dữ liệu, hoặc mọi giá trị
    thuộc một nhóm duy nhất (D_e = 0: α không xác định, không đủ biến thiên).
    """
    vals_units = _pairable(units)
    if not vals_units:
        return None
    # Ma trận trùng khớp (coincidence) o[c][k]
    o: Counter = Counter()
    for vals in vals_units:
        m = len(vals)
        cnt = Counter(vals)
        for c in cnt:
            for k in cnt:
                pairs = cnt[c] * (cnt[k] - (1 if c == k else 0))
                if pairs:
                    o[(c, k)] += pairs / (m - 1)
    n_c: Counter = Counter()
    for (c, _k), w in o.items():
        n_c[c] += w
    n = sum(n_c.values())
    if n <= 1:
        return None
    d_o = sum(w for (c, k), w in o.items() if c != k)
    d_e = sum(n_c[c] * n_c[k] for c in n_c for k in n_c if c != k) / (n - 1)
    if d_e == 0:
        return None
    return 1.0 - d_o / d_e


def raw_agreement(units: Sequence[Sequence[Value]]) -> float | None:
    """% đồng thuận thô: tỉ lệ cặp người (trong cùng đơn vị) chọn cùng giá trị."""
    agree = total = 0
    for vals in _pairable(units):
        for i in range(len(vals)):
            for j in range(i + 1, len(vals)):
                total += 1
                agree += vals[i] == vals[j]
    return agree / total if total else None


def bootstrap_alpha_ci(
    units: Sequence[Sequence[Value]], reps: int = 1000, seed: int = 20, level: float = 0.95
) -> tuple[float, float] | None:
    """CI bootstrap theo đơn vị (lấy lại có hoàn lại), phương pháp phân vị, seed cố định."""
    pool = _pairable(units)
    if len(pool) < 2:
        return None
    rng = random.Random(seed)
    stats = []
    for _ in range(reps):
        sample = [pool[rng.randrange(len(pool))] for _ in pool]
        a = krippendorff_alpha_nominal(sample)
        if a is not None:
            stats.append(a)
    if not stats:
        return None
    stats.sort()
    lo_i = int((1 - level) / 2 * len(stats))
    hi_i = min(len(stats) - 1, int((1 + level) / 2 * len(stats)) - 1)
    return stats[lo_i], stats[hi_i]


def alpha_reading(alpha: float | None) -> str:
    """Cách đọc α theo ngưỡng của lab."""
    if alpha is None:
        return "không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị)"
    if alpha >= 0.800:
        return "tin dùng (≥ 0,800)"
    if alpha >= 0.667:
        return "chỉ cho kết luận thăm dò (0,667–0,800)"
    return "không dùng (< 0,667)"


def kappa_reading(kappa: float | None) -> str:
    if kappa is None:
        return "không xác định (không có cặp hoặc mọi cặp cùng một giá trị)"
    if kappa >= 0.8:
        return "tốt (≥ 0,8)"
    if kappa < 0.6:
        return "cần sửa quy tắc (< 0,6)"
    return "tạm được (0,6–0,8)"
