# Kiểm track tự động: N05_c03_LuuNam.xml

12 track, 175 track-frame, 20 frame.

Đây là **ứng viên**, chưa phải lỗi: reviewer mở CVAT xác nhận từng dòng rồi mới ghi vào Phiếu QC 2.

| Mã | Mức | Số ứng viên |
|---|---|---|
| QCV-21 | chính | 3 |
| QCV-22 | chính | 0 |
| QCV-23 | nhẹ | 2 |
| QCV-24 | chính | 1 |

| Mã | Mức | Track | Lớp | Frame | Chi tiết |
|---|---|---|---|---|---|
| QCV-21 | chính | #0 | traffic_sign | f12 | hộp nhảy 61 px (IoU < 0,1) từ f11 sang f12: nghi gộp hai vật thể một ID |
| QCV-21 | chính | #0 | traffic_sign | f13 | hộp nhảy 79 px (IoU < 0,1) từ f12 sang f13: nghi gộp hai vật thể một ID |
| QCV-21 | chính | #0 | traffic_sign | f14 | hộp nhảy 105 px (IoU < 0,1) từ f13 sang f14: nghi gộp hai vật thể một ID |
| QCV-23 | nhẹ | #7 | drivable | f2 | polygon nhảy 17.5 px từ f1 sang f2 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #7 | drivable | f5 | polygon nhảy 11.1 px từ f4 sang f5 (ngưỡng 10 px) |
| QCV-24 | chính | #0 | traffic_sign | f9 | track vắng f9–f10 rồi quay lại, không đánh occluded: nếu bị che thì giữ track và bật occluded |

## So với bản trước

- Job 62, task 63. CVAT ghi giờ cập nhật 13:13:46 05/12/2026 (giờ Việt Nam).
- Track 10 → 12. Lượt track-frame 135 → 175 trên 20 frame.
- Track mới: #10 lane, #11 lane. Track bỏ: 0. Track cũ đổi trong XML: 1.
- Hai track mới đều là vạch vàng liền đôi bên trái (`L1`, `solid`, `yellow`, `double`), có mặt trên 20 frame mỗi track. Track vạch #6 đổi ở f0–f4.
- Lỗi cấu trúc, thuộc tính hoặc tọa độ tìm thấy theo tiêu chí kiểm kỹ thuật: 0.
- Cảnh báo tự động 6 → 6. Danh sách cảnh báo giống lần trước theo mã, track và frame.
- Mẫu 60 lượt có cả 5 lớp và từng track mới. Phiếu trước được giữ nguyên để đối chiếu.

[Mẫu QC của bản lưu này](qc2_sheet_c03_job62_cho_xac_nhan.csv)

SHA-256 XML: `e1d38744b93ec6f69ca28d217a2c601f740ffb4ea7ee5d24e8832ee317e68d60`.
