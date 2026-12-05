# Báo cáo IAA v0 → v1 · Nhóm 05

Tính trên toàn bộ 20 frame mỗi clip, với 3 XML mỗi vòng. Chỉ số F1 hình của repo dùng IoU ≥ 0,50 cho box/polygon và lệch trung bình ≤ 20 px cho polyline.
F1 hình + thuộc tính là chỉ số bổ sung theo yêu cầu nhóm. Trong các cặp đạt ngưỡng hình, một cặp chỉ được tính khớp đầy đủ nếu mọi thuộc tính của lớp theo Road v2.0 đều hợp lệ và bằng nhau. F1 bằng 2 × số cặp khớp đầy đủ chia tổng số lượt gán của hai người.

| Clip | Cặp | F1 hình v0 → v1 | F1 hình + thuộc tính v0 → v1 |  |
|---|---|---:|---:|---:|
| c01 | Nam – Đức | 58.9% → 91.4% | 58.9% → 91.4% |   |
| c01 | Nam – Thủy | 15.7% → 89.2% | 5.9% → 89.2% |  |
| c01 | Đức – Thủy | 13.7% → 89.2% | 13.7% → 88.2% |
| 1260 | Nam – Đức | 59.2% → 91.2% | 59.2% → 91.2% |
| 1260 | Nam – Thủy | 11.3% → 89.7% | 0.0% → 89.7% |  |
| 1260 | Đức – Thủy | 26.1% → 89.7% | 0.0% → 89.7% |  |

Vòng v1 có 6/6 cặp-clip đạt mốc F1 hình + thuộc tính 85%, trong khoảng 88.2%–91.4%.
4/6 XML v1 có trường `updated` trùng v0 tương ứng. Kết quả đo áp dụng cho các XML hiện có. Cần bản xuất từ task gốc để xác nhận tính độc lập.

## Bất đồng thuộc tính cần Reviewer mở trên video

| Clip | Frame CVAT | Thuộc tính | Hai giá trị đọc từ XML |
|---|---:|---|---|
| c01 | 0 | `traffic_sign.group` | Đức `information` / Thủy `supplementary` |

## Kết quả chi tiết theo vòng

### c01 · v0 · 20 frame

- File: N05_c01_LuuNam.xml, N05_c01_duc.xml, N05_c01_thuy.xml
- Frame dùng: tất cả 20
- Ghép box/polygon khi IoU ≥ 0,50; polyline khi lệch ≤ 20 px

### LuuNam ↔ duc

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| crosswalk | polygon | 0 | 42 | 0 | 0,00 | 0,00 | 0,00 | — | — |
| drivable | polygon | 20 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |
| lane | polyline | 0 | 0 | 8 | 0,00 | 0,00 | 0,00 | — | — |
| road_curb | polyline | 37 | 5 | 2 | 0,88 | 0,95 | 0,91 | 6,6 | 0,27 |
| traffic_sign | rectangle | 1 | 8 | 16 | 0,11 | 0,06 | 0,08 | — | — |

F1 gộp (micro): **0,59**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 1 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 58 track-frame đã khớp → **0,00 / 100 track-frame**

### LuuNam ↔ thuy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| drivable | polygon | 0 | 0 | 20 | 0,00 | 0,00 | 0,00 | — | — |
| lane | polyline | 5 | 4 | 3 | 0,56 | 0,62 | 0,59 | 3,2 | 1,00 |
| road_curb | polyline | 0 | 0 | 39 | 0,00 | 0,00 | 0,00 | — | — |
| traffic_sign | rectangle | 3 | 6 | 14 | 0,33 | 0,18 | 0,23 | — | — |

F1 gộp (micro): **0,16**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 5 | 0,00 | cần sửa quy tắc (< 0,6) |
| lane.color | 5 | 0,00 | cần sửa quy tắc (< 0,6) |
| traffic_sign.group | 3 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 8 track-frame đã khớp → **0,00 / 100 track-frame**

### duc ↔ thuy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| crosswalk | polygon | 0 | 0 | 42 | 0,00 | 0,00 | 0,00 | — | — |
| drivable | polygon | 0 | 0 | 20 | 0,00 | 0,00 | 0,00 | — | — |
| lane | polyline | 0 | 9 | 0 | 0,00 | 0,00 | 0,00 | — | — |
| road_curb | polyline | 0 | 0 | 42 | 0,00 | 0,00 | 0,00 | — | — |
| traffic_sign | rectangle | 9 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |

F1 gộp (micro): **0,14**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 9 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 9 track-frame đã khớp → **0,00 / 100 track-frame**

### Krippendorff α (nominal, gộp mọi annotator)

| Thuộc tính | Số đơn vị | Số annotator | % thô | α | CI 95% (bootstrap, seed 20) | Đọc |
|---|---|---|---|---|---|---|
| traffic_light.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.style | 5 | 3 | 0,0% | -0,800 | [-0,800; -0,800] | không dùng (< 0,667) |
| lane.color | 5 | 3 | 0,0% | -0,800 | [-0,800; -0,800] | không dùng (< 0,667) |
| traffic_sign.group | 9 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |

α có thể thấp dù % thô cao khi một giá trị áp đảo (vd. phần lớn đèn đỏ).
CI bootstrap lấy mẫu lại theo track-frame trong clip này. Các frame liền nhau có thể phụ thuộc nhau.

### Flicker (thuộc tính đổi giữa frame liền kề mà không phải đổi thật)

| Annotator | Flicker | Track-frame | Track có flicker |
|---|---|---|---|
| LuuNam | 0 | 84 | — |
| duc | 0 | 113 | — |
| thuy | 0 | 18 | — |

Đổi thật được ước lượng bằng cách bỏ đoạn ngắn hơn `--min-run` frame; nếu có file `--real-changes`, dùng file đó.

### c01 · v1 · 20 frame

- File: N05_c01_LuuNam_v1.xml, N05_c01_duc_v1.xml, N05_c01_thuy_v1.xml
- Frame dùng: tất cả 20
- Ghép box/polygon khi IoU ≥ 0,50; polyline khi lệch ≤ 20 px

### LuuNam ↔ duc

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| drivable | polygon | 20 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |
| lane | polyline | 11 | 0 | 0 | 1,00 | 1,00 | 1,00 | 0,6 | 1,00 |
| road_curb | polyline | 36 | 3 | 3 | 0,92 | 0,92 | 0,92 | 0,9 | 0,94 |
| traffic_sign | rectangle | 18 | 5 | 5 | 0,78 | 0,78 | 0,78 | — | — |

F1 gộp (micro): **0,91**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 11 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 11 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 18 | 1,00 | tốt (≥ 0,8) |

ID switch: **0** trên 85 track-frame đã khớp → **0,00 / 100 track-frame**

### LuuNam ↔ thuy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| drivable | polygon | 20 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |
| lane | polyline | 11 | 0 | 0 | 1,00 | 1,00 | 1,00 | 0,4 | 1,00 |
| road_curb | polyline | 32 | 7 | 7 | 0,82 | 0,82 | 0,82 | 0,7 | 0,97 |
| traffic_sign | rectangle | 20 | 3 | 3 | 0,87 | 0,87 | 0,87 | — | — |

F1 gộp (micro): **0,89**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 11 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 11 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 20 | 1,00 | tốt (≥ 0,8) |

ID switch: **0** trên 83 track-frame đã khớp → **0,00 / 100 track-frame**

### duc ↔ thuy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| drivable | polygon | 20 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |
| lane | polyline | 11 | 0 | 0 | 1,00 | 1,00 | 1,00 | 0,6 | 1,00 |
| road_curb | polyline | 35 | 4 | 4 | 0,90 | 0,90 | 0,90 | 0,8 | 0,97 |
| traffic_sign | rectangle | 17 | 6 | 6 | 0,74 | 0,74 | 0,74 | — | — |

F1 gộp (micro): **0,89**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 11 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 11 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 17 | 0,90 | tốt (≥ 0,8) |

ID switch: **1** trên 83 track-frame đã khớp → **1,20 / 100 track-frame**

### Krippendorff α (nominal, gộp mọi annotator)

| Thuộc tính | Số đơn vị | Số annotator | % thô | α | CI 95% (bootstrap, seed 20) | Đọc |
|---|---|---|---|---|---|---|
| traffic_light.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.style | 11 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.color | 11 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| traffic_sign.group | 24 | 3 | 98,2% | 0,947 | [0,802; 1,000] | tin dùng (≥ 0,800) |

α có thể thấp dù % thô cao khi một giá trị áp đảo (vd. phần lớn đèn đỏ).
CI bootstrap lấy mẫu lại theo track-frame trong clip này. Các frame liền nhau có thể phụ thuộc nhau.

### Flicker (thuộc tính đổi giữa frame liền kề mà không phải đổi thật)

| Annotator | Flicker | Track-frame | Track có flicker |
|---|---|---|---|
| LuuNam | 0 | 93 | — |
| duc | 0 | 93 | — |
| thuy | 0 | 93 | — |

Đổi thật được ước lượng bằng cách bỏ đoạn ngắn hơn `--min-run` frame; nếu có file `--real-changes`, dùng file đó.

### 1260 · v0 · 20 frame

- File: N05_1260_LuuNam.xml, N05_1260_duc.xml, N05_1260_thuy.xml
- Frame dùng: tất cả 20
- Ghép box/polygon khi IoU ≥ 0,50; polyline khi lệch ≤ 20 px

### LuuNam ↔ duc

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| crosswalk | polygon | 0 | 20 | 0 | 0,00 | 0,00 | 0,00 | — | — |
| drivable | polygon | 17 | 3 | 3 | 0,85 | 0,85 | 0,85 | — | — |
| road_curb | polyline | 26 | 14 | 10 | 0,65 | 0,72 | 0,68 | 9,8 | 0,19 |
| traffic_sign | rectangle | 10 | 23 | 0 | 0,30 | 1,00 | 0,47 | — | — |

F1 gộp (micro): **0,59**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 10 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 53 track-frame đã khớp → **0,00 / 100 track-frame**

### LuuNam ↔ thuy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| drivable | polygon | 0 | 20 | 20 | 0,00 | 0,00 | 0,00 | — | — |
| road_curb | polyline | 0 | 0 | 36 | 0,00 | 0,00 | 0,00 | — | — |
| traffic_sign | rectangle | 6 | 14 | 4 | 0,30 | 0,60 | 0,40 | — | — |

F1 gộp (micro): **0,11**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 6 | 0,00 | cần sửa quy tắc (< 0,6) |

ID switch: **0** trên 6 track-frame đã khớp → **0,00 / 100 track-frame**

### duc ↔ thuy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| crosswalk | polygon | 0 | 0 | 20 | 0,00 | 0,00 | 0,00 | — | — |
| drivable | polygon | 0 | 20 | 20 | 0,00 | 0,00 | 0,00 | — | — |
| road_curb | polyline | 0 | 0 | 40 | 0,00 | 0,00 | 0,00 | — | — |
| traffic_sign | rectangle | 20 | 0 | 13 | 1,00 | 0,61 | 0,75 | — | — |

F1 gộp (micro): **0,26**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 20 | 0,00 | cần sửa quy tắc (< 0,6) |

ID switch: **0** trên 20 track-frame đã khớp → **0,00 / 100 track-frame**

### Krippendorff α (nominal, gộp mọi annotator)

| Thuộc tính | Số đơn vị | Số annotator | % thô | α | CI 95% (bootstrap, seed 20) | Đọc |
|---|---|---|---|---|---|---|
| traffic_light.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.style | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| traffic_sign.group | 24 | 3 | 27,8% | -0,559 | [-0,724; -0,405] | không dùng (< 0,667) |

α có thể thấp dù % thô cao khi một giá trị áp đảo (vd. phần lớn đèn đỏ).
CI bootstrap lấy mẫu lại theo track-frame trong clip này. Các frame liền nhau có thể phụ thuộc nhau.

### Flicker (thuộc tính đổi giữa frame liền kề mà không phải đổi thật)

| Annotator | Flicker | Track-frame | Track có flicker |
|---|---|---|---|
| LuuNam | 0 | 66 | — |
| duc | 0 | 113 | — |
| thuy | 0 | 40 | — |

Đổi thật được ước lượng bằng cách bỏ đoạn ngắn hơn `--min-run` frame; nếu có file `--real-changes`, dùng file đó.

### 1260 · v1 · 20 frame

- File: N05_1260_LuuNam_v1.xml, N05_1260_duc_v1.xml, N05_1260_thuy_v1.xml
- Frame dùng: tất cả 20
- Ghép box/polygon khi IoU ≥ 0,50; polyline khi lệch ≤ 20 px

### LuuNam ↔ duc

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| drivable | polygon | 20 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |
| road_curb | polyline | 32 | 5 | 5 | 0,86 | 0,86 | 0,86 | 1,9 | 0,97 |
| traffic_sign | rectangle | 10 | 1 | 1 | 0,91 | 0,91 | 0,91 | — | — |

F1 gộp (micro): **0,91**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 10 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **4** trên 62 track-frame đã khớp → **6,45 / 100 track-frame**

### LuuNam ↔ thuy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| drivable | polygon | 18 | 2 | 2 | 0,90 | 0,90 | 0,90 | — | — |
| road_curb | polyline | 32 | 5 | 5 | 0,86 | 0,86 | 0,86 | 1,1 | 1,00 |
| traffic_sign | rectangle | 11 | 0 | 0 | 1,00 | 1,00 | 1,00 | — | — |

F1 gộp (micro): **0,90**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 11 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **0** trên 61 track-frame đã khớp → **0,00 / 100 track-frame**

### duc ↔ thuy

| Lớp | Kiểu | TP | FP | FN | Precision | Recall | F1 | Lệch TB (px) | ≤ 5 px |
|---|---|---|---|---|---|---|---|---|---|
| drivable | polygon | 18 | 2 | 2 | 0,90 | 0,90 | 0,90 | — | — |
| road_curb | polyline | 33 | 4 | 4 | 0,89 | 0,89 | 0,89 | 2,0 | 0,97 |
| traffic_sign | rectangle | 10 | 1 | 1 | 0,91 | 0,91 | 0,91 | — | — |

F1 gộp (micro): **0,90**

| Thuộc tính | Số cặp | Kappa | Đọc |
|---|---|---|---|
| traffic_light.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.style | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| lane.color | 0 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |
| traffic_sign.group | 10 | — | không xác định (không có cặp hoặc mọi cặp cùng một giá trị) |

ID switch: **4** trên 61 track-frame đã khớp → **6,56 / 100 track-frame**

### Krippendorff α (nominal, gộp mọi annotator)

| Thuộc tính | Số đơn vị | Số annotator | % thô | α | CI 95% (bootstrap, seed 20) | Đọc |
|---|---|---|---|---|---|---|
| traffic_light.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.style | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| lane.color | 0 | 3 | — | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |
| traffic_sign.group | 11 | 3 | 100,0% | — | — | không xác định (thiếu dữ liệu hoặc mọi người cùng một giá trị) |

α có thể thấp dù % thô cao khi một giá trị áp đảo (vd. phần lớn đèn đỏ).
CI bootstrap lấy mẫu lại theo track-frame trong clip này. Các frame liền nhau có thể phụ thuộc nhau.

### Flicker (thuộc tính đổi giữa frame liền kề mà không phải đổi thật)

| Annotator | Flicker | Track-frame | Track có flicker |
|---|---|---|---|
| LuuNam | 0 | 68 | — |
| duc | 0 | 68 | — |
| thuy | 0 | 68 | — |

Đổi thật được ước lượng bằng cách bỏ đoạn ngắn hơn `--min-run` frame; nếu có file `--real-changes`, dùng file đó.

## SHA-256 của XML gốc

Dấu vân tay dưới đây ghi các bản nguồn. Một số bản XML trong thư mục này đã được làm sạch metadata để đưa lên Git. Các track và tọa độ được giữ theo bản nguồn.

- submission/cvat_export/v0/N05_c01_LuuNam.xml · `01e18f85850940d068e8e01ba0a29c3c5b717d75ab772a7e62a711ee9438dfaf`
- submission/cvat_export/v0/N05_c01_duc.xml · `fb493fc0ecb3468473f7ea03a5f817030d21955df5abd2ad049bb8ca2fadd5f0`
- submission/cvat_export/v0/N05_c01_thuy.xml · `8566fe70c6f48f11c81eee23d8836678e66fde0ee4f6b8f2bf19d1e11961d809`
- submission/cvat_export/v1/N05_c01_LuuNam_v1.xml · `01d3b21945780cbb99e75e836ddd91d535c02f7ab03f38c87a4bab62c845f309`
- submission/cvat_export/v1/N05_c01_duc_v1.xml · `78072b017f4302eddb43e5e494958e35f43acf6e0c25a2db1d3296d0cedae05b`
- submission/cvat_export/v1/N05_c01_thuy_v1.xml · `eb228537a601f0bbb43e828f656fff22f928730e4adcfb144bfe99b760a1ba98`
- submission/cvat_export/v0/N05_1260_LuuNam.xml · `80011bc945921bc54bafa1bdb16ec86978671fe8e26391bf0cec15d15af19e05`
- submission/cvat_export/v0/N05_1260_duc.xml · `7977a45ee88330869197b4d0496e5b629a5adaedf679196eac39a565a49a7dde`
- submission/cvat_export/v0/N05_1260_thuy.xml · `a566e8ac59d221b1454efcd11226fdc190f0e66d950e6d2749073d9b2926ffba`
- submission/cvat_export/v1/N05_1260_LuuNam_v1.xml · `a230e120f083c50ecfbee4027f05b77679286d12b59983c31eeeef23131a570d`
- submission/cvat_export/v1/N05_1260_duc_v1.xml · `7cf349ffa512de01b950464d4321335cfe0c3dc73e86a203ed2cbcaa4e6838c0`
- submission/cvat_export/v1/N05_1260_thuy_v1.xml · `9e7df6cde6b1f5a72407a77403f3102881f80896581efd9863f4ffc8e15fee90`
