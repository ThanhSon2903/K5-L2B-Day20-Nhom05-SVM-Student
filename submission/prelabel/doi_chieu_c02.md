# Đối chiếu pre-label c02 · Job 55

- Model: Pre-label hỗ trợ bằng Codex, dựa trên ảnh c02
- Pre-label: N05_c02_prelabel.xml (13 track)
- Đã sửa: N05_c02_LuuNam.xml (15 track)
- Mẫu đối chiếu: 10/13 track pre-label

| Accept | Edit | Delete | Missed |
|---|---|---|---|
| 6 (60%) | 4 (40%) | 0 (0%) | 2 |

Tỉ lệ accept / edit / delete tính trên 10 track thuộc mẫu đối chiếu.
Missed là số track chỉ có trong bản đã sửa. Số này phản ánh các track bỏ sót mà nhóm đã bổ sung.

## Model bỏ sót (dài nhất trước, chọn tối đa 3 điểm cho báo cáo)

| Track | Lớp | Frame | Số frame |
|---|---|---|---|
| #14 | traffic_sign | f2–f19 | 18 |
| #13 | lane | f0–f4 | 5 |

## Chi tiết theo track

| Trạng thái | Track model | Track đã sửa | Lớp | Lý do sửa |
|---|---|---|---|---|
| edit | 0 | 0 | drivable | hình, occluded |
| edit | 1 | 1 | lane | hình |
| edit | 2 | 2 | road_curb | occluded |
| edit | 3 | 3 | road_curb | vòng đời, hình, occluded |
| accept | 4 | 4 | traffic_light | — |
| accept | 5 | 5 | traffic_light | — |
| accept | 6 | 6 | traffic_light | — |
| accept | 7 | 7 | traffic_light | — |
| accept | 8 | 8 | traffic_sign | — |
| accept | 9 | 9 | traffic_sign | — |

## Phạm vi đối chiếu

Mốc trước sửa là [XML thực tế đã nhập vào Job 55](N05_c02_prelabel.xml). Mốc sau sửa là [XML người gán đã lưu](../cvat_export/v1/N05_c02_LuuNam.xml). Script dùng 10 track đầu theo ID 0–9 làm mẫu đối chiếu. Số `accept` cho biết các track đạt tiêu chí khớp của script sau khi đối chiếu hai bản.

Hai track mới từ bản xuất là #13, vạch trắng bên phải ở f0–f4, và #14, biển xanh hiệu lệnh dưới biển cấm đi ngược chiều phía phải ở f2–f19. Đây là số đo bổ sung của clip riêng c02. Bài đánh giá SAM 3 của nhóm dùng c03.
