"""Kiểm tra máy trước buổi lab Day 20. Chạy: python3 check_setup.py (Windows: py check_setup.py)."""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
launcher = "py" if sys.platform == "win32" else "python3"
loi = 0


def kiem(ten: str, ok: bool, goi_y: str = "", bat_buoc: bool = True) -> None:
    global loi
    if ok:
        print(f"[OK]    {ten}")
    else:
        print(f"[{'THIẾU' if bat_buoc else 'TÙY'}] {ten}" + (f" → {goi_y}" if goi_y else ""))
        loi += bat_buoc


kiem(f"Python {sys.version.split()[0]} (cần ≥ 3.10)", sys.version_info >= (3, 10),
     "cài Python 3.10+ từ python.org; Windows tích 'Add python.exe to PATH'")
try:
    sys.path.insert(0, str(ROOT))
    import svmlab  # noqa: F401
    from svmlab import cvat_video, iaa_video  # noqa: F401
    kiem("import được gói svmlab", True)
except Exception as exc:  # pragma: no cover - chỉ để báo lỗi máy học viên
    kiem("import được gói svmlab", False, f"chạy lệnh ở thư mục gốc repo ({exc})")
kiem("cvat/labels.json có sẵn", (ROOT / "cvat" / "labels.json").is_file(),
     "kiểm tra đã tải đủ tệp từ repo bài lab")
kiem("ffmpeg và ffprobe (chỉ Coach cần để cắt clip)", all(shutil.which(name) for name in ("ffmpeg", "ffprobe")),
     "macOS: brew install ffmpeg · Windows: winget install Gyan.FFmpeg", bat_buoc=False)
raw = [p for p in (ROOT / "data").rglob("*") if p.suffix.lower() in {".mp4", ".mov", ".avi", ".mkv"}]
if raw:
    print(f"[LƯU Ý] có {len(raw)} file video trong data/: .gitignore đã chặn, đừng dùng git add -f")

print()
print(f"Sẵn sàng. Chạy tiếp: {launcher} scripts/selftest.py" if not loi else f"Còn {loi} mục thiếu, sửa rồi chạy lại.")
sys.exit(1 if loi else 0)
