"""Phân clip theo session code: clip tải trước buổi, nhưng chỉ biết gán clip nào khi coach công bố mã phiên.

Coach tải trước cả **pool** clip (nhiều hơn số clip mỗi nhóm cần). Đầu buổi coach đọc session code;
mỗi nhóm chạy lệnh assign với mã nhóm + session code để biết overlap clip, 6 clip riêng và 2 clip stretch.
Làm cá nhân thêm --solo: chỉ overlap + 3 clip riêng đầu là bắt buộc.
Không có session code thì không biết clip nào sẽ được chấm, nên gán trước ở nhà không dùng được.

Học viên dùng lệnh assign với `--pool data/pool.txt --clips-dir data/clips` để kiểm bản tải.
Học viên và coach dùng verify với cùng file pool và `--submission submission` để kiểm hồ sơ.
Xem README và SUBMISSION.md để lấy lệnh theo hệ điều hành.

--pool nhận: thư mục chứa clip (lấy tên file video, sắp xếp), file .txt mỗi dòng một tên clip,
hoặc một số N (clip_01 … clip_N).

- Overlap clip chỉ phụ thuộc session code: cả lớp cùng một overlap clip để coach so chéo.
- Clip riêng và stretch phụ thuộc mã nhóm + session code.
- verify đọc tên task CVAT / tên file để biết export thuộc clip nào, và (nếu có --after) giờ tạo task trong
  phần meta của file export: task tạo trước giờ bắt đầu buổi bị đánh dấu. Giờ này nằm trong file XML nên
  sửa được; nó chỉ bắt lỗi vô ý. Rào chính là pool lớn (≥ 3 lần số clip mỗi nhóm cần) và IAA trên overlap clip.
"""
from __future__ import annotations

import argparse
import hashlib
import random
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone, timedelta
from pathlib import Path

from . import gold_compare, iaa_video
from .cvat_video import CvatFormatError, _read_bytes, annotator_name, parse_bytes, private_metadata, source_path_fields

SEED_SALT = "day20-svm-road:"
N_PRIVATE = 6
N_PRIVATE_SOLO = 3  # làm cá nhân: chỉ bắt buộc 3 clip riêng đầu, 3 clip còn lại tùy chọn
N_STRETCH = 2
VIDEO_EXT = {".mp4", ".mov", ".avi", ".mkv"}
ICT = timezone(timedelta(hours=7))
_ID = re.compile(r"[A-Za-z0-9_-]{3,24}")
SUBMISSION_FILES = (
    "session.md", "guideline_v0.pdf", "guideline_v1.pdf", "changelog.md", "iaa_report.md",
    "prelabel_report.md", "edge_cases.csv", "qc2_sheet.csv", "decision.md", "gold_report.md",
    "clip_metadata.csv", "present.pdf",
)


def _norm(value: str, what: str) -> str:
    v = (value or "").strip()
    if not _ID.fullmatch(v):
        raise ValueError(f"{what} không hợp lệ: {value!r} (3–24 ký tự chữ, số, _ hoặc -)")
    return v.upper()


def _hash_int(text: str) -> int:
    return int(hashlib.sha256(text.encode()).hexdigest()[:8], 16) % (2 ** 31)


def session_seed(code: str) -> int:
    return _hash_int(f"{SEED_SALT}session:{_norm(code, 'session code')}")


def team_seed(team: str, code: str) -> int:
    return _hash_int(f"{SEED_SALT}{_norm(code, 'session code')}:{_norm(team, 'mã nhóm')}")


def session_tag(code: str) -> str:
    """8 ký tự hex ghi vào bài nộp: chứng minh nhóm dùng đúng mã phiên mà không lộ mã."""
    return hashlib.sha256(f"session:{_norm(code, 'session code')}".encode()).hexdigest()[:8]


def load_pool(spec: str) -> list[str]:
    p = Path(spec)
    if p.is_dir():
        names = sorted(clip_names(p))
    elif p.is_file():
        names = sorted({ln.strip() for ln in p.read_text(encoding="utf-8-sig").splitlines()
                        if ln.strip() and not ln.lstrip().startswith("#")})
    elif spec.strip().isdigit():
        n = int(spec)
        names = [f"clip_{k:02d}" for k in range(1, n + 1)]
    else:
        raise ValueError(f"--pool {spec!r}: không phải thư mục, file danh sách hay số clip")
    need = 1 + N_PRIVATE + N_STRETCH
    if len(names) < need:
        raise ValueError(f"pool có {len(names)} clip, cần ít nhất {need} (1 overlap + {N_PRIVATE} riêng + {N_STRETCH} stretch)")
    return names


def clip_names(directory: Path) -> set[str]:
    if not directory.is_dir():
        raise ValueError(f"không thấy thư mục clip {directory}")
    return {f.stem for f in directory.iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXT}


def validate_download(manifest: str, directory: str, pool: list[str]) -> None:
    if not Path(manifest).is_file():
        raise ValueError("--clips-dir cần --pool trỏ tới danh sách clip chuẩn của Coach")
    downloaded = clip_names(Path(directory))
    missing = sorted(set(pool) - downloaded)
    extra = sorted(downloaded - set(pool))
    if missing or extra:
        details = []
        if missing:
            details.append(f"thiếu {len(missing)} clip ({', '.join(missing)})")
        if extra:
            details.append(f"thừa {len(extra)} clip ({', '.join(extra)})")
        raise ValueError(f"thư mục clip lệch danh sách chuẩn: {'. '.join(details)}")


def assign(team: str, code: str, pool: list[str], solo: bool = False) -> dict:
    pool = sorted(set(pool))
    overlap = random.Random(session_seed(code)).choice(pool)
    rest = [c for c in pool if c != overlap]
    picked = random.Random(team_seed(team, code)).sample(rest, N_PRIVATE + N_STRETCH)
    return {"team": _norm(team, "mã nhóm"), "session_tag": session_tag(code), "seed": team_seed(team, code),
            "pool_sha256": hashlib.sha256("\n".join(pool).encode("utf-8")).hexdigest(),
            "pool_size": len(pool), "overlap": overlap, "private": sorted(picked[:N_PRIVATE]),
            "stretch": sorted(picked[N_PRIVATE:]), "solo": solo,
            "required_private": N_PRIVATE_SOLO if solo else N_PRIVATE}


def required_clips(a: dict) -> list[str]:
    """Overlap + các clip riêng bắt buộc (cá nhân: 3 clip đầu, nhóm: cả 6)."""
    return [a["overlap"], *a["private"][:a.get("required_private", N_PRIVATE)]]


def assignment_markdown(a: dict) -> str:
    lines = ["# Phân clip theo session code", "",
             f"- {'Cá nhân' if a.get('solo') else 'Nhóm'}: {a['team']}",
             f"- Hình thức: {'cá nhân' if a.get('solo') else 'nhóm'}", f"- Phiên: {a['session_tag']} (seed {a['seed']}, pool {a['pool_size']} clip)",
             f"- SHA-256 danh sách clip: `{a['pool_sha256']}`", "",
             "| Vai trò | Clip |", "|---|---|", f"| Overlap (mọi annotator gán độc lập) | {a['overlap']} |"]
    need = a.get("required_private", N_PRIVATE)
    lines += [f"| Riêng {k}{'' if k <= need else ' (tùy chọn khi làm cá nhân)'} | {c} |"
              for k, c in enumerate(a["private"], 1)]
    lines += [f"| Stretch {k} (tùy chọn, không tính điểm) | {c} |" for k, c in enumerate(a["stretch"], 1)]
    lines += ["", "Chỉ clip trong bảng này được chấm. Export từ clip khác không tính."]
    return "\n".join(lines) + "\n"


def clip_of(text: str, clips: list[str]) -> str | None:
    """Clip có tên nằm trong `text` (không phân biệt hoa thường; clip_1 không khớp clip_10 hay clip_1a). Ưu tiên tên dài nhất."""
    low = text.lower()
    for c in sorted(clips, key=len, reverse=True):
        if re.search(rf"(?<![a-z0-9]){re.escape(c.lower())}(?![a-z0-9])", low):
            return c
    return None


def task_created(data: bytes) -> datetime | None:
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return None
    text = (root.findtext("meta/task/created") or root.findtext("meta/job/created") or "").strip()
    if not text:
        return None
    try:
        return parse_after(text)
    except ValueError:
        return None


def parse_after(text: str) -> datetime:
    normalized = text.strip().replace(" ", "T", 1)
    if normalized.endswith("Z"):
        normalized = normalized[:-1] + "+00:00"
    # Python 3.10 requires three or six fractional digits. CVAT can export fewer.
    normalized = re.sub(r"[.,](\d+)(?=[+-]|$)", lambda m: "." + m[1][:6].ljust(6, "0"),
                        normalized, count=1)
    dt = datetime.fromisoformat(normalized)
    return dt if dt.tzinfo else dt.replace(tzinfo=ICT)


def verify(a: dict, files: list[str], after: datetime | None = None, pool: list[str] | None = None,
           *, expected_frames: int | None = None) -> list[dict]:
    """Dò tên clip trên cả pool (để clip_01_extra không bị nhận nhầm là clip_01), rồi mới kiểm có được phân không."""
    allowed = [a["overlap"], *a["private"], *a["stretch"]]
    names = sorted(set(pool or []) | set(allowed))
    rows = []
    for f in files:
        row = {"file": Path(f).name, "clip": None, "role": None, "created": None, "problems": []}
        try:
            data = _read_bytes(Path(f))
            video = parse_bytes(data, Path(f).name)
        except (OSError, CvatFormatError, zipfile.BadZipFile, OverflowError) as exc:
            row["problems"].append(f"không đọc được ({exc})")
            rows.append(row)
            continue
        if expected_frames is not None and video.n_frames != expected_frames:
            row["problems"].append(f"XML có {video.n_frames}/{expected_frames} frame. Xuất lại toàn bộ clip.")
        task_clip = clip_of(video.source_clip, names) or clip_of(video.name, names)
        file_clip = clip_of(Path(f).stem, names)
        if task_clip and file_clip and task_clip != file_clip:
            row["problems"].append(f"task '{video.name}' thuộc {task_clip}, còn tên file thuộc {file_clip}")
            rows.append(row)
            continue
        found = task_clip or file_clip
        clip = found if found in allowed else None
        row["clip"] = clip
        if clip is None:
            row["problems"].append(f"task '{video.name}' không thuộc clip được phân"
                                   + (f" ({found} không có trong session.md)" if found else ""))
        else:
            row["role"] = ("overlap" if clip == a["overlap"] else "riêng" if clip in a["private"] else "stretch")
        created = task_created(data)
        if created:
            row["created"] = created.astimezone(ICT).strftime("%Y-%m-%d %H:%M ICT")
        if after is not None:
            if created is None:
                row["problems"].append("file không có giờ tạo task (meta/task/created)")
            elif created < after:
                row["problems"].append(f"task tạo lúc {row['created']}, trước giờ bắt đầu buổi")
        rows.append(row)
    return rows


def missing_clips(a: dict, rows: list[dict]) -> list[str]:
    """Clip bắt buộc (overlap + riêng) chưa có export nào."""
    used = {r["clip"] for r in rows if r["clip"]}
    return [c for c in required_clips(a) if c not in used]


def verify_markdown(a: dict, rows: list[dict]) -> str:
    lines = [f"# Kiểm clip theo phiên {a['session_tag']}: nhóm {a['team']}", "",
             "| File | Clip | Vai trò | Task tạo lúc | Vấn đề |", "|---|---|---|---|---|"]
    for r in rows:
        lines.append(f"| {r['file']} | {r['clip'] or '—'} | {r['role'] or '—'} | {r['created'] or '—'} | "
                     f"{'; '.join(r['problems']) or 'ok'} |")
    missing = missing_clips(a, rows)
    lines += ["", f"Clip bắt buộc chưa có export: {', '.join(missing) if missing else 'không'}."]
    return "\n".join(lines) + "\n"


def export_files(paths: list[str]) -> list[str]:
    selected = []
    for name in paths:
        path = Path(name)
        if path.is_dir():
            found = sorted(p for p in path.rglob("*") if p.is_file() and p.suffix.lower() in {".xml", ".zip"})
            if not found:
                raise ValueError(f"thư mục {path} chưa có XML hoặc ZIP export CVAT")
            selected.extend(map(str, found))
        else:
            selected.append(name)
    return selected


def nonempty(path: Path) -> bool:
    return path.is_file() and path.stat().st_size > 0


def memo_verdict(markdown: str) -> str | None:
    """Đọc một kết luận duy nhất ở dòng Quyết định trong memo."""
    values = re.findall(r"^[ \t]*(?:\*\*)?Quyết định(?:\*\*)?:[ \t]*(.+)$", markdown, re.MULTILINE)
    if len(values) != 1:
        return None
    value = values[0].replace("**", "").strip()
    match = re.fullmatch(r"(?:(✓|⏸|↻)\ufe0f?\s*)?(Release|Hold|Rework)\s*(?:[—–-]\s*.+)?", value)
    if match is None:
        return None
    icon, verdict = match.groups()
    if icon and icon != gold_compare.ICON[verdict]:
        return None
    return verdict


def verify_submission(a: dict, root: Path, after: datetime | None, pool: list[str],
                      exit_ticket_in_form: bool = False) -> tuple[str, int]:
    files_required = (*SUBMISSION_FILES, "exit_ticket_retro.md") if not exit_ticket_in_form else SUBMISSION_FILES
    issues = [f"thiếu hoặc rỗng: {name}" for name in files_required if not nonempty(root / name)]
    session_report = root / "session.md"
    if nonempty(session_report) and session_report.read_text(encoding="utf-8-sig").strip() != assignment_markdown(a).strip():
        issues.append("session.md không khớp nhóm, mã phiên hoặc danh sách clip. Kiểm pool.txt rồi chạy lại session assign.")
    if not nonempty(root.parent / "TEAM.md"):
        issues.append("thiếu hoặc rỗng: TEAM.md ở thư mục gốc repo")
    if not any(nonempty(root / name) for name in ("cr_ids.txt", "cr_form.csv")):
        issues.append("thiếu hoặc rỗng: cr_ids.txt hoặc cr_form.csv")
    if len([p for p in (root / "prelabel").glob("*") if p.suffix.casefold() == ".xml" and nonempty(p)]) != 2:
        issues.append("prelabel/ cần đúng hai XML: bản gốc và bản đã review")

    export_root = root / "cvat_export"
    paths = sorted(p for p in export_root.rglob("*") if p.is_file() and p.suffix.casefold() == ".xml")
    rows = verify(a, list(map(str, paths)), after, pool, expected_frames=50)
    overlap = {"v0": set(), "v1": set()}
    overlap_paths: dict[str, list[str]] = {"v0": [], "v1": []}
    gold_paths = []
    final_clips = set()
    for path, row in zip(paths, rows):
        relative = path.relative_to(export_root)
        row["file"] = relative.as_posix()
        version = relative.parts[0]
        if len(relative.parts) != 2 or version not in overlap:
            issues.append(f"{relative}: lưu XML trực tiếp trong v0/ hoặc v1/")
            continue
        clip = row["clip"]
        if not clip or row["problems"]:
            continue
        prefix = f"{a['team']}_{clip}_".casefold()
        alias = annotator_name(path).casefold()
        if path.stem.casefold() != prefix + alias or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", alias):
            issues.append(f"{relative}: đặt tên theo team_clip_annotator.xml")
            continue
        if alias == "team-gold":
            if version != "v1" or clip != a["overlap"]:
                issues.append(f"{relative}: team-gold chỉ dùng cho overlap clip ở v1/")
            else:
                gold_paths.append(path)
        elif clip == a["overlap"]:
            overlap[version].add(alias)
            overlap_paths[version].append(str(path))
        elif version == "v1":
            final_clips.add(clip)
    for version, aliases in overlap.items():
        if not 2 <= len(aliases) <= 3:
            issues.append(f"{version}/ cần 2–3 bản độc lập của overlap clip ({a['overlap']})")
    if overlap["v0"] != overlap["v1"]:
        issues.append("dùng cùng bí danh annotator cho overlap clip ở v0 và v1")
    if all(len(paths) >= 2 for paths in overlap_paths.values()):
        iaa_report = root / "iaa_report.md"
        try:
            expected, _ = iaa_video.build_submission_report(overlap_paths)
            if nonempty(iaa_report):
                metrics, analysis = iaa_video.report_parts(iaa_report.read_text(encoding="utf-8-sig"))
                if analysis is None or metrics != iaa_video.report_parts(expected)[0]:
                    issues.append("iaa_report.md không khớp XML v0/v1. Tạo lại báo cáo IAA hai vòng trước khi nộp.")
        except (ValueError, OSError, zipfile.BadZipFile) as exc:
            issues.append(f"không kiểm lại được iaa_report.md: {exc}")
    if len(gold_paths) != 1:
        issues.append(f"v1/ cần đúng một team-gold của overlap clip ({a['overlap']})")
    missing = set(a["private"]) - final_clips
    if missing:
        issues.append(f"v1/ còn thiếu clip riêng: {', '.join(sorted(missing))}")

    report = root / "gold_report.md"
    qc_path = root / "qc2_sheet.csv"
    annotator_paths = overlap_paths["v1"]
    if len(gold_paths) == 1 and annotator_paths and nonempty(qc_path):
        try:
            references = gold_compare.qc_reference_exports(export_root / "v1", a["team"], [a["overlap"], *a["private"]])
            expected, _, qc, decision = gold_compare.build_report(str(gold_paths[0]), annotator_paths, str(qc_path), references)
            if qc.unknown_severity:
                issues.append(f"qc2_sheet.csv có {len(qc.unknown_severity)} dòng sai. Chạy gold_compare để xem và sửa.")
            if qc.n_checked < gold_compare.MIN_SAMPLE:
                issues.append(f"qc2_sheet.csv có {qc.n_checked}/{gold_compare.MIN_SAMPLE} nhãn hợp lệ.")
            if qc.missing_coverage:
                issues.append(f"qc2_sheet.csv chưa lấy mẫu trên clip có nhãn: {', '.join(qc.missing_coverage)}")
            if nonempty(report) and report.read_text(encoding="utf-8-sig").strip() != expected.strip():
                issues.append("gold_report.md không khớp XML v1 hoặc Phiếu QC 2. Chạy lại gold_compare trước khi nộp.")
            memo = root / "decision.md"
            if decision.verdict != "Kiểm thêm" and nonempty(memo):
                verdict = memo_verdict(memo.read_text(encoding="utf-8-sig"))
                if verdict is None:
                    issues.append("decision.md cần đúng một dòng Quyết định theo mẫu, ghi Release, Hold hoặc Rework.")
                elif verdict != decision.verdict:
                    issues.append(f"decision.md ghi {verdict}, nhưng báo cáo Gold hiện tại cho {decision.verdict}. Cập nhật memo.")
        except (ValueError, OSError, zipfile.BadZipFile) as exc:
            issues.append(f"không kiểm lại được gold_report.md: {exc}")

    for path in sorted(root.rglob("*")):
        suffix = path.suffix.casefold()
        if path.is_file() and suffix in {".zip", ".mp4", ".mov", ".avi", ".mkv"}:
            issues.append(f"{path.relative_to(root)}: bỏ ZIP/video khỏi bài nộp")
        elif path.is_file() and suffix == ".xml":
            try:
                xml = ET.parse(path).getroot()
            except ET.ParseError:
                issues.append(f"{path.relative_to(root)}: XML không đọc được")
                continue
            if xml.tag != "annotations":
                issues.append(f"{path.relative_to(root)}: cần XML CVAT có thẻ gốc annotations")
            if any(private_metadata(xml)) or any(source_path_fields(xml)):
                issues.append(f"{path.relative_to(root)}: chạy lệnh scrub để bỏ metadata tài khoản, link nội bộ và đường dẫn nguồn")

    md = verify_markdown(a, rows) + "\n## Hồ sơ nộp bài\n\n"
    md += "\n".join(f"- {issue}" for issue in issues) if issues else "Đủ tệp và bản xuất theo cấu trúc yêu cầu."
    return md + "\n", len(issues) + sum(bool(row["problems"]) for row in rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Phân clip theo mã nhóm + session code, và kiểm export đúng clip.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("assign", "verify"):
        s = sub.add_parser(name)
        s.add_argument("--team", required=True, help="mã nhóm, vd. N03")
        s.add_argument("--code", required=True, help="session code coach công bố đầu buổi")
        s.add_argument("--pool", required=True, help="thư mục clip, file danh sách, hoặc số clip N")
        s.add_argument("--clips-dir", help="đối chiếu clip đã tải với file danh sách truyền ở --pool")
        s.add_argument("--solo", action="store_true", help="làm cá nhân: bắt buộc overlap + 3 clip riêng")
        s.add_argument("--out")
    checker = sub.choices["verify"]
    checker.add_argument("--after", help="giờ bắt đầu buổi, vd. '2026-12-05 14:00' (mặc định giờ VN)")
    checker.add_argument("--submission", action="store_true", help="kiểm đủ hồ sơ, truyền thư mục submission thay cho export")
    checker.add_argument("--exit-ticket-in-form", action="store_true", help="Coach thu exit ticket và retro qua form")
    checker.add_argument("files", nargs="+", help="file XML/ZIP, thư mục export hoặc thư mục submission")
    args = ap.parse_args(argv)
    try:
        pool = load_pool(args.pool)
        if args.clips_dir is not None:
            validate_download(args.pool, args.clips_dir, pool)
        a = assign(args.team, args.code, pool, solo=args.solo)
        if args.cmd == "assign":
            md = assignment_markdown(a)
            bad = 0
        else:
            after = parse_after(args.after) if args.after else None
            if args.submission:
                if len(args.files) != 1 or not Path(args.files[0]).is_dir():
                    raise ValueError("--submission cần đúng một thư mục bài nộp")
                md, bad = verify_submission(a, Path(args.files[0]), after, pool, args.exit_ticket_in_form)
            else:
                rows = verify(a, export_files(args.files), after, pool)
                md = verify_markdown(a, rows)
                bad = sum(bool(r["problems"]) for r in rows) + len(missing_clips(a, rows))
        recommended = 3 * (1 + N_PRIVATE + N_STRETCH)
        # Pool riêng đúng 9 clip do Coach phát cho từng nhóm/cá nhân thì không cần cảnh báo.
        if 1 + N_PRIVATE + N_STRETCH < a["pool_size"] < recommended:
            print(f"[CẢNH BÁO] pool có {a['pool_size']} clip, khuyến nghị ít nhất {recommended} clip.",
                  file=sys.stderr)
        if args.out:
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            Path(args.out).write_text(md, encoding="utf-8")
            print(f"Đã ghi {args.out}")
        else:
            print(md)
    except (ValueError, OSError) as exc:
        print(f"[LỖI] {exc}", file=sys.stderr)
        return 2
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
