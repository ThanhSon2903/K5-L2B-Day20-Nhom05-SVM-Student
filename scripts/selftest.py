"""Tự kiểm bộ công cụ: đáp án biết trước của lab + chạy mọi CLI trên clip tổng hợp.

Chạy từ thư mục gốc repo:
    python3 scripts/selftest.py        (hoặc: make selftest)

In [OK] / [SAI] từng dòng, thoát mã 1 nếu có dòng sai. Không cần mạng, không cần ffmpeg.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from svmlab import agreement, check_tracks, gold_compare, iaa_video, make_clips, prelabel_acceptance, session, synthetic, taxonomy  # noqa: E402
from svmlab.cvat_video import load  # noqa: E402
from svmlab.matching import flicker_count  # noqa: E402

FAILS: list[str] = []


def kiem(ten: str, ok: bool, chi_tiet: str = "") -> None:
    print(f"[{'OK' if ok else 'SAI'}] {ten}" + (f" — {chi_tiet}" if chi_tiet and not ok else ""))
    if not ok:
        FAILS.append(ten)


def known_answers() -> None:
    print("== Đáp án biết trước trong đề lab ==")
    f1 = agreement.f1_from_totals(20, 16, 12)
    kiem("F1: A 20 nhãn, B 16 nhãn, 12 cặp khớp → 0,67", round(f1, 2) == 0.67, f"ra {f1:.3f}")
    fl = flicker_count(list("RRRGRGGG"), real_change_indices=[3])
    kiem("Flicker R,R,R,G,R,G,G,G (đổi thật ở vị trí 3) → 2", fl == 2, f"ra {fl}")
    d = gold_compare.decide(62, 0, 4, 0)
    kiem("62 nhãn, 4 lỗi chính → Rework", d.verdict == "Rework", d.reason)
    d = gold_compare.decide(60, 0, 2, 1)
    kiem("60 nhãn, 2 lỗi chính, 1 ca mơ hồ chờ → Hold", d.verdict == "Hold", d.reason)
    d = gold_compare.decide(40, 1, 0, 0)
    kiem("có lỗi nặng → Rework kể cả khi mẫu < 60", d.verdict == "Rework", d.reason)
    d = gold_compare.decide(59, 0, 0, 0)
    kiem("mẫu 59 nhãn, không lỗi nặng → Kiểm thêm", d.verdict == "Kiểm thêm", d.reason)
    d = gold_compare.decide(60, 0, 3, 0)
    kiem("60 nhãn, 3 lỗi chính (5,0%) → Release", d.verdict == "Release", d.reason)
    kiem("Điểm F1: 0,50 → 0; 0,85 → 15; 0,675 → 7,5",
         gold_compare.f1_points(0.5) == 0 and gold_compare.f1_points(0.85) == 15
         and abs(gold_compare.f1_points(0.675) - 7.5) < 1e-9)
    cmd = make_clips.cut_cmd("blurred.mp4", 80, "clip_01.mp4")
    kiem("Lệnh ffmpeg cắt clip khớp lab (10 s, fps=5, 1280, -an, crf 20)",
         cmd[cmd.index("-t") + 1] == "10" and "fps=5,scale=1280:-2" in cmd and "-an" in cmd
         and cmd[cmd.index("-crf") + 1] == "20", " ".join(cmd))


def taxonomy_sync() -> None:
    print("== Taxonomy Road v2.0 ==")
    path = ROOT / "cvat" / "labels.json"
    if path.exists():
        same = json.loads(path.read_text(encoding="utf-8")) == json.loads(taxonomy.to_json())
        kiem("cvat/labels.json khớp svmlab/taxonomy.py", same, "chạy lại: make labels")
    else:
        kiem("cvat/labels.json tồn tại", False, "chạy: make labels")
    kiem("Không có lớp xe/người trong taxonomy", not (set(taxonomy.LABELS) & taxonomy.FORBIDDEN_LABELS))


def synthetic_clip(tmp: Path) -> None:
    print("== Clip tổng hợp 50 frame ==")
    p = synthetic.write_all(tmp)
    v = load(p["gold"])
    kiem("Đọc lại file CVAT vừa ghi: 50 frame, 6 track", v.n_frames == 50 and len(v.tracks) == 6)

    r = iaa_video.analyse([str(p["an"]), str(p["binh"]), str(p["chi"])])
    pairs = {(x["a"], x["b"]): x for x in r["pairs"]}
    ab = next(x for k, x in pairs.items() if "binh" in k[1] and "an" in k[0])
    ac = next(x for k, x in pairs.items() if "chi" in k[1] and "an" in k[0])
    kiem("IAA an↔binh: 1 ID switch (biển bị tách track)", ab["id_switches"] == 1, f"ra {ab['id_switches']}")
    kiem("IAA an↔binh: làn lệch ≤ 5 px vẫn khớp, F1 lane = 1,00", ab["per_class"]["lane"]["f1"] == 1.0)
    cw = ac["per_class"]["crosswalk"]
    kiem("IAA an↔chi: crosswalk thiếu 10/30 frame → F1 0,80", round(cw["f1"], 2) == 0.80, f"ra {cw['f1']:.3f}")
    k = ac["kappa"]["traffic_sign.group"]["kappa"]
    kiem("IAA an↔chi: kappa nhóm biển = 0 → cần sửa quy tắc", k == 0.0, f"ra {k}")
    fl = {x["annotator"]: x["flicker"] for x in r["flicker"]}
    kiem("Flicker: binh 4 (2 đợt nhấp nháy), an 0, chi 0",
         [v for k2, v in sorted(fl.items())] == [0, 4, 0], str(fl))
    alpha = {x["attribute"]: x for x in r["alpha"]}
    kiem("α traffic_sign.group < 0,667 → không dùng", alpha["traffic_sign.group"]["alpha"] < 0.667)
    kiem("α traffic_light.color ≥ 0,800 → tin dùng", alpha["traffic_light.color"]["alpha"] >= 0.8)

    findings = check_tracks.run_checks(load(p["binh"]))
    codes = sorted(f.code for f in findings)
    kiem("check_tracks binh: 1 QCV-21 (đổi ID) + 1 QCV-22 (flicker)", codes == ["QCV-21", "QCV-22"], str(codes))
    kiem("check_tracks an: không có ứng viên", check_tracks.run_checks(load(p["an"])) == [])

    pr = prelabel_acceptance.analyse(load(p["model"]), load(p["gold"]))
    c = pr["counts"]
    kiem("Pre-label: accept 3, edit 1, delete 1, missed 2", (c["accept"], c["edit"], c["delete"], c["missed"]) == (3, 1, 1, 2), str(c))

    rows = gold_compare.compare_to_gold(str(p["gold"]), [str(p["an"]), str(p["binh"])])
    kiem("So team-gold: an F1 1,00 → 15 điểm", rows[0]["micro_f1"] == 1.0 and rows[0]["f1_points"] == 15)
    refs = gold_compare.qc_reference_exports(p["qc"].parent, "demo")
    qc = gold_compare.read_qc(str(p["qc"]), refs)
    d = gold_compare.decide(qc.n_checked, qc.severe, qc.major, qc.ambiguous_pending)
    kiem("qc2_sheet.csv tổng hợp: 62 nhãn, 4 chính → Rework", (qc.n_checked, qc.major, d.verdict) == (62, 4, "Rework"))

    print("== Chạy CLI như học viên ==")
    out = tmp / "out"
    out.mkdir()
    rc = [
        iaa_video.main([str(p["an"]), str(p["binh"]), str(p["chi"]), "--out", str(out / "iaa_report.md"),
                        "--json", str(out / "iaa.json")]),
        check_tracks.main([str(p["binh"]), "--out", str(out / "check.md")]),
        prelabel_acceptance.main(["--prelabel", str(p["model"]), "--corrected", str(p["gold"]),
                                  "--model", "demo", "--out", str(out / "prelabel_report.md")]),
        gold_compare.main([str(p["an"]), "--gold", str(p["gold"]), "--qc", str(p["qc"]),
                           "--qc-exports", str(p["qc"].parent), "--team", "demo", "--demo", "--out", str(out / "gold.md")]),
        make_clips.main(["cut", "blurred.mp4", "--starts", "80,135", "--out-dir", str(out / "clips"), "--dry-run"]),
    ]
    kiem("5 CLI thoát mã 0", rc == [0] * 5, str(rc))
    md = (out / "iaa_report.md").read_text(encoding="utf-8")
    kiem("iaa_report.md có bảng F1, kappa, α, flicker", all(s in md for s in ("F1", "Kappa", "α", "Flicker")))
    kiem("gold.md ghi quyết định kèm chữ (không chỉ ký hiệu)", "↻ Rework" in (out / "gold.md").read_text(encoding="utf-8"))
    bad = tmp / "bad.xml"
    bad.write_text("<annotations><meta></annotations", encoding="utf-8")
    kiem("File CVAT hỏng → báo lỗi rõ, mã 2 (không traceback)", check_tracks.main([str(bad)]) == 2)


def session_assignment() -> None:
    print("== Phân clip theo session code ==")
    pool = session.load_pool("20")
    a = session.assign("N03", "DEMO2026", pool)
    clips = [a["overlap"], *a["private"], *a["stretch"]]
    kiem("1 overlap + 6 riêng + 2 stretch, không trùng", len(set(clips)) == 9 and len(a["private"]) == 6)
    kiem("cùng mã nhóm + mã phiên → cùng phân clip", session.assign("n03", "demo2026", pool[::-1]) == a)
    kiem("đổi mã phiên → đổi phân clip", session.assign("N03", "DEMO2027", pool)["private"] != a["private"])
    overlaps = {session.assign(f"N{k:02d}", "DEMO2026", pool)["overlap"] for k in range(1, 9)}
    kiem("cả lớp cùng overlap clip trong một phiên", len(overlaps) == 1)


def main() -> int:
    known_answers()
    taxonomy_sync()
    session_assignment()
    with tempfile.TemporaryDirectory() as d:
        synthetic_clip(Path(d))
    print()
    if FAILS:
        print(f"{len(FAILS)} dòng SAI. Đừng nộp số liệu cho tới khi selftest xanh.")
        return 1
    print("Selftest xanh: bộ công cụ cho đúng các đáp án biết trước.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
