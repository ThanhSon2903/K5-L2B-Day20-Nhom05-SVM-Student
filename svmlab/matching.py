"""Ghép nhãn giữa hai file theo từng frame, và các phép đo theo thời gian (flicker, ID switch)."""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Sequence

from . import geometry, hungarian
from .cvat_video import Shape, Track, Video

IOU_THRESHOLD = 0.5  # box, polygon: khớp khi IoU ≥ 0,5
POLYLINE_MATCH_PX = 20.0  # polyline: khớp khi độ lệch trung bình ≤ 20 px (ngưỡng ghép, không phải ngưỡng chất lượng)
POLYLINE_GOOD_PX = 5.0  # quy ước Day 11: lệch ≤ 5 px là đạt
BIG_COST = 1e6  # chi phí cho cặp không đạt ngưỡng ghép


@dataclass
class Match:
    frame: int
    label: str
    track_a: int
    track_b: int
    shape_a: Shape
    shape_b: Shape
    score: float  # IoU (box/polygon) hoặc độ lệch px (polyline)


@dataclass
class PairResult:
    """Kết quả so hai file trên một tập frame."""

    counts: dict[str, list[int]] = field(default_factory=dict)  # label → [tp, fp, fn]
    matches: list[Match] = field(default_factory=list)

    def add(self, label: str, tp: int = 0, fp: int = 0, fn: int = 0) -> None:
        c = self.counts.setdefault(label, [0, 0, 0])
        c[0] += tp
        c[1] += fp
        c[2] += fn


def match_shapes(kind: str, a: Sequence[Shape], b: Sequence[Shape], iou_thr: float = IOU_THRESHOLD,
                 poly_px: float = POLYLINE_MATCH_PX) -> list[tuple[int, int, float]]:
    """Ghép Hungarian hai danh sách shape cùng lớp. Trả (i, j, score) cho cặp vượt ngưỡng."""
    if not a or not b:
        return []
    if kind == "polyline":
        dev = [[geometry.polyline_deviation(x.points, y.points) for y in b] for x in a]
        # Cặp vượt ngưỡng nhận chi phí rất lớn để Hungarian ưu tiên tối đa số cặp hợp lệ.
        cost = [[d if math.isfinite(d) and d <= poly_px else BIG_COST for d in row] for row in dev]
        return [(i, j, dev[i][j]) for i, j in hungarian.solve(cost) if dev[i][j] <= poly_px]
    if kind in ("rectangle", "polygon"):
        sim = [[geometry.similarity(kind, x.points, y.points) for y in b] for x in a]
        cost = [[1.0 - s if s >= iou_thr else BIG_COST for s in row] for row in sim]
        return [(i, j, sim[i][j]) for i, j in hungarian.solve(cost) if sim[i][j] >= iou_thr]
    return []


def compare(va: Video, vb: Video, frames: Sequence[int] | None = None, labels: Sequence[str] | None = None,
            iou_thr: float = IOU_THRESHOLD, poly_px: float = POLYLINE_MATCH_PX) -> PairResult:
    """So file A với file B theo từng frame, từng lớp. Chỉ so các lớp có trong `labels` (mặc định: tất cả)."""
    fa, fb = va.by_frame(), vb.by_frame()
    if frames is None:
        frames = sorted(set(fa) | set(fb))
    res = PairResult()
    for f in frames:
        ea, eb = fa.get(f, []), fb.get(f, [])
        seen = {t.label for t, _ in ea} | {t.label for t, _ in eb}
        for label in sorted(seen):
            if labels is not None and label not in labels:
                continue
            la = [(t, s) for t, s in ea if t.label == label]
            lb = [(t, s) for t, s in eb if t.label == label]
            kind = (la or lb)[0][1].kind
            pairs = match_shapes(kind, [s for _, s in la], [s for _, s in lb], iou_thr, poly_px)
            res.add(label, tp=len(pairs), fp=len(lb) - len(pairs), fn=len(la) - len(pairs))
            for i, j, score in pairs:
                res.matches.append(Match(f, label, la[i][0].id, lb[j][0].id, la[i][1], lb[j][1], score))
    return res


def id_switches(matches: Sequence[Match]) -> int:
    """ID switch giữa hai người: lấy A làm mốc, đếm số lần một track A được ghép sang track B khác so với
    lần ghép trước; làm lại với B làm mốc; lấy số lớn hơn. Một track bị tách đôi (đổi ID giữa chừng)
    tính 1; hai track tráo ID cho nhau tính 2."""

    def one_way(key_ref, key_other) -> int:
        last: dict[int, int] = {}
        switches = 0
        for m in sorted(matches, key=lambda m: m.frame):
            ref, other = key_ref(m), key_other(m)
            if ref in last and last[ref] != other:
                switches += 1
            last[ref] = other
        return switches

    ab = one_way(lambda m: m.track_a, lambda m: m.track_b)
    ba = one_way(lambda m: m.track_b, lambda m: m.track_a)
    return max(ab, ba)


def runs(seq: Sequence) -> list[tuple[object, int]]:
    """Mã hóa theo đoạn: [R,R,G] → [(R,2),(G,1)]."""
    out: list[list] = []
    for v in seq:
        if out and out[-1][0] == v:
            out[-1][1] += 1
        else:
            out.append([v, 1])
    return [(v, n) for v, n in out]


def flicker_indices(seq: Sequence, real_change_indices: Sequence[int] | None = None,
                    min_run: int = 3) -> list[int]:
    """Vị trí đổi giá trị sau khi loại các lần đổi thật, theo chỉ số của chuỗi.

    Với A A A B C C C và ngưỡng mặc định, lần đổi thật được gán ở B→C, còn A→B tính là flicker.
    """
    transitions = {i for i in range(1, len(seq)) if seq[i - 1] != seq[i]}
    if real_change_indices is not None:
        return sorted(transitions.difference(real_change_indices))
    kept = []
    start = 0
    for value, length in runs(seq):
        if length >= min_run:
            kept.append((value, start))
        start += length
    real = {start for (before, _), (after, start) in zip(kept, kept[1:]) if before != after}
    return sorted(transitions - real)


def flicker_count(seq: Sequence, real_change_indices: Sequence[int] | None = None, min_run: int = 3) -> int:
    """Flicker = số lần thuộc tính đổi giữa hai frame liền kề mà không trùng một thay đổi thật.

    `real_change_indices`: vị trí (chỉ số trong chuỗi) nơi giá trị đổi thật, tức seq[i] ≠ seq[i−1].
    Nếu không có, ước lượng lần đổi thật từ các đoạn kéo dài ít nhất `min_run` frame.
    Ví dụ: R,R,R,G,R,G,G,G với đổi thật ở vị trí 3 (frame thứ 4) → 3 lần đổi − 1 thật = 2.
    """
    return len(flicker_indices(seq, real_change_indices, min_run))


def attribute_sequence(track: Track, attr: str) -> tuple[list[int], list[str]]:
    """Chuỗi giá trị thuộc tính của một track trên các frame liền nhau đầu tiên có mặt.

    Frame bị gián đoạn (track vắng mặt) cắt chuỗi: chỉ so các frame liền kề thật sự.
    """
    frames = track.frames
    return frames, [track.shapes[f].attributes.get(attr, "") for f in frames]


def track_flicker_frames(track: Track, attr: str, min_run: int = 3,
                         real_frames: Sequence[int] | None = None) -> list[int]:
    """Frame chứa biến động nghi nhấp nháy, tách tại chỗ track vắng mặt."""
    frames, values = attribute_sequence(track, attr)
    result = []
    # Tách thành các đoạn frame liền nhau
    start = 0
    for k in range(1, len(frames) + 1):
        if k == len(frames) or frames[k] != frames[k - 1] + 1:
            seg_frames, seg_vals = frames[start:k], values[start:k]
            idx = None
            if real_frames is not None:
                idx = [seg_frames.index(f) for f in real_frames if f in seg_frames]
            result.extend(seg_frames[i] for i in flicker_indices(seg_vals, idx, min_run))
            start = k
    return result


def track_flicker(track: Track, attr: str, min_run: int = 3, real_frames: Sequence[int] | None = None) -> int:
    """Số lần nhấp nháy trên các cặp frame liền kề."""
    return len(track_flicker_frames(track, attr, min_run, real_frames))
