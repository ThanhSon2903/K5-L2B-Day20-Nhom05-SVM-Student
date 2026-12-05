# Kiểm track tự động: N05_c02_LuuNam.xml

15 track, 251 track-frame, 20 frame.

Đây là **ứng viên**, chưa phải lỗi: reviewer mở CVAT xác nhận từng dòng rồi mới ghi vào Phiếu QC 2.

| Mã | Mức | Số ứng viên |
|---|---|---|
| QCV-21 | chính | 8 |
| QCV-22 | chính | 1 |
| QCV-23 | nhẹ | 17 |
| QCV-24 | chính | 0 |

| Mã | Mức | Track | Lớp | Frame | Chi tiết |
|---|---|---|---|---|---|
| QCV-21 | chính | #6 | traffic_light | f13 | hộp nhảy 29 px (IoU < 0,1) từ f12 sang f13: nghi gộp hai vật thể một ID |
| QCV-21 | chính | #6 | traffic_light | f14 | hộp nhảy 29 px (IoU < 0,1) từ f13 sang f14: nghi gộp hai vật thể một ID |
| QCV-21 | chính | #14 | traffic_sign | f12 | hộp nhảy 14 px (IoU < 0,1) từ f11 sang f12: nghi gộp hai vật thể một ID |
| QCV-21 | chính | #14 | traffic_sign | f13 | hộp nhảy 19 px (IoU < 0,1) từ f12 sang f13: nghi gộp hai vật thể một ID |
| QCV-21 | chính | #14 | traffic_sign | f16 | hộp nhảy 22 px (IoU < 0,1) từ f15 sang f16: nghi gộp hai vật thể một ID |
| QCV-21 | chính | #14 | traffic_sign | f17 | hộp nhảy 22 px (IoU < 0,1) từ f16 sang f17: nghi gộp hai vật thể một ID |
| QCV-21 | chính | #14 | traffic_sign | f18 | hộp nhảy 23 px (IoU < 0,1) từ f17 sang f18: nghi gộp hai vật thể một ID |
| QCV-21 | chính | #14 | traffic_sign | f19 | hộp nhảy 26 px (IoU < 0,1) từ f18 sang f19: nghi gộp hai vật thể một ID |
| QCV-22 | chính | #7 | traffic_light | f10 | color có 2 lần nghi nhấp nháy tại f10, f11 (ngưỡng < 3 frame) |
| QCV-23 | nhẹ | #0 | drivable | f1 | polygon nhảy 62.1 px từ f0 sang f1 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f2 | polygon nhảy 59.2 px từ f1 sang f2 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f3 | polygon nhảy 128.9 px từ f2 sang f3 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f4 | polygon nhảy 54.4 px từ f3 sang f4 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f5 | polygon nhảy 70.1 px từ f4 sang f5 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f6 | polygon nhảy 36.3 px từ f5 sang f6 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f7 | polygon nhảy 24.3 px từ f6 sang f7 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f8 | polygon nhảy 32.5 px từ f7 sang f8 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f9 | polygon nhảy 82.9 px từ f8 sang f9 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f10 | polygon nhảy 45.6 px từ f9 sang f10 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f11 | polygon nhảy 20.2 px từ f10 sang f11 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f12 | polygon nhảy 19.6 px từ f11 sang f12 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f13 | polygon nhảy 49.1 px từ f12 sang f13 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f14 | polygon nhảy 28.0 px từ f13 sang f14 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f15 | polygon nhảy 81.1 px từ f14 sang f15 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f16 | polygon nhảy 12.5 px từ f15 sang f16 (ngưỡng 10 px) |
| QCV-23 | nhẹ | #0 | drivable | f19 | polygon nhảy 30.1 px từ f18 sang f19 (ngưỡng 10 px) |

## Rà hỗ trợ trên ảnh

| Hạng mục | Đối chiếu |
|---|---|
| 8 ứng viên QCV-21 | Hai ca #6 tại f13–f14 vẫn bám cùng đầu đèn trên thanh ngang khi camera tiến. Cả sáu ca #14 của biển hiệu lệnh vẫn bám biển xanh nằm ngay dưới biển cấm đi ngược chiều ở bên phải. |
| 1 ứng viên QCV-22 | #7 đỏ ở f9, `unknown` ở f10 và đỏ ở f11. Tại f10 thấy thân đèn nhưng ảnh không ghi rõ bóng nào đang sáng. |
| 17 ứng viên QCV-23 | Đều ở biên vùng `drivable` #0 do khung polygon đổi giữa hai frame. Ưu tiên reviewer xác nhận f2–f3 (128,9 px), f8–f9 (82,9 px), f14–f15 (81,1 px) và cách viền quanh xe máy bị làm mờ. |
| 0 ứng viên QCV-24 | Script chạy sau khi bổ sung metadata 1280 × 720 theo 20 ảnh đầu vào. |

Đây là rà hỗ trợ trên bản người gán đã lưu. Nhóm dùng ảnh và XML này để xác nhận lỗi thực tế nếu đưa c02 vào Phiếu QC 2.

[XML c02 đã lưu](../cvat_export/v1/N05_c02_LuuNam.xml) · [Đối chiếu pre-label](../prelabel/doi_chieu_c02.md)
