"""Công cụ của coach: probe video đã làm mờ, dựng contact sheet để chọn đoạn, cắt clip 10 s ở 5 fps.

Học viên không cần chạy file này: coach upload pool clip đã cắt để học viên tải trước buổi;
session code đầu buổi quyết định nhóm gán clip nào (svmlab/session.py).
Chỉ chạy trên video **đã làm mờ** khuôn mặt và biển số (lab mục 4, bước 2). Không cắt từ video thô.

Chạy:
    python3 -m svmlab.make_clips probe blurred.mp4
    python3 -m svmlab.make_clips sheet blurred.mp4 --every 5 --out sheet.jpg
    python3 -m svmlab.make_clips cut blurred.mp4 --start 00:01:20 --out clips/clip_01.mp4
    python3 -m svmlab.make_clips cut blurred.mp4 --starts 80,135,210 --out-dir clips/   # nhiều clip
    thêm --dry-run để chỉ in lệnh ffmpeg, không chạy.

Lệnh cắt khớp lab:
    ffmpeg -ss START -t 10 -i blurred.mp4 -vf "fps=5,scale=1280:-2" -an -c:v libx264 -crf 20 clip_01.mp4
"""
from __future__ import annotations

import argparse
import json
import math
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CLIP_SECONDS = 10
FPS = 5
WIDTH = 1280
CRF = 20


def parse_time(text: str) -> float:
    """'80', '80.5', '01:20', '00:01:20.5' → giây."""
    parts = text.strip().split(":")
    if not 1 <= len(parts) <= 3:
        raise ValueError(f"thời điểm không hợp lệ: {text!r}")
    sec = 0.0
    for p in parts:
        sec = sec * 60 + float(p)
    if not math.isfinite(sec):
        raise ValueError(f"thời điểm không hợp lệ: {text!r}")
    if sec < 0:
        raise ValueError(f"thời điểm âm: {text!r}")
    return sec


def fmt_time(sec: float) -> str:
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{s:06.3f}"


def probe_cmd(src: str) -> list[str]:
    return ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", src]


def cut_cmd(src: str, start: float, out: str, seconds: float = CLIP_SECONDS, fps: int = FPS,
            width: int = WIDTH, crf: int = CRF) -> list[str]:
    return ["ffmpeg", "-y", "-ss", fmt_time(start), "-t", str(seconds), "-i", src,
            "-vf", f"fps={fps},scale={width}:-2", "-an", "-c:v", "libx264", "-crf", str(crf), out]


def sheet_cmd(src: str, out: str, every: float, cols: int = 6, rows: int = 6, thumb: int = 320) -> list[str]:
    """Contact sheet: một ảnh mỗi `every` giây, xếp lưới cols × rows, có ghi giờ để chọn START."""
    text = "drawtext=text='%{pts\\:hms}':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.6"
    vf = f"fps=1/{every},scale={thumb}:-2,{text},tile={cols}x{rows}"
    return ["ffmpeg", "-y", "-i", src, "-vf", vf, "-frames:v", "1", "-q:v", "3", out]


def summarise_probe(info: dict) -> dict:
    video = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    audio = [s for s in info.get("streams", []) if s.get("codec_type") == "audio"]
    num, _, den = (video.get("avg_frame_rate") or "0/1").partition("/")
    fps = float(num) / float(den or 1) if float(den or 1) else 0.0
    return {"duration_s": float(info.get("format", {}).get("duration", 0) or 0),
            "width": video.get("width"), "height": video.get("height"), "fps": round(fps, 3),
            "codec": video.get("codec_name"), "has_audio": bool(audio)}


def _run(cmd: list[str], dry: bool) -> int:
    print("$ " + shlex.join(cmd))
    if dry:
        return 0
    if shutil.which(cmd[0]) is None:
        print(f"[THIẾU] không thấy {cmd[0]} trong PATH. Cài ffmpeg (macOS: brew install ffmpeg; "
              "Windows: winget install Gyan.FFmpeg) rồi chạy lại.", file=sys.stderr)
        return 127
    return subprocess.run(cmd, check=False).returncode


def cut_clip(src: str, start: float, destination: Path, dry: bool) -> int:
    if dry:
        return _run(cut_cmd(src, start, str(destination)), True)
    count_cmd = ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
                 "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0"]
    if shutil.which("ffprobe") is None:
        return _run(count_cmd + [str(destination)], False)
    expected = CLIP_SECONDS * FPS
    with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
        staged = Path(temp) / destination.name
        rc = _run(cut_cmd(src, start, str(staged)), False)
        if rc:
            return rc
        probe = subprocess.run(count_cmd + [str(staged)], capture_output=True, text=True, check=False)
        if probe.returncode:
            print(probe.stderr, file=sys.stderr)
            return probe.returncode
        frames = probe.stdout.strip()
        if frames != str(expected):
            print(f"[LỖI] {destination}: có {frames or '0'}/{expected} frame. Chọn đoạn bắt đầu sớm hơn.",
                  file=sys.stderr)
            return 2
        staged.replace(destination)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Probe, contact sheet và cắt clip 10 s ở 5 fps (coach).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("probe")
    p.add_argument("src")
    s = sub.add_parser("sheet")
    s.add_argument("src")
    s.add_argument("--every", type=float, default=5.0, help="giây giữa hai ảnh (mặc định 5)")
    s.add_argument("--out", default="sheet.jpg")
    s.add_argument("--dry-run", action="store_true")
    c = sub.add_parser("cut")
    c.add_argument("src")
    c.add_argument("--start", help="một thời điểm bắt đầu (giây hoặc hh:mm:ss)")
    c.add_argument("--starts", help="nhiều thời điểm, cách nhau dấu phẩy")
    c.add_argument("--out", help="file ra khi dùng --start")
    c.add_argument("--out-dir", default="clips", help="thư mục ra khi dùng --starts (clip_01.mp4, …)")
    c.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    if args.cmd == "probe":
        cmd = probe_cmd(args.src)
        if shutil.which("ffprobe") is None:
            return _run(cmd, False)
        r = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if r.returncode:
            print(r.stderr, file=sys.stderr)
            return r.returncode
        info = summarise_probe(json.loads(r.stdout))
        print(json.dumps(info, ensure_ascii=False, indent=2))
        if info["has_audio"]:
            print("Lưu ý: video còn âm thanh; lệnh cut đã có -an để bỏ.")
        return 0
    if args.cmd == "sheet":
        return _run(sheet_cmd(args.src, args.out, args.every), args.dry_run)

    try:
        if args.start:
            if not args.out:
                ap.error("--start cần --out")
            jobs = [(parse_time(args.start), args.out)]
        elif args.starts:
            Path(args.out_dir).mkdir(parents=True, exist_ok=True) if not args.dry_run else None
            jobs = [(parse_time(t), str(Path(args.out_dir) / f"clip_{k:02d}.mp4"))
                    for k, t in enumerate([t for t in args.starts.split(",") if t.strip()], start=1)]
            if not jobs:
                raise ValueError("--starts không có thời điểm nào")
        else:
            ap.error("cần --start hoặc --starts")
    except ValueError as exc:
        print(f"[LỖI] {exc}", file=sys.stderr)
        return 2
    try:
        for start, out in jobs:
            rc = cut_clip(args.src, start, Path(out), args.dry_run)
            if rc:
                return rc
    except OSError as exc:
        print(f"[LỖI] {exc}", file=sys.stderr)
        return 2
    print(f"Dự kiến cắt {len(jobs)} clip." if args.dry_run else
          f"Xong {len(jobs)} clip, mỗi clip đủ {CLIP_SECONDS * FPS} frame. Kiểm lại việc làm mờ trước khi phát.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
