"""Bộ nhãn Road v2.0 cho video: nguồn sự thật duy nhất của lớp, kiểu hình và thuộc tính.

`cvat/labels.json` (dán vào CVAT: Project → Labels → Raw) được sinh từ module này:

    python3 -m svmlab.taxonomy > cvat/labels.json

Test `tests/test_taxonomy_and_clips.py` kiểm hai bên luôn khớp.

Chỉ có phần tử đường. Không có lớp xe, người đi bộ hay người đi xe đạp.
"""
from __future__ import annotations

import json
import sys

GUIDELINE_VERSION = "Road v2.0"

# label -> kiểu CVAT, màu hiển thị, thuộc tính select {tên: (giá trị, mutable)}
LABELS: dict[str, dict] = {
    "lane": {
        "type": "polyline",
        "color": "#ffd400",
        "attributes": {
            "position": (["L1", "R1", "L2", "R2", "other"], False),
            "style": (["solid", "dashed"], False),
            "color": (["white", "yellow", "other"], False),
            "kind": (["single", "double"], False),
        },
    },
    "road_curb": {"type": "polyline", "color": "#ff7f0e", "attributes": {}},
    "stop_line": {"type": "polyline", "color": "#ffffff", "attributes": {}},
    "crosswalk": {"type": "polygon", "color": "#e377c2", "attributes": {}},
    "drivable": {
        "type": "polygon",
        "color": "#2ca02c",
        "attributes": {"area_type": (["direct", "alternative"], False)},
    },
    "road_arrow": {
        "type": "polygon",
        "color": "#17becf",
        "attributes": {
            "direction": (["straight", "left", "right", "straight_left", "straight_right", "u_turn", "other"], False),
        },
    },
    "road_text": {"type": "polygon", "color": "#bcbd22", "attributes": {}},
    "traffic_light": {
        "type": "rectangle",
        "color": "#d62728",
        "attributes": {
            # Màu đèn đổi theo thời gian nên mutable = true: đổi tại frame đèn đổi thật.
            "color": (["red", "yellow", "green", "off", "unknown"], True),
            "type": (["vehicle", "pedestrian", "beacon"], False),
        },
    },
    "traffic_sign": {
        "type": "rectangle",
        "color": "#1f77b4",
        "attributes": {
            "group": (["prohibitory", "mandatory", "warning", "information", "supplementary", "other"], False),
        },
    },
}

# Thuộc tính đo Cohen's kappa / Krippendorff α (lab Task 4).
KAPPA_ATTRIBUTES: list[tuple[str, str]] = [
    ("traffic_light", "color"),
    ("lane", "style"),
    ("lane", "color"),
    ("traffic_sign", "group"),
]

FORBIDDEN_LABELS = {"car", "motorbike", "motorcycle", "truck", "bus", "person", "pedestrian", "bicycle", "rider"}


def kind_of(label: str) -> str | None:
    """Trả về kiểu hình CVAT của một lớp, hoặc None nếu lớp không thuộc Road v2.0."""
    spec = LABELS.get(label)
    return spec["type"] if spec else None


def mutable_attributes(label: str) -> list[str]:
    """Các thuộc tính được phép đổi giữa các frame (flicker chỉ đo trên những thuộc tính này)."""
    spec = LABELS.get(label, {"attributes": {}})
    return [name for name, (_, mut) in spec["attributes"].items() if mut]


def cvat_labels() -> list[dict]:
    """Sinh danh sách nhãn theo định dạng Raw của CVAT."""
    out = []
    for name, spec in LABELS.items():
        attrs = []
        for attr, (values, mutable) in spec["attributes"].items():
            attrs.append(
                {
                    "name": attr,
                    "mutable": mutable,
                    "input_type": "select",
                    "default_value": "unknown" if "unknown" in values else values[0],
                    "values": values,
                }
            )
        out.append({"name": name, "color": spec["color"], "type": spec["type"], "attributes": attrs})
    return out


def to_json() -> str:
    return json.dumps(cvat_labels(), ensure_ascii=False, indent=2) + "\n"


if __name__ == "__main__":
    sys.stdout.write(to_json())
