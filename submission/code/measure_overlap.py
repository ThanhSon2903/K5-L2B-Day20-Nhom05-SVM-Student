"""Tính lại hai chỉ số F1 cho từng cặp overlap của N05.

Chạy ở thư mục gốc với: python -m submission.code.measure_overlap
Script dùng bộ ghép nhãn và taxonomy có sẵn trong svmlab.
"""

from dataclasses import replace
from itertools import combinations
from pathlib import Path

from svmlab.agreement import f1_from_totals
from svmlab.cvat_video import load, require_independent_exports, require_same_clip
from svmlab.matching import compare
from svmlab.taxonomy import LABELS


def compare_pair(first, second):
    result = compare(first, second, frames=range(first.n_frames), labels=list(LABELS))
    first_total = sum(tp + fn for tp, _, fn in result.counts.values())
    second_total = sum(tp + fp for tp, fp, _ in result.counts.values())
    joint_matches = sum(
        all(
            match.shape_a.attributes.get(field) == match.shape_b.attributes.get(field)
            and match.shape_a.attributes.get(field) in allowed
            for field, (allowed, _) in LABELS[match.label]["attributes"].items()
        )
        for match in result.matches
    )
    return (
        f1_from_totals(first_total, second_total, len(result.matches)),
        f1_from_totals(first_total, second_total, joint_matches),
    )


def main():
    export = Path(__file__).resolve().parents[1] / "cvat_export"
    names = ("LuuNam", "duc", "thuy")
    for clip in ("c01", "1260"):
        for round_name in ("v0", "v1"):
            suffix = "_v1" if round_name == "v1" else ""
            directory = export / round_name
            paths = [directory / f"N05_{clip}_{name}{suffix}.xml" for name in names]
            videos = [replace(load(path), name=clip) for path in paths]
            # Dùng cùng tên clip trong bộ kiểm tra. Tệp xuất lưu trên đĩa giữ nguyên.
            normalized_paths = [str(path.with_stem(path.stem.removesuffix(suffix))) for path in paths]
            require_independent_exports(normalized_paths, videos)
            require_same_clip(normalized_paths, videos)
            for first, second in combinations(range(len(videos)), 2):
                shape, joint = compare_pair(videos[first], videos[second])
                print(f"{clip} {round_name} {names[first]}-{names[second]} "
                      f"F1 hình {shape:.1%} · F1 hình + thuộc tính {joint:.1%}")


if __name__ == "__main__":
    main()
