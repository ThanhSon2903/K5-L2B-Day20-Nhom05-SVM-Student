"""Đọc và ghi file CVAT for video 1.1 (annotations.xml, hoặc file .zip CVAT xuất ra).

Mô hình dữ liệu:
- `Video` gồm kích thước khung, số frame và danh sách `Track`.
- `Track` có `id`, `label` và `shapes`: dict frame → `Shape`. Frame có outside="1" không được lưu,
  nên "track có mặt ở frame f" tương đương `f in track.shapes`.

Script chỉ đọc file như dữ liệu, không thực thi nội dung nào trong file.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlsplit

Point = tuple[float, float]

SHAPE_TAGS = {"box": "rectangle", "polyline": "polyline", "polygon": "polygon", "points": "points"}
TAG_OF_KIND = {v: k for k, v in SHAPE_TAGS.items()}
_METADATA_PATHS = ("meta/task", "meta/job", "meta/project", "meta/project/tasks/task")


class CvatFormatError(ValueError):
    """File không phải bản xuất CVAT for video 1.1 đọc được."""


@dataclass
class Shape:
    kind: str  # rectangle | polyline | polygon | points
    points: list[Point]
    attributes: dict[str, str] = field(default_factory=dict)
    occluded: bool = False
    keyframe: bool = True

    def copy(self) -> "Shape":
        return Shape(self.kind, list(self.points), dict(self.attributes), self.occluded, self.keyframe)


@dataclass
class Track:
    id: int
    label: str
    shapes: dict[int, Shape] = field(default_factory=dict)

    @property
    def frames(self) -> list[int]:
        return sorted(self.shapes)

    def copy(self) -> "Track":
        return Track(self.id, self.label, {f: s.copy() for f, s in self.shapes.items()})


@dataclass
class Video:
    name: str
    width: int
    height: int
    n_frames: int
    tracks: list[Track] = field(default_factory=list)
    export_id: tuple[str, str] | None = None
    source_name: str = ""

    @property
    def source_clip(self) -> str:
        return PurePosixPath(self.source_name).stem

    def track(self, track_id: int) -> Track:
        for t in self.tracks:
            if t.id == track_id:
                return t
        raise KeyError(track_id)

    def by_frame(self) -> dict[int, list[tuple[Track, Shape]]]:
        """frame → danh sách (track, shape) có mặt ở frame đó."""
        out: dict[int, list[tuple[Track, Shape]]] = {}
        for t in self.tracks:
            for f, s in t.shapes.items():
                out.setdefault(f, []).append((t, s))
        return out

    def track_frames(self) -> int:
        """Tổng số track-frame (mỗi track × mỗi frame nó có mặt)."""
        return sum(len(t.shapes) for t in self.tracks)

    def copy(self) -> "Video":
        return Video(self.name, self.width, self.height, self.n_frames, [t.copy() for t in self.tracks],
                     self.export_id, self.source_name)


def _parse_points(text: str) -> list[Point]:
    pts: list[Point] = []
    for pair in (text or "").strip().split(";"):
        if pair.strip():
            x, y = pair.split(",")
            pts.append((float(x), float(y)))
    return pts


def _truthy(value: str | None) -> bool:
    return (value or "0").strip().lower() in {"1", "true"}


def _source_filename(value: str) -> str:
    path = value.strip().replace("\\", "/")
    if "://" not in path:
        return PurePosixPath(path).name
    try:
        filename = PurePosixPath(urlsplit(path).path).name
    except ValueError:
        return ""
    decoded = unquote(filename)
    # Không đưa ký tự điều khiển từ URL vào XML khi chạy scrub.
    if not decoded.isprintable():
        return filename
    return PurePosixPath(decoded.replace("\\", "/")).name


def _read_bytes(path: Path) -> bytes:
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as zf:
            names = [n for n in zf.namelist() if n.rsplit("/", 1)[-1] == "annotations.xml"]
            if not names:
                raise CvatFormatError(f"{path.name}: zip không có annotations.xml (hãy xuất CVAT for video 1.1)")
            return zf.read(names[0])
    return path.read_bytes()


def _int(el: ET.Element | None, default: int = 0) -> int:
    if el is None or not (el.text or "").strip():
        return default
    return int(float(el.text))


def parse_bytes(data: bytes, source: str = "<bytes>") -> Video:
    """Đọc nội dung XML CVAT for video 1.1 thành `Video`."""
    try:
        root = ET.parse(io.BytesIO(data)).getroot()
    except ET.ParseError as exc:
        raise CvatFormatError(f"{source}: XML không đọc được ({exc})") from exc
    if root.tag != "annotations":
        raise CvatFormatError(f"{source}: thẻ gốc là <{root.tag}>, cần <annotations>")
    if root.find("track") is None and root.find("image") is not None:
        raise CvatFormatError(f"{source}: đây là CVAT for images; bài này cần xuất CVAT for video 1.1")

    task = root.find("meta/task")
    if task is None:
        task = root.find("meta/job")
    width = height = n_frames = 0
    name = Path(source).stem
    export_id = None
    source_name = ""
    if task is not None:
        name = (task.findtext("name") or name).strip() or name
        identifier = (task.findtext("id") or "").strip()
        if identifier:
            export_id = (task.tag, identifier)
        source_name = _source_filename(task.findtext("source") or "")
        n_frames = _int(task.find("size"))
        width = _int(task.find("original_size/width"))
        height = _int(task.find("original_size/height"))

    tracks: list[Track] = []
    max_frame = -1
    for tr in root.findall("track"):
        try:
            track = Track(int(tr.get("id", len(tracks))), tr.get("label", ""))
        except ValueError as exc:
            raise CvatFormatError(f"{source}: id track không phải số ({exc})") from exc
        for el in tr:
            kind = SHAPE_TAGS.get(el.tag)
            if kind is None:
                continue
            try:
                frame = int(el.get("frame", 0))
                if el.tag == "box":
                    pts = [
                        (float(el.get("xtl", 0)), float(el.get("ytl", 0))),
                        (float(el.get("xbr", 0)), float(el.get("ybr", 0))),
                    ]
                else:
                    pts = _parse_points(el.get("points", ""))
            except ValueError as exc:
                raise CvatFormatError(f"{source}: track {track.id}, <{el.tag}> có số không hợp lệ ({exc})") from exc
            max_frame = max(max_frame, frame)
            if _truthy(el.get("outside")):
                continue
            attrs = {a.get("name", ""): (a.text or "").strip() for a in el.findall("attribute")}
            track.shapes[frame] = Shape(kind, pts, attrs, _truthy(el.get("occluded")), _truthy(el.get("keyframe", "1")))
        tracks.append(track)
    if n_frames <= 0:
        n_frames = max_frame + 1
    return Video(name, width, height, n_frames, tracks, export_id, source_name)


def load(path: str | Path) -> Video:
    p = Path(path)
    if not p.exists():
        raise CvatFormatError(f"không thấy file {p}")
    return parse_bytes(_read_bytes(p), p.name)


def annotator_name(path: str | Path) -> str:
    """Đọc bí danh ở cuối tên team_clip_annotator.xml."""
    return Path(path).stem.rsplit("_", 1)[-1]


def require_independent_exports(paths: list[str], videos: list[Video]) -> None:
    resolved = {Path(path).resolve() for path in paths}
    aliases = {annotator_name(path).casefold() for path in paths}
    export_ids = [video.export_id for video in videos if video.export_id is not None]
    if len(resolved) != len(paths) or len(aliases) != len(paths):
        raise CvatFormatError("tệp hoặc bí danh annotator bị trùng. Chọn mỗi bản xuất độc lập đúng một lần.")
    if len(set(export_ids)) != len(export_ids):
        raise CvatFormatError("nhiều bản xuất có cùng ID task/job CVAT. Dùng task riêng cho từng annotator và team-gold.")


def require_same_clip(paths: list[str], videos: list[Video]) -> None:
    """Kiểm danh tính clip và kích thước trước khi so nhãn theo tọa độ."""
    stems = [Path(p).stem.casefold() for p in paths]
    # N03_clip_07_an.xml: mã nhóm đứng đầu, mã annotator đứng cuối.
    clip_ids = [stem.split("_", 1)[1].rsplit("_", 1)[0] if stem.count("_") >= 2 else ""
                for stem in stems]
    task_names = [v.name.strip().casefold() for v in videos]

    named_clips = {clip for clip in clip_ids if clip}
    if len(named_clips) > 1:
        raise CvatFormatError("các file có mã clip khác nhau. Chọn các export của cùng một clip.")
    source_names = {v.source_name.casefold() for v in videos if v.source_name}
    if len(source_names) > 1:
        raise CvatFormatError("các XML có tên video nguồn khác nhau. Dùng bản xuất của cùng một video.")
    if named_clips:
        file_clip, = named_clips
        parts = file_clip.split("_")
        # Nếu mã nhóm có dấu gạch dưới, tên task giúp xác định điểm bắt đầu của mã clip.
        possible = {"_".join(parts[i:]) for i in range(len(parts))}
        for stem, task, file_has_clip, video in zip(stems, task_names, clip_ids, videos):
            prefix, _, annotator = stem.rpartition("_")
            names = {task, re.sub(r"-\d+$", "", task)}
            if file_has_clip and names.intersection((stem, prefix)):
                continue
            source_clip = video.source_clip.casefold()
            possible = {clip for clip in possible
                        if clip == source_clip or clip in names or (file_has_clip and f"{clip}_{annotator}" in names)}
        if not possible:
            raise CvatFormatError(f"tên nguồn video hoặc tên task lệch mã clip '{file_clip}' trong tên file. Kiểm trước khi đo.")
    elif len({v.source_clip.casefold() or task for v, task in zip(videos, task_names)}) != 1:
        raise CvatFormatError("tên nguồn video hoặc tên task khác nhau. Dùng tên file team_clip_annotator.xml cho cùng một clip.")

    for label, values in (
        ("chiều rộng", {v.width for v in videos if v.width}),
        ("chiều cao", {v.height for v in videos if v.height}),
        ("số frame", {v.n_frames for v in videos if v.n_frames}),
    ):
        if len(values) > 1:
            raise CvatFormatError(f"các export lệch {label}. Kiểm clip và phạm vi frame trước khi đo.")


def _fmt(v: float) -> str:
    return f"{v:.2f}"


def to_xml(video: Video) -> str:
    """Ghi `Video` thành XML CVAT for video 1.1 (mỗi frame có mặt là một keyframe)."""
    root = ET.Element("annotations")
    ET.SubElement(root, "version").text = "1.1"
    task = ET.SubElement(ET.SubElement(root, "meta"), "task")
    ET.SubElement(task, "name").text = video.name
    ET.SubElement(task, "size").text = str(video.n_frames)
    ET.SubElement(task, "mode").text = "interpolation"
    size = ET.SubElement(task, "original_size")
    ET.SubElement(size, "width").text = str(video.width)
    ET.SubElement(size, "height").text = str(video.height)

    for t in video.tracks:
        tr = ET.SubElement(root, "track", id=str(t.id), label=t.label, source="manual")
        frames = t.frames
        for k, f in enumerate(frames):
            _shape_el(tr, t.shapes[f], f, outside=False)
            # Đóng mỗi đoạn có mặt bằng một shape outside="1" ở frame kế tiếp, như CVAT xuất; nếu thiếu,
            # CVAT nội suy qua chỗ vắng và track hiện ra ở những frame không có nhãn.
            nxt = frames[k + 1] if k + 1 < len(frames) else None
            if (nxt is None or nxt > f + 1) and f + 1 < video.n_frames:
                _shape_el(tr, t.shapes[f], f + 1, outside=True)
    ET.indent(root)
    return '<?xml version="1.0" encoding="utf-8"?>\n' + ET.tostring(root, encoding="unicode") + "\n"


def _shape_el(parent: ET.Element, s: Shape, frame: int, outside: bool) -> None:
    common = {
        "frame": str(frame),
        "outside": "1" if outside else "0",
        "occluded": "1" if s.occluded else "0",
        "keyframe": "1",
        "z_order": "0",
    }
    tag = TAG_OF_KIND.get(s.kind, s.kind)
    if s.kind == "rectangle":
        (x1, y1), (x2, y2) = s.points[0], s.points[1]
        el = ET.SubElement(parent, tag, **common, xtl=_fmt(x1), ytl=_fmt(y1), xbr=_fmt(x2), ybr=_fmt(y2))
    else:
        el = ET.SubElement(parent, tag, **common, points=";".join(f"{_fmt(x)},{_fmt(y)}" for x, y in s.points))
    for k, v in s.attributes.items():
        ET.SubElement(el, "attribute", name=k).text = v


def write(video: Video, path: str | Path) -> None:
    Path(path).write_text(to_xml(video), encoding="utf-8")


def input_fingerprints(paths: Iterable[Path]) -> str:
    """Giữ mã băm nhất quán khi Git đổi LF và CRLF giữa các hệ điều hành."""
    fingerprints = sorted({
        (path.name, hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()) for path in paths
    })
    return "".join(f"- `{name}` · `{digest}`\n" for name, digest in fingerprints)


def private_metadata(root: ET.Element) -> Iterator[tuple[ET.Element, ET.Element]]:
    for source in (node for query in _METADATA_PATHS for node in root.findall(query)):
        for field_name in ("owner", "assignee", "bugtracker"):
            for field in source.findall(field_name):
                yield source, field
        for segment in source.findall("segments/segment"):
            for url in segment.findall("url"):
                yield segment, url


def source_path_fields(root: ET.Element) -> Iterator[tuple[ET.Element, str]]:
    """Các thẻ source cần rút gọn về tên tệp video."""
    for location in _METADATA_PATHS:
        for field in root.findall(f"{location}/source"):
            value = (field.text or "").strip()
            filename = _source_filename(value)
            if filename != value:
                yield field, filename


def scrub_export(path: Path) -> bool:
    """Bỏ thông tin tài khoản, link nội bộ và đường dẫn nguồn khỏi bản XML để nộp."""
    try:
        tree = ET.parse(path)
    except ET.ParseError as exc:
        raise CvatFormatError(f"{path.name}: XML không đọc được ({exc})") from exc
    root = tree.getroot()
    if root.tag != "annotations":
        raise CvatFormatError(f"{path.name}: cần XML có thẻ gốc annotations")
    fields = list(private_metadata(root))
    sources = list(source_path_fields(root))
    if not fields and not sources:
        return False
    for parent, field in fields:
        parent.remove(field)
    for field, filename in sources:
        field.text = filename
    with tempfile.TemporaryDirectory(dir=path.parent) as directory:
        clean = Path(directory) / path.name
        tree.write(clean, encoding="utf-8", xml_declaration=True)
        clean.replace(path)
    return True


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Làm sạch metadata trong bản sao XML chuẩn bị nộp.")
    parser.add_argument("command", choices=["scrub"])
    parser.add_argument("path", type=Path, help="file XML hoặc thư mục chứa bản sao nộp")
    args = parser.parse_args(argv)
    files = (sorted(p for p in args.path.rglob("*") if p.is_file() and p.suffix.casefold() == ".xml")
             if args.path.is_dir() else [args.path])
    if not files or any(p.suffix.lower() != ".xml" for p in files):
        parser.error("cần file XML đã giải nén hoặc thư mục chứa file XML")
    try:
        changed = sum(scrub_export(path) for path in files)
    except (CvatFormatError, OSError) as exc:
        print(f"[LỖI] {exc}", file=sys.stderr)
        return 2
    print(f"Đã kiểm {len(files)} XML, làm sạch metadata trong {changed} file.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
