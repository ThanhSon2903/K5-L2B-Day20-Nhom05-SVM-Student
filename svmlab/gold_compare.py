"""So từng annotator với team-gold trên overlap clip, và áp quy tắc Release / Hold / Rework từ Phiếu QC 2.

Chạy:
    python3 -m svmlab.gold_compare --gold cvat_export/t3_clip01_gold.xml \
        cvat_export/t3_clip01_an.xml cvat_export/t3_clip01_binh.xml \
        --qc qc2_sheet.csv --qc-exports cvat_export --team t3 \
        --session-report session.md --out gold_report.md

Hai phần, chạy riêng được:
1. `--gold` + file annotator: F1 theo lớp, kappa thuộc tính, ID switch / 100 track-frame so với team-gold,
   và điểm "Kết quả nhãn" phần F1 theo đường tuyến tính của rubric (F1 0,50 → 0; 0,85 → 15).
2. `--qc`: đọc qc2_sheet.csv (mỗi dòng là một nhãn đã kiểm), đếm lỗi theo mức và ra quyết định.

Quy tắc quyết định (lab mục 7):
- có ≥ 1 lỗi nặng → ↻ Rework (lỗi nặng luôn quyết định, kể cả khi mẫu chưa đủ);
- phiếu còn dòng thiếu/sai mức lỗi hoặc thiếu label_id → sửa phiếu, chưa quyết định;
- mẫu < 60 nhãn → kiểm thêm, chưa quyết định;
- lỗi chính > 5% số nhãn kiểm → ↻ Rework;
- còn ca mơ hồ chưa được duyệt → ⏸ Hold;
- còn lại → ✓ Release.
Ký hiệu luôn đi kèm chữ, không truyền thông tin chỉ bằng màu.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path

from . import agreement, taxonomy
from .check_tracks import SEVERITY as VIDEO_QC_SEVERITY
from .cvat_video import CvatFormatError, annotator_name, input_fingerprints, load, require_independent_exports, require_same_clip
from .matching import IOU_THRESHOLD, POLYLINE_MATCH_PX, compare, id_switches

MIN_SAMPLE = 60
MAJOR_LIMIT = 0.05
F1_ZERO, F1_FULL, F1_POINTS = 0.50, 0.85, 15.0

QC_COLUMNS = ["label_id", "clip", "frame", "track_id", "label", "qc_code", "severity", "rule_id",
              "ambiguous_pending", "note"]
SEVERITIES = {"nặng": "severe", "nang": "severe", "severe": "severe",
              "chính": "major", "chinh": "major", "major": "major",
              "nhẹ": "minor", "nhe": "minor", "minor": "minor"}
DAY11_CODES = {f"QC1-{i:02d}" for i in range(1, 13)} | {f"QC2-{i:02d}" for i in range(13, 21)}
YES = {"1", "yes", "y", "true", "có", "co", "x"}
NO = {"", "0", "no", "n", "false", "không", "khong"}

ICON = {"Release": "✓", "Hold": "⏸", "Rework": "↻", "Kiểm thêm": "…"}


def f1_points(f1: float | None) -> float | None:
    """Điểm phần F1 của tiêu chí Kết quả nhãn: tuyến tính 0,50 → 0, 0,85 → 15, kẹp trong [0, 15]."""
    if f1 is None:
        return None
    x = (f1 - F1_ZERO) / (F1_FULL - F1_ZERO) * F1_POINTS
    return max(0.0, min(F1_POINTS, x))


@dataclass
class QcSummary:
    n_checked: int
    severe: int
    major: int
    minor: int
    ambiguous_pending: int
    unknown_severity: list[str]
    available_by_clip: dict[str, int] = field(default_factory=dict)
    checked_by_clip: dict[str, int] = field(default_factory=dict)

    @property
    def major_rate(self) -> float | None:
        return self.major / self.n_checked if self.n_checked else None

    @property
    def missing_coverage(self) -> list[str]:
        return [clip for clip, available in self.available_by_clip.items()
                if available and not self.checked_by_clip.get(clip)]


@dataclass
class Decision:
    verdict: str  # Release | Hold | Rework | Kiểm thêm
    reason: str

    @property
    def label(self) -> str:
        return f"{ICON[self.verdict]} {self.verdict}"


def decide(n_checked: int, severe: int, major: int, ambiguous_pending: int, invalid_rows: int = 0,
           missing_coverage: list[str] | None = None) -> Decision:
    """Áp quy tắc quyết định của lab. Ví dụ: 62 nhãn, 4 lỗi chính → Rework (6,5% > 5%).

    `invalid_rows`: số dòng phiếu có dữ liệu thiếu, sai hoặc mâu thuẫn. Chưa sửa phiếu thì
    không quyết định được (trừ khi đã có lỗi nặng), vì dòng đó có thể là lỗi nặng hoặc lỗi chính.
    """
    if severe >= 1:
        return Decision("Rework", f"có {severe} lỗi nặng")
    if invalid_rows:
        return Decision("Kiểm thêm", f"{invalid_rows} dòng phiếu QC chưa hợp lệ. Sửa phiếu rồi chạy lại")
    if n_checked < MIN_SAMPLE:
        return Decision("Kiểm thêm", f"mẫu mới {n_checked} nhãn, cần ≥ {MIN_SAMPLE}")
    if missing_coverage:
        return Decision("Kiểm thêm", f"chưa có mẫu hợp lệ trên clip có nhãn: {', '.join(missing_coverage)}")
    rate = major / n_checked
    if rate > MAJOR_LIMIT:
        return Decision("Rework", f"lỗi chính {major}/{n_checked} = {_f(100 * rate, 1)}% > {100 * MAJOR_LIMIT:.0f}%")
    if ambiguous_pending:
        return Decision("Hold", f"còn {ambiguous_pending} ca mơ hồ chưa được duyệt")
    return Decision("Release", f"0 lỗi nặng, lỗi chính {_f(100 * rate, 1)}% ≤ {100 * MAJOR_LIMIT:.0f}%, không còn ca mơ hồ chờ")


def qc_clips_from_session(report: str) -> list[str]:
    """Đọc overlap và các clip riêng bắt buộc từ bảng do session assign tạo (nhóm: 6, cá nhân: 3)."""
    solo = any(line.strip() == "- Hình thức: cá nhân" for line in report.splitlines())
    roles = ["Overlap (mọi annotator gán độc lập)", *(f"Riêng {i}" for i in range(1, 4 if solo else 7))]
    clips = {}
    for line in report.splitlines():
        if not line.startswith("|"):
            continue
        columns = [value.strip() for value in line.strip("|").split("|")]
        if len(columns) == 2 and columns[0] in roles:
            role, clip = columns
            if not clip or role in clips:
                raise ValueError("session.md có dòng phân clip không hợp lệ. Chạy lại session assign.")
            clips[role] = clip.casefold()
    if len(clips) != len(roles) or len(set(clips.values())) != len(roles):
        raise ValueError(f"session.md cần đúng một overlap clip và {len(roles) - 1} clip riêng khác nhau. "
                         "Chạy lại session assign.")
    return [clips[role] for role in roles]


def qc_reference_exports(directory: Path, team: str, required_clips: list[str] | None = None) -> dict[str, Path]:
    """Chọn bản team-gold hoặc bản cuối duy nhất của từng clip."""
    if not directory.is_dir():
        raise ValueError(f"không thấy thư mục XML v1: {directory}")
    clips: dict[str, list[tuple[str, Path]]] = {}
    prefix = f"{team.casefold()}_"
    for file in sorted(directory.iterdir()):
        if not file.is_file() or file.suffix.casefold() != ".xml":
            continue
        stem = file.stem.casefold()
        clip, _, alias = stem[len(prefix):].rpartition("_")
        if not stem.startswith(prefix) or not clip or not alias:
            raise ValueError(f"{file.name}: cần đặt tên team_clip_annotator.xml với mã nhóm {team}")
        clips.setdefault(clip, []).append((alias, file))
    if not clips:
        raise ValueError(f"không thấy XML v1 trong {directory}")
    scope = [clip.casefold() for clip in required_clips] if required_clips is not None else list(clips)
    missing = [clip for clip in scope if clip not in clips]
    if missing:
        raise ValueError(f"thiếu XML v1 để kiểm QC cho {', '.join(missing)}")
    references = {}
    for clip in scope:
        exports = clips[clip]
        gold = [path for alias, path in exports if alias == "team-gold"]
        candidates = gold or [path for _, path in exports]
        if len(candidates) != 1:
            raise ValueError(f"{clip}: cần một bản cuối duy nhất làm nguồn kiểm QC")
        references[clip] = candidates[0]
    return references


def read_qc(path: str, references: dict[str, Path] | None = None) -> QcSummary:
    """Đếm mỗi nhãn theo (clip, frame, track_id), lấy mức nặng nhất nếu có nhiều lỗi."""
    track_frames = {}
    for clip, reference in (references or {}).items():
        video = load(reference)
        require_same_clip([str(reference)], [video])
        track_frames[clip] = {
            (frame, track.id): track.label for track in video.tracks for frame in track.frames
            if 0 <= frame < video.n_frames
        }
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        required = {"label_id", "clip", "frame", "track_id", "label", "qc_code", "severity"}
        missing = required - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"{path}: thiếu cột {', '.join(sorted(missing))} (xem templates/qc2_sheet.csv)")
        worst: dict[tuple[str, int, int], int] = {}
        ambiguous: set[tuple[str, int, int]] = set()
        id_keys: dict[str, tuple[str, int, int]] = {}
        labels: dict[tuple[str, int, int], str] = {}
        unknown: list[str] = []
        rank = {"": 0, "minor": 1, "major": 2, "severe": 3}
        for i, row in enumerate(reader, start=2):
            if not any((v or "").strip() for v in row.values() if isinstance(v, str)):
                continue  # dòng trống không phải một nhãn đã kiểm
            lid = (row.get("label_id") or "").strip()
            clip = (row.get("clip") or "").strip().casefold()
            label = (row.get("label") or "").strip()
            sev_raw = (row.get("severity") or "").strip().lower()
            code = (row.get("qc_code") or "").strip().upper()
            sev = SEVERITIES.get(sev_raw, "")
            try:
                frame = int(row.get("frame") or "")
                track_id = int(row.get("track_id") or "")
            except ValueError:
                unknown.append(f"dòng {i}: frame và track_id phải là số nguyên không âm")
                continue
            if not lid or not clip or label not in taxonomy.LABELS or min(frame, track_id) < 0:
                unknown.append(f"dòng {i}: cần label_id, clip, frame, track_id và lớp Road v2.0 hợp lệ")
                continue
            key = (clip, frame, track_id)
            if references is not None:
                if clip not in track_frames:
                    unknown.append(f"dòng {i}: {clip} ngoài phạm vi mẫu QC")
                    continue
                expected_label = track_frames[clip].get((frame, track_id))
                if expected_label is None:
                    unknown.append(f"dòng {i}: {clip}, frame {frame}, track {track_id} không có trong XML QC")
                    continue
                if expected_label != label:
                    unknown.append(f"dòng {i}: {clip}, frame {frame}, track {track_id} có lớp '{expected_label}' trong XML QC")
                    continue
            if id_keys.setdefault(lid, key) != key or labels.setdefault(key, label) != label:
                unknown.append(f"dòng {i}: label_id '{lid}' hoặc lớp mâu thuẫn với dòng đã ghi")
                continue
            if (code and not sev) or (sev_raw and not code):
                unknown.append(f"dòng {i}: cần điền cả mã lỗi và mức nặng/chính/nhẹ, hoặc để trống cả hai")
                continue
            video_severity = VIDEO_QC_SEVERITY.get(code)
            if video_severity and sev != SEVERITIES[video_severity]:
                unknown.append(f"dòng {i}: {code} phải ghi mức '{video_severity}'")
                continue
            if code and not video_severity and code not in DAY11_CODES:
                unknown.append(f"dòng {i}: mã QC '{code}' không hợp lệ")
                continue
            if code and not (row.get("rule_id") or "").strip():
                unknown.append(f"dòng {i}: lỗi {code} cần Rule ID (cột rule_id)")
                continue
            pending = (row.get("ambiguous_pending") or "").strip().lower()
            if pending in YES:
                ambiguous.add(key)
            elif pending not in NO:
                unknown.append(f"dòng {i}: ambiguous_pending cần yes/no hoặc để trống")
                continue
            worst[key] = max(worst.get(key, 0), rank[sev])
    counts = {r: sum(v == rank[r] for v in worst.values()) for r in ("severe", "major", "minor")}
    available = {clip: len(labels) for clip, labels in track_frames.items()}
    checked = dict.fromkeys(available, 0)
    if references is not None:
        for clip, _, _ in worst:
            checked[clip] += 1
    return QcSummary(len(worst), counts["severe"], counts["major"], counts["minor"], len(ambiguous), unknown,
                     available, checked)


def compare_to_gold(gold_path: str, paths: list[str], iou_thr: float = IOU_THRESHOLD,
                    poly_px: float = POLYLINE_MATCH_PX) -> list[dict]:
    gold = load(gold_path)
    videos = [load(path) for path in paths]
    require_independent_exports([gold_path, *paths], [gold, *videos])
    labels = list(taxonomy.LABELS)
    rows = []
    for p, v in zip(paths, videos):
        require_same_clip([gold_path, p], [gold, v])
        res = compare(gold, v, None, labels, iou_thr, poly_px)
        per_class, tot = {}, [0, 0, 0]
        for label, (tp, fp, fn) in sorted(res.counts.items()):
            _, _, f1 = agreement.f1_from_counts(tp, fp, fn)
            per_class[label] = {"tp": tp, "fp": fp, "fn": fn, "f1": f1}
            tot = [tot[0] + tp, tot[1] + fp, tot[2] + fn]
        micro = agreement.f1_from_counts(*tot)[2] if sum(tot) else None
        kappas = {}
        for label, attr in taxonomy.KAPPA_ATTRIBUTES:
            ms = [m for m in res.matches if m.label == label]
            k = agreement.cohen_kappa([m.shape_a.attributes.get(attr, "") for m in ms],
                                      [m.shape_b.attributes.get(attr, "") for m in ms])
            kappas[f"{label}.{attr}"] = {"n": len(ms), "kappa": k}
        sw = id_switches(res.matches)
        rows.append({"file": p, "per_class": per_class, "micro_f1": micro, "f1_points": f1_points(micro),
                     "kappa": kappas, "id_switches": sw,
                     "id_switches_per_100": 100 * sw / len(res.matches) if res.matches else None})
    return rows


def _f(x, nd: int = 2) -> str:
    return "—" if x is None else f"{x:.{nd}f}".replace(".", ",")


def to_markdown(gold_path: str | None, rows: list[dict], qc: QcSummary | None, dec: Decision | None) -> str:
    lines = ["# So với team-gold và quyết định", ""]
    if gold_path:
        lines += [f"Team-gold: `{Path(gold_path).name}`", "",
                  "| Annotator | F1 (micro) | Điểm F1 /15 | ID switch | IDsw/100 track-frame |", "|---|---|---|---|---|"]
        for r in rows:
            lines.append(f"| {Path(r['file']).stem} | {_f(r['micro_f1'])} | {_f(r['f1_points'], 1)} | "
                         f"{r['id_switches']} | {_f(r['id_switches_per_100'])} |")
        lines += ["", "F1 theo lớp:", "", "| Annotator | Lớp | TP | FP | FN | F1 |", "|---|---|---|---|---|---|"]
        for r in rows:
            for label, c in r["per_class"].items():
                lines.append(f"| {Path(r['file']).stem} | {label} | {c['tp']} | {c['fp']} | {c['fn']} | {_f(c['f1'])} |")
        lines += ["", "Kappa thuộc tính trên cặp khớp với gold (n = số cặp):", "",
                  "| Annotator | Thuộc tính | n | kappa |", "|---|---|---|---|"]
        for r in rows:
            for name, k in r["kappa"].items():
                if k["n"]:
                    lines.append(f"| {Path(r['file']).stem} | {name} | {k['n']} | {_f(k['kappa'])} |")
        lines.append("")
    if qc and dec:
        rate = qc.major_rate
        lines += ["## Phiếu QC 2", "",
                  f"Mẫu kiểm: {qc.n_checked} nhãn (≥ {MIN_SAMPLE}) · lỗi nặng: {qc.severe} · "
                  f"lỗi chính: {qc.major} ({_f(100 * rate if rate is not None else None, 1)}%) · lỗi nhẹ: {qc.minor} · "
                  f"ca mơ hồ chờ duyệt: {qc.ambiguous_pending}", "",
                  f"**Quyết định: {dec.label}** — lý do: {dec.reason}.", ""]
        if qc.available_by_clip:
            lines += ["| Clip | Nhãn đã kiểm | Nhãn trong XML | Trạng thái mẫu |", "|---|---:|---:|---|"]
            for clip, available in qc.available_by_clip.items():
                checked = qc.checked_by_clip[clip]
                status = "Đã lấy mẫu" if checked else "Chưa lấy mẫu" if available else "Không có nhãn trong XML"
                lines.append(f"| {clip} | {checked} | {available} | {status} |")
            lines.append("")
        if qc.unknown_severity:
            lines += ["> Dòng phiếu chưa hợp lệ. Sửa các mục dưới đây và chạy lại.", ""]
            lines += [f"> - {u}" for u in qc.unknown_severity] + [""]
        lines += ["Chép số liệu vào memo 5 dòng (templates/decision.md). Rủi ro còn lại lấy từ thẻ metadata clip.", ""]
    return "\n".join(lines)


def build_report(gold_path: str | None, paths: list[str], qc_path: str | None = None,
                 references: dict[str, Path] | None = None) -> tuple[str, list[dict], QcSummary | None, Decision | None]:
    paths = sorted(paths, key=lambda path: Path(path).name.casefold())
    inputs = [Path(p) for p in paths]
    if gold_path:
        inputs.append(Path(gold_path))
    if qc_path:
        if not references:
            raise ValueError("cần XML v1 để đối chiếu Phiếu QC 2")
        selected_gold = {p.resolve() for p in references.values() if annotator_name(p).casefold() == "team-gold"}
        if gold_path and Path(gold_path).resolve() not in selected_gold:
            raise ValueError("--gold phải là bản team-gold dùng để kiểm Phiếu QC 2")
        inputs.extend([Path(qc_path), *references.values()])
    rows = compare_to_gold(gold_path, paths) if gold_path else []
    qc = read_qc(qc_path, references) if qc_path else None
    dec = (decide(qc.n_checked, qc.severe, qc.major, qc.ambiguous_pending, len(qc.unknown_severity),
                  qc.missing_coverage) if qc else None)
    md = to_markdown(gold_path, rows, qc, dec)
    md += "\n## Tệp đầu vào (SHA-256)\n\n" + input_fingerprints(inputs)
    return md, rows, qc, dec


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="So với team-gold và áp quy tắc Release / Hold / Rework.")
    ap.add_argument("files", nargs="*", help="file CVAT của từng annotator trên overlap clip")
    ap.add_argument("--gold", help="file CVAT team-gold")
    ap.add_argument("--qc", help="qc2_sheet.csv")
    ap.add_argument("--out")
    ap.add_argument("--qc-exports", type=Path, help="thư mục XML v1 để đối chiếu từng dòng QC")
    ap.add_argument("--team", help="mã nhóm trong tên XML v1, ví dụ N03")
    scope = ap.add_mutually_exclusive_group()
    scope.add_argument("--session-report", type=Path, help="session.md do session assign tạo, dùng để chọn các clip QC bắt buộc")
    scope.add_argument("--demo", action="store_true", help="chỉ dùng cho bộ dữ liệu tổng hợp một clip")
    ap.add_argument("--json")
    args = ap.parse_args(argv)
    if bool(args.gold) != bool(args.files):
        ap.error("--gold và file annotator phải đi cùng nhau")
    if not args.qc and not args.gold:
        ap.error("cần --gold kèm ít nhất một file annotator, hoặc --qc, hoặc cả hai")
    if args.qc and (not args.qc_exports or not args.team):
        ap.error("--qc cần --qc-exports và --team để đối chiếu từng nhãn với XML")
    if args.qc and not (args.session_report or args.demo):
        ap.error("--qc cần --session-report; ví dụ tổng hợp một clip dùng --demo")
    try:
        clips = qc_clips_from_session(args.session_report.read_text(encoding="utf-8-sig")) if args.session_report else None
        refs = qc_reference_exports(args.qc_exports, args.team, clips) if args.qc else None
        if args.demo and refs and len(refs) != 1:
            raise ValueError("--demo chỉ dùng cho bộ dữ liệu tổng hợp có một clip")
        md, rows, qc, dec = build_report(args.gold, args.files, args.qc, refs)
    except (CvatFormatError, ValueError, OSError) as exc:
        print(f"[LỖI] {exc}", file=sys.stderr)
        return 2
    if args.out:
        Path(args.out).write_text(md, encoding="utf-8")
        print(f"Đã ghi {args.out}" + (f" · {dec.label}" if dec else ""))
    else:
        print(md)
    if args.json:
        data = {"gold": rows, "qc": asdict(qc) if qc else None,
                "decision": {"verdict": dec.verdict, "reason": dec.reason} if dec else None}
        Path(args.json).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
