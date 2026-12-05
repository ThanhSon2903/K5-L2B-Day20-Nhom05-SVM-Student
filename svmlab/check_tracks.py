"""Kiểm tự động một phần QCV-21…24 trên một file CVAT for video 1.1.

Chạy:
    python3 -m svmlab.check_tracks cvat_export/t3_clip02_binh.xml --out check_clip02.md

Script chỉ đưa ra **ứng viên lỗi**. Reviewer mở CVAT xem từng dòng rồi mới ghi mã QC vào Phiếu QC 2:
máy không biết vạch nhảy do xe chuyển làn hay do vẽ sai, hay đèn đổi màu thật hay nhấp nháy.

| Mã | Kiểm gì (tự động được) | Mức |
|---|---|---|
| QCV-21 | hai track trùng một vật thể; track nhảy xa giữa hai frame (nghi gộp hai vật thể một ID); track kết thúc rồi track mới cùng lớp mọc ngay cạnh (nghi đổi ID) | chính |
| QCV-22 | thuộc tính mutable đổi giữa frame liền kề rồi đổi lại (flicker) | chính |
| QCV-23 | polyline/polygon nhảy > 10 px giữa hai frame liền kề | nhẹ |
| QCV-24 | track quá ngắn; track vắng giữa chừng mà không dùng occluded; hộp xuất hiện/biến mất giữa ảnh | chính |
"""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

from . import geometry, taxonomy
from .cvat_video import CvatFormatError, Shape, Track, Video, load
from .matching import track_flicker_frames

SEVERITY = {"QCV-21": "chính", "QCV-22": "chính", "QCV-23": "nhẹ", "QCV-24": "chính"}


@dataclass
class Finding:
    code: str
    track: int
    label: str
    frame: int
    detail: str

    @property
    def severity(self) -> str:
        return SEVERITY[self.code]


def _same_place(a: Shape, b: Shape, iou: float, px: float) -> bool:
    if a.kind != b.kind:
        return False
    if a.kind == "polyline":
        return geometry.polyline_deviation(a.points, b.points) <= px
    if a.kind in ("rectangle", "polygon"):
        return geometry.similarity(a.kind, a.points, b.points) >= iou
    return False


def _box_size(s: Shape) -> tuple[float, float]:
    (x1, y1), (x2, y2) = s.points[0], s.points[1]
    return x2 - x1, y2 - y1


def check_duplicates(v: Video, min_frames: int = 3) -> list[Finding]:
    out = []
    tracks = v.tracks
    for i in range(len(tracks)):
        for j in range(i + 1, len(tracks)):
            a, b = tracks[i], tracks[j]
            if a.label != b.label:
                continue
            shared = [f for f in sorted(set(a.shapes) & set(b.shapes)) if _same_place(a.shapes[f], b.shapes[f], 0.7, 3.0)]
            if len(shared) >= min_frames:
                out.append(Finding("QCV-21", a.id, a.label, shared[0],
                                   f"track #{a.id} và #{b.id} trùng chỗ ở {len(shared)} frame: hai ID cho một vật thể?"))
    return out


def check_jumps_in_box_tracks(t: Track) -> list[Finding]:
    out = []
    frames = t.frames
    for f0, f1 in zip(frames, frames[1:]):
        a, b = t.shapes[f0], t.shapes[f1]
        if f1 != f0 + 1 or a.kind != "rectangle":
            continue
        (ax, ay), (bx, by) = geometry.centroid(a.points), geometry.centroid(b.points)
        w, h = _box_size(a)
        shift = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
        if geometry.box_iou(a.points, b.points) < 0.1 and shift > max(w, h):
            out.append(Finding("QCV-21", t.id, t.label, f1,
                               f"hộp nhảy {shift:.0f} px (IoU < 0,1) từ f{f0} sang f{f1}: nghi gộp hai vật thể một ID"))
    return out


def check_fragments(v: Video, max_gap: int = 3) -> list[Finding]:
    out = []
    for a in v.tracks:
        if not a.shapes:
            continue
        end = a.frames[-1]
        for b in v.tracks:
            if b is a or b.label != a.label or not b.shapes:
                continue
            start = b.frames[0]
            if 0 < start - end <= max_gap and _same_place(a.shapes[end], b.shapes[start], 0.3, 20.0):
                out.append(Finding("QCV-21", b.id, b.label, start,
                                   f"track #{a.id} dừng ở f{end}, track #{b.id} cùng lớp bắt đầu ngay cạnh ở f{start}: "
                                   "cùng vật thể bị đổi ID? (nếu chắc chắn là cùng vật thể thì nối lại một ID)"))
    return out


def check_flicker(t: Track, min_run: int) -> list[Finding]:
    out = []
    for attr in taxonomy.mutable_attributes(t.label):
        frames = track_flicker_frames(t, attr, min_run)
        if frames:
            locations = ", ".join(f"f{f}" for f in frames)
            out.append(Finding("QCV-22", t.id, t.label, frames[0],
                               f"{attr} có {len(frames)} lần nghi nhấp nháy tại {locations} (ngưỡng < {min_run} frame)"))
    return out


def check_geometry_jumps(t: Track, jump_px: float) -> list[Finding]:
    out = []
    frames = t.frames
    for f0, f1 in zip(frames, frames[1:]):
        if f1 != f0 + 1:
            continue
        a, b = t.shapes[f0], t.shapes[f1]
        if a.kind == "polyline":
            d = geometry.polyline_deviation(a.points, b.points, min_overlap=0.3)
        elif a.kind == "polygon":
            (ax, ay), (bx, by) = geometry.centroid(a.points), geometry.centroid(b.points)
            d = ((ax - bx) ** 2 + (ay - by) ** 2) ** 0.5
        else:
            continue
        if d > jump_px:
            txt = "không đo được (hai frame gần như không chồng nhau)" if d == float("inf") else f"{d:.1f} px"
            out.append(Finding("QCV-23", t.id, t.label, f1, f"{a.kind} nhảy {txt} từ f{f0} sang f{f1} (ngưỡng {jump_px:.0f} px)"))
    return out


def check_lifecycle(t: Track, v: Video, min_len: int, edge_margin: float) -> list[Finding]:
    out = []
    frames = t.frames
    if not frames:
        return out
    if len(frames) < min_len:
        out.append(Finding("QCV-24", t.id, t.label, frames[0], f"track chỉ có {len(frames)} frame (< {min_len}): nhãn rác hoặc bị cắt?"))
    for f0, f1 in zip(frames, frames[1:]):
        if f1 > f0 + 1 and not (t.shapes[f0].occluded or t.shapes[f1].occluded):
            out.append(Finding("QCV-24", t.id, t.label, f0 + 1,
                               f"track vắng f{f0 + 1}–f{f1 - 1} rồi quay lại, không đánh occluded: nếu bị che thì giữ track và bật occluded"))
    if t.shapes[frames[0]].kind == "rectangle" and v.width and v.height:
        mx, my = edge_margin * v.width, edge_margin * v.height
        for f, where in ((frames[0], "xuất hiện"), (frames[-1], "biến mất")):
            if (where == "xuất hiện" and f == 0) or (where == "biến mất" and f == v.n_frames - 1):
                continue
            s = t.shapes[f]
            (x1, y1), (x2, y2) = s.points[0], s.points[1]
            w, h = x2 - x1, y2 - y1
            inside = x1 > mx and y1 > my and x2 < v.width - mx and y2 < v.height - my
            if inside and w * h >= 0.005 * v.width * v.height and not s.occluded:
                out.append(Finding("QCV-24", t.id, t.label, f,
                                   f"hộp {w:.0f}×{h:.0f} px {where} giữa ảnh ở f{f}: bắt đầu/kết thúc track sớm hoặc muộn?"))
    return out


def run_checks(v: Video, min_run: int = 3, jump_px: float = 10.0, min_len: int = 3, edge_margin: float = 0.05) -> list[Finding]:
    findings = check_duplicates(v) + check_fragments(v)
    for t in v.tracks:
        findings += check_jumps_in_box_tracks(t)
        findings += check_flicker(t, min_run)
        findings += check_geometry_jumps(t, jump_px)
        findings += check_lifecycle(t, v, min_len, edge_margin)
    return sorted(findings, key=lambda x: (x.code, x.track, x.frame))


def to_markdown(v: Video, name: str, findings: list[Finding]) -> str:
    unknown = sorted({t.label for t in v.tracks} - set(taxonomy.LABELS))
    forbidden = sorted({t.label for t in v.tracks} & taxonomy.FORBIDDEN_LABELS)
    lines = [f"# Kiểm track tự động: {name}", "",
             f"{len(v.tracks)} track, {v.track_frames()} track-frame, {v.n_frames} frame.", "",
             "Đây là **ứng viên**, chưa phải lỗi: reviewer mở CVAT xác nhận từng dòng rồi mới ghi vào Phiếu QC 2.", ""]
    if forbidden:
        lines += [f"> **Có lớp không được gán:** {', '.join(forbidden)}. Bài này chỉ gán phần tử đường.", ""]
    if unknown:
        lines += [f"> Lớp ngoài Road v2.0: {', '.join(unknown)}.", ""]
    counts = {c: sum(f.code == c for f in findings) for c in SEVERITY}
    lines += ["| Mã | Mức | Số ứng viên |", "|---|---|---|"]
    lines += [f"| {c} | {SEVERITY[c]} | {counts[c]} |" for c in SEVERITY]
    lines += ["", "| Mã | Mức | Track | Lớp | Frame | Chi tiết |", "|---|---|---|---|---|---|"]
    for f in findings:
        lines.append(f"| {f.code} | {f.severity} | #{f.track} | {f.label} | f{f.frame} | {f.detail} |")
    if not findings:
        lines.append("| — | — | — | — | — | Không có ứng viên. Reviewer vẫn kiểm mẫu bằng mắt. |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Kiểm tự động một phần QCV-21…24 trên một file CVAT for video 1.1.")
    ap.add_argument("file")
    ap.add_argument("--min-run", type=int, default=3)
    ap.add_argument("--jump-px", type=float, default=10.0)
    ap.add_argument("--min-len", type=int, default=3)
    ap.add_argument("--out")
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    try:
        v = load(args.file)
    except CvatFormatError as exc:
        print(f"[LỖI] {exc}", file=sys.stderr)
        return 2
    findings = run_checks(v, args.min_run, args.jump_px, args.min_len)
    md = to_markdown(v, Path(args.file).name, findings)
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"Đã ghi {args.out} ({len(findings)} ứng viên)")
    else:
        print(md)
    if args.json:
        Path(args.json).write_text(json.dumps([asdict(f) | {"severity": f.severity} for f in findings],
                                              ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
