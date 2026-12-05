"""Sinh một clip tổng hợp 50 frame có đáp án biết trước, dùng cho `make selftest` và để thử script.

Chạy:
    python3 -m svmlab.synthetic --out data/synthetic

Ghi ra (mọi tọa độ tính tất định, không ngẫu nhiên):
- demo_clip01_team-gold.xml   team-gold
- demo_clip01_an.xml     gần như trùng gold (lệch ≤ 1 px)
- demo_clip01_binh.xml   đèn nhấp nháy 2 đợt (= 4 lần đổi không thật), biển bị tách thành 2 track (đổi ID), làn lệch 3 px
- demo_clip01_chi.xml    nhóm biển khác gold, thiếu crosswalk 10 frame đầu
- demo_clip01_model.xml  pre-label của "model": 1 track giữ nguyên, 1 track cần sửa hình,
                         1 track thừa (annotator xóa), thiếu crosswalk (model bỏ sót)
- qc2_sheet.csv          62 nhãn kiểm, 0 nặng, 4 chính → Rework (câu 4 exit ticket)

Đây là dữ liệu giả để kiểm script, không phải kết quả đo trên người thật.
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from .cvat_video import Shape, Track, Video, write

W, H, N = 1280, 720, 50


def _lane(f: int, x_bottom: float, x_top: float, dx: float = 0.0) -> Shape:
    drift = 0.4 * f  # vạch trôi chậm theo xe
    pts = [(x_bottom + drift + dx, 700.0), (x_bottom + (x_top - x_bottom) * 0.5 + drift + dx, 550.0),
           (x_top + drift + dx, 400.0)]
    return Shape("polyline", pts, {"position": "L1" if x_bottom < W / 2 else "R1", "style": "dashed",
                                   "color": "white", "kind": "single"})


def _box(x: float, y: float, w: float, h: float, attrs: dict) -> Shape:
    return Shape("rectangle", [(x, y), (x + w, y + h)], dict(attrs))


def _poly(pts: list[tuple[float, float]], attrs: dict | None = None, dx: float = 0.0, dy: float = 0.0) -> Shape:
    return Shape("polygon", [(x + dx, y + dy) for x, y in pts], dict(attrs or {}))


CROSSWALK = [(420.0, 600.0), (860.0, 600.0), (900.0, 660.0), (380.0, 660.0)]
DRIVABLE = [(300.0, 719.0), (980.0, 719.0), (700.0, 420.0), (580.0, 420.0)]


def light_color(f: int) -> str:
    """Gold: đèn đỏ f0–f24, đổi xanh thật ở f25."""
    return "red" if f < 25 else "green"


def gold() -> Video:
    v = Video("demo_clip01", W, H, N)
    v.tracks.append(Track(1, "lane", {f: _lane(f, 420, 600) for f in range(N)}))
    v.tracks.append(Track(2, "lane", {f: _lane(f, 900, 690) for f in range(N)}))
    v.tracks.append(Track(3, "traffic_light", {
        f: _box(700 + 2 * f, 120 - f, 40, 90, {"color": light_color(f), "type": "vehicle"}) for f in range(N)}))
    v.tracks.append(Track(4, "traffic_sign", {
        f: _box(1000 + 3 * f, 200 - f, 60, 60, {"group": "prohibitory"}) for f in range(10, 40)}))
    v.tracks.append(Track(5, "crosswalk", {f: _poly(CROSSWALK, dy=0.5 * (f - 20)) for f in range(20, N)}))
    v.tracks.append(Track(6, "drivable", {f: _poly(DRIVABLE, {"area_type": "direct"}) for f in range(N)}))
    return v


def annotator_an() -> Video:
    v = gold()
    v.name = "demo_clip01_an"
    for t in v.tracks:
        for s in t.shapes.values():
            s.points = [(x + 1.0, y) for x, y in s.points]
    return v


def annotator_binh() -> Video:
    v = gold()
    v.name = "demo_clip01_binh"
    lane = v.track(1)
    for f in lane.shapes:
        lane.shapes[f] = _lane(f, 420, 600, dx=3.0)
    light = v.track(3)
    # nhấp nháy một frame ở f12 và f30: mỗi đợt có 2 lần đổi không thật → flicker 4
    light.shapes[12].attributes["color"] = "green"
    light.shapes[30].attributes["color"] = "red"
    sign = v.track(4)
    later = {f: s for f, s in sign.shapes.items() if f >= 25}
    sign.shapes = {f: s for f, s in sign.shapes.items() if f < 25}
    v.tracks.append(Track(7, "traffic_sign", later))  # cùng biển, ID mới từ f25 → đổi ID
    return v


def annotator_chi() -> Video:
    v = gold()
    v.name = "demo_clip01_chi"
    for s in v.track(4).shapes.values():
        s.attributes["group"] = "mandatory"
    cw = v.track(5)
    cw.shapes = {f: s for f, s in cw.shapes.items() if f >= 30}
    return v


def model_prelabel() -> Video:
    """Track 1, 3, 6 giữ nguyên; track 2 lệch 15 px (annotator sửa); track 99 thừa; thiếu 4 và 5."""
    g = gold()
    v = Video("demo_clip01_model", W, H, N)
    for tid in (1, 3, 6):
        v.tracks.append(g.track(tid).copy())
    t2 = g.track(2).copy()
    for f in t2.shapes:
        t2.shapes[f] = _lane(f, 900, 690, dx=15.0)
    v.tracks.append(t2)
    v.tracks.append(Track(99, "traffic_sign", {f: _box(100, 100, 50, 50, {"group": "other"}) for f in range(0, 20)}))
    return v


def qc_rows(n: int = 62, major: int = 4, severe: int = 0, ambiguous: int = 0) -> list[dict]:
    rows = []
    clip = gold()
    light = clip.track(3)
    lane = clip.track(1)
    pairs = [(lane, frame) for frame in lane.frames[:severe]] + [(light, frame) for frame in light.frames[:major]]
    seen = {(track.id, frame) for track, frame in pairs}
    pairs.extend((track, frame) for track in clip.tracks for frame in track.frames if (track.id, frame) not in seen)
    for i, (track, frame) in enumerate(pairs[:n], start=1):
        row = {"label_id": f"L{i:03d}", "clip": "clip01", "frame": str(frame), "track_id": str(track.id),
               "label": track.label, "qc_code": "", "severity": "", "rule_id": "", "ambiguous_pending": "", "note": ""}
        if i <= severe:
            row.update(qc_code="QC1-01", severity="nặng", rule_id="R-LANE-01", note="ví dụ tổng hợp")
        elif i <= severe + major:
            row.update(label="traffic_light", qc_code="QCV-22", severity="chính", rule_id="R-LIGHT-01", note="ví dụ tổng hợp")
        elif i <= severe + major + ambiguous:
            row.update(ambiguous_pending="yes", note="chờ coach duyệt CR")
        rows.append(row)
    return rows


def write_qc(path: Path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def write_all(out: str | Path) -> dict[str, Path]:
    d = Path(out)
    d.mkdir(parents=True, exist_ok=True)
    files = {
        "gold": (gold(), "demo_clip01_team-gold.xml"),
        "an": (annotator_an(), "demo_clip01_an.xml"),
        "binh": (annotator_binh(), "demo_clip01_binh.xml"),
        "chi": (annotator_chi(), "demo_clip01_chi.xml"),
        "model": (model_prelabel(), "demo_clip01_model.xml"),
    }
    paths = {}
    for key, (video, name) in files.items():
        write(video, d / name)
        paths[key] = d / name
    paths["qc"] = d / "qc2_sheet.csv"
    write_qc(paths["qc"], qc_rows())
    return paths


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Sinh clip tổng hợp có đáp án biết trước.")
    ap.add_argument("--out", default="data/synthetic")
    args = ap.parse_args(argv)
    for key, p in write_all(args.out).items():
        print(f"{key:6s} {p}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
