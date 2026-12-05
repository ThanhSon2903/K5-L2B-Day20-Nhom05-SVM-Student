"""So file pre-label (model) với file đã sửa của annotator: đếm accept / edit / delete / missed theo track.

Chạy:
    python3 -m svmlab.prelabel_acceptance --prelabel prelabel/clip01_model.xml \
        --corrected cvat_export/t3_clip01_an.xml --out prelabel_report.md

Định nghĩa (theo track):
- accept: track của model được giữ nguyên (cùng frame có mặt, hình gần như không đổi, thuộc tính không đổi);
- edit: track được giữ nhưng sửa hình, thuộc tính, cờ occluded hoặc vòng đời;
- delete: track của model không còn trong file đã sửa;
- missed: track trong file đã sửa không ứng với track nào của model (model bỏ sót).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import geometry, hungarian
from .cvat_video import CvatFormatError, Shape, Track, Video, load, require_same_clip
from .matching import POLYLINE_MATCH_PX

TRACK_MATCH = 0.5  # độ giống trung bình theo thời gian để coi là cùng track
RELABEL_MATCH = 0.90  # đổi lớp cần bằng chứng hình học mạnh hơn
KEEP_IOU = 0.95  # box/polygon: IoU ≥ 0,95 coi như không sửa hình
KEEP_PX = 2.0  # polyline: lệch ≤ 2 px coi như không sửa hình


def frame_similarity(a: Shape, b: Shape, poly_px: float = POLYLINE_MATCH_PX) -> float:
    if a.kind != b.kind:
        return 0.0
    if a.kind == "polyline":
        dev = geometry.polyline_deviation(a.points, b.points)
        return max(0.0, 1.0 - dev / (2 * poly_px)) if dev != float("inf") else 0.0
    return geometry.similarity(a.kind, a.points, b.points)


def track_similarity(a: Track, b: Track, *, allow_relabel: bool = False) -> float:
    """Trung bình độ giống trên hợp các frame; frame chỉ một bên có mặt tính 0."""
    if a.label != b.label and not allow_relabel:
        return 0.0
    frames = set(a.shapes) | set(b.shapes)
    if not frames:
        return 0.0
    total = sum(frame_similarity(a.shapes[f], b.shapes[f]) for f in frames if f in a.shapes and f in b.shapes)
    return total / len(frames)


def classify(pre: Track, cor: Track) -> tuple[str, list[str]]:
    """'accept' hoặc 'edit' kèm lý do."""
    reasons = []
    if pre.label != cor.label:
        reasons.append("lớp")
    if set(pre.shapes) != set(cor.shapes):
        reasons.append("vòng đời")
    geom = attr = occl = False
    for f in set(pre.shapes) & set(cor.shapes):
        a, b = pre.shapes[f], cor.shapes[f]
        if a.kind == "polyline":
            geom |= geometry.polyline_deviation(a.points, b.points) > KEEP_PX
        else:
            geom |= geometry.similarity(a.kind, a.points, b.points) < KEEP_IOU
        attr |= a.attributes != b.attributes
        occl |= a.occluded != b.occluded
    if geom:
        reasons.append("hình")
    if attr:
        reasons.append("thuộc tính")
    if occl:
        reasons.append("occluded")
    return ("edit" if reasons else "accept"), reasons


def match_tracks(pre: list[Track], corrected: list[Track]) -> list[tuple[int, int, float]]:
    scores = [[track_similarity(a, b, allow_relabel=True) for b in corrected] for a in pre]
    remaining_pre = list(range(len(pre)))
    remaining_cor = list(range(len(corrected)))
    matches = []
    # Ghép cùng lớp trước. Chỉ xét đổi lớp trên các track còn lại.
    for same_label, threshold in ((True, TRACK_MATCH), (False, RELABEL_MATCH)):
        if not remaining_pre or not remaining_cor:
            break
        cost = [[1 - scores[i][j] if (pre[i].label == corrected[j].label) == same_label
                 and scores[i][j] >= threshold else 1e6 for j in remaining_cor] for i in remaining_pre]
        pairs = [(remaining_pre[i], remaining_cor[j]) for i, j in hungarian.solve(cost) if cost[i][j] < 1e6]
        matches.extend((i, j, scores[i][j]) for i, j in pairs)
        paired_pre = {i for i, _ in pairs}
        paired_cor = {j for _, j in pairs}
        remaining_pre = [i for i in remaining_pre if i not in paired_pre]
        remaining_cor = [j for j in remaining_cor if j not in paired_cor]
    return matches


def analyse(pre: Video, cor: Video, reviewed_ids: set[int] | None = None) -> dict:
    pre_ids = {track.id for track in pre.tracks}
    reviewed = pre_ids if reviewed_ids is None else reviewed_ids
    if not reviewed <= pre_ids:
        raise ValueError(f"ID chưa có trong bản pre-label: {', '.join(map(str, sorted(reviewed - pre_ids)))}")
    pairs = match_tracks(pre.tracks, cor.tracks)
    matched_pre = {i for i, _, _ in pairs}
    matched_cor = {j for _, j, _ in pairs}
    rows = []
    for i, j, similarity in pairs:
        if pre.tracks[i].id not in reviewed:
            continue
        status, reasons = classify(pre.tracks[i], cor.tracks[j])
        rows.append({"status": status, "prelabel_track": pre.tracks[i].id, "corrected_track": cor.tracks[j].id,
                     "label": cor.tracks[j].label, "similarity": similarity, "reasons": reasons})
    for i, t in enumerate(pre.tracks):
        if i not in matched_pre and t.id in reviewed:
            rows.append({"status": "delete", "prelabel_track": t.id, "corrected_track": None, "label": t.label,
                         "similarity": None, "reasons": []})
    missed = []
    for j, t in enumerate(cor.tracks):
        if j not in matched_cor:
            frames = t.frames
            missed.append({"status": "missed", "prelabel_track": None, "corrected_track": t.id, "label": t.label,
                           "frames": [frames[0], frames[-1]] if frames else [], "length": len(frames),
                           "similarity": None, "reasons": []})
    rows += sorted(missed, key=lambda r: -r["length"])
    counts = {k: sum(r["status"] == k for r in rows) for k in ("accept", "edit", "delete", "missed")}
    n_reviewed = sum(t.id in reviewed for t in pre.tracks)
    rates = {k: (counts[k] / n_reviewed if n_reviewed else None) for k in ("accept", "edit", "delete")}
    return {"counts": counts, "rates_over_prelabel_tracks": rates, "prelabel_tracks": len(pre.tracks),
            "reviewed_prelabel_tracks": n_reviewed,
            "corrected_tracks": len(cor.tracks), "rows": rows}


def to_markdown(r: dict, pre_name: str, cor_name: str, model: str) -> str:
    c, rt = r["counts"], r["rates_over_prelabel_tracks"]

    def pct(x):
        return "—" if x is None else f"{100 * x:.0f}%"

    lines = ["# Báo cáo pre-label", "", f"- Model: {model}", f"- Pre-label: {pre_name} ({r['prelabel_tracks']} track)",
             f"- Đã sửa: {cor_name} ({r['corrected_tracks']} track)",
             f"- Đã review: {r['reviewed_prelabel_tracks']}/{r['prelabel_tracks']} track pre-label", "",
             "| Accept | Edit | Delete | Missed |", "|---|---|---|---|",
             f"| {c['accept']} ({pct(rt['accept'])}) | {c['edit']} ({pct(rt['edit'])}) | {c['delete']} ({pct(rt['delete'])}) | {c['missed']} |",
             "", "Tỉ lệ accept / edit / delete tính trên số track pre-label đã review.",
             "Missed là số track chỉ có trong bản đã sửa. Số này phản ánh các track bỏ sót mà nhóm đã bổ sung.", ""]
    if c["edit"] == 0 and r["reviewed_prelabel_tracks"]:
        lines += ["> Tỉ lệ edit bằng 0: bạn đã mở xem từng track chưa? Giữ nguyên lỗi của model làm đồng thuận cao giả.", ""]
    missed = [x for x in r["rows"] if x["status"] == "missed"]
    lines += ["## Model bỏ sót (dài nhất trước, chọn tối đa 3 điểm cho báo cáo)", ""]
    if missed:
        lines += ["| Track | Lớp | Frame | Số frame |", "|---|---|---|---|"]
        for m in missed:
            span = f"f{m['frames'][0]}–f{m['frames'][1]}" if m["frames"] else "—"
            lines.append(f"| #{m['corrected_track']} | {m['label']} | {span} | {m['length']} |")
    else:
        lines.append("Không có.")
    lines += ["", "## Chi tiết theo track", "", "| Trạng thái | Track model | Track đã sửa | Lớp | Lý do sửa |", "|---|---|---|---|---|"]
    for x in r["rows"]:
        if x["status"] == "missed":
            continue
        lines.append(f"| {x['status']} | {x['prelabel_track'] if x['prelabel_track'] is not None else '—'} | "
                     f"{x['corrected_track'] if x['corrected_track'] is not None else '—'} | {x['label']} | "
                     f"{', '.join(x['reasons']) or '—'} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Đếm accept / edit / delete / missed giữa file pre-label và file đã sửa.")
    ap.add_argument("--prelabel", required=True)
    ap.add_argument("--corrected", required=True)
    ap.add_argument("--model", default="(ghi tên model và phiên bản)")
    ap.add_argument("--reviewed-ids", help="ID trong XML pre-label đã xem, cách nhau bằng dấu phẩy. Bỏ qua nếu xem hết.")
    ap.add_argument("--out")
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    try:
        pre, corrected = load(args.prelabel), load(args.corrected)
        require_same_clip([args.prelabel, args.corrected], [pre, corrected])
        ids = None
        if args.reviewed_ids is not None:
            ids = {int(value.strip()) for value in args.reviewed_ids.split(",")}
        r = analyse(pre, corrected, reviewed_ids=ids)
    except (CvatFormatError, ValueError, OSError) as exc:
        print(f"[LỖI] {exc}", file=sys.stderr)
        return 2
    md = to_markdown(r, Path(args.prelabel).name, Path(args.corrected).name, args.model)
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"Đã ghi {args.out}")
    else:
        print(md)
    if args.json:
        Path(args.json).write_text(json.dumps(r, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
