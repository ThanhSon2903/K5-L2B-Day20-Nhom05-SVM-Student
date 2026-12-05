# So v1 với team-gold · N05

Đo trên 20 frame của từng clip. Nam là nguồn nhãn team-gold nhóm đã chọn, nên kết quả của Nam thể hiện bản khớp với nguồn dùng để tạo gold. Bảng dưới đây dùng các XML hiện có, tính độc lập của v1 vẫn cần xác nhận từ bản xuất gốc.

| Overlap | Người gán | F1 hình | F1 hình + thuộc tính |  |
|---|---|---:|---:|---:|
| c01 | Nam | 100.0% | 100.0% |  |
| c01 | Đức | 91.4% | 91.4% |  |
| c01 | Thủy | 89.2% | 89.2% |
| 1260 | Nam | 100.0% | 100.0% |
| 1260 | Đức | 91.2% | 91.2% |
| 1260 | Thủy | 89.7% | 89.7% |

## Cohen κ theo thuộc tính

| Overlap | Người gán | Thuộc tính | Cặp khớp hình | Cohen κ |
|---|---|---|---:|---:|
| c01 | Nam | traffic_light.color | 0 | — |
| c01 | Nam | lane.style | 11 | — |
| c01 | Nam | lane.color | 11 | — |
| c01 | Nam | traffic_sign.group | 23 | 1.000 |
| c01 | Đức | traffic_light.color | 0 | — |
| c01 | Đức | lane.style | 11 | — |
| c01 | Đức | lane.color | 11 | — |
| c01 | Đức | traffic_sign.group | 18 | 1.000 |
| c01 | Thủy | traffic_light.color | 0 | — |
| c01 | Thủy | lane.style | 11 | — |
| c01 | Thủy | lane.color | 11 | — |
| c01 | Thủy | traffic_sign.group | 20 | 1.000 |
| 1260 | Nam | traffic_light.color | 0 | — |
| 1260 | Nam | lane.style | 0 | — |
| 1260 | Nam | lane.color | 0 | — |
| 1260 | Nam | traffic_sign.group | 11 | — |
| 1260 | Đức | traffic_light.color | 0 | — |
| 1260 | Đức | lane.style | 0 | — |
| 1260 | Đức | lane.color | 0 | — |
| 1260 | Đức | traffic_sign.group | 10 | — |
| 1260 | Thủy | traffic_light.color | 0 | — |
| 1260 | Thủy | lane.style | 0 | — |
| 1260 | Thủy | lane.color | 0 | — |
| 1260 | Thủy | traffic_sign.group | 11 | — |

Dấu — xuất hiện khi chưa có cặp hoặc khi giá trị không biến thiên đủ để tính κ.
