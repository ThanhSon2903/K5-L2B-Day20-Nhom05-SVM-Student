# Báo cáo pre-label

- Model: SAM 3 Video (facebook/sam3), prompt traffic sign
- Pre-label: N05_c03_model.xml (11 track)
- Đã sửa: N05_c03_review.xml (6 track)
- Đã review: 10/11 track pre-label

| Accept | Edit | Delete | Missed |
|---|---|---|---|
| 0 (0%) | 5 (50%) | 5 (50%) | 0 |

Tỉ lệ accept / edit / delete tính trên số track pre-label đã review.
Missed là số track chỉ có trong bản đã sửa. Số này phản ánh các track bỏ sót mà nhóm đã bổ sung.

Phép đo này dùng XML pre-label và XML rà biển báo ban đầu trong `prelabel/`. Bản `cvat_export/v1/N05_c03_LuuNam.xml` có thêm các lớp đường đã gán ở các bước sau.

## Model bỏ sót (dài nhất trước, chọn tối đa 3 điểm cho báo cáo)

Không có.

## Chi tiết theo track

| Trạng thái | Track model | Track đã sửa | Lớp | Lý do sửa |
|---|---|---|---|---|
| edit | 1 | 0 | traffic_sign | vòng đời, hình, thuộc tính |
| edit | 2 | 1 | traffic_sign | vòng đời, thuộc tính |
| edit | 7 | 2 | traffic_sign | hình, thuộc tính |
| edit | 8 | 3 | traffic_sign | hình |
| edit | 10 | 4 | traffic_sign | thuộc tính |
| delete | 3 | — | traffic_sign | — |
| delete | 4 | — | traffic_sign | — |
| delete | 5 | — | traffic_sign | — |
| delete | 9 | — | traffic_sign | — |
| delete | 11 | — | traffic_sign | — |

## Đối chiếu bổ sung cho clip riêng c02

Bản trước và sau chỉnh ở Job 55 cho kết quả 6/10 giữ, 4/10 sửa, 0/10 xóa và 2 track mới. Xem [đối chiếu c02](prelabel/doi_chieu_c02.md).
