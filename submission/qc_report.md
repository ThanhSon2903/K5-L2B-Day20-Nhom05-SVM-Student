# Rà soát QC · Nhóm 05

**Phạm vi.** 60 mẫu khớp XML cuối, gồm 45 mẫu của Đức và 15 mẫu c03. Đã xem ảnh chồng nhãn của cả 60. Kết quả dưới đây là rà soát hỗ trợ từ ảnh và XML. Phiếu kiểm chéo do thành viên nhóm điền cho c03 chưa có trong hồ sơ.

| Kết quả rà | Số mẫu |
|---|---:|
| Đã rà ảnh, chưa thấy lỗi rõ | 41 |
| Đã rà ảnh, cần xác nhận | 2 |
| Đã rà ảnh, có lỗi đề xuất | 2 |
| Chờ kết quả QC chéo từ thành viên nhóm | 15 |

**Ca chắc nhất.** seg_03 track #1 tại f0 và f19 có nét R1 đi qua phần bị xe che và XML đặt occluded=0. Đề xuất QCV-24 mức chính theo R-AMB-01. Để sửa trong CVAT, cắt nét tới phần vạch nhìn được, bật occluded ở đoạn bị che, rồi kiểm các frame giữa để tránh nội suy qua thân xe.
**Ca cần xem thêm.** seg_01 track #7 tại f0 sát xe. seg_03 track #2 tại f1 đi vào vùng mờ. Chưa đủ căn cứ hình để chốt mức lỗi.
**Cảnh báo tự động.** Ba seg có 16 cảnh báo QCV-23. Trong đó 4 cảnh báo của seg_01 track #4 sinh khi đoạn vạch nhìn được giữa các frame ít chồng nhau. Không dùng cảnh báo tự động làm số lỗi đã xác nhận.

## QC dữ liệu

- QCD-25. 10/10 dòng có URL và giấy phép. Ba mốc của Đức lấy theo bảng chung và pool, xác minh ảnh xem trước quanh mốc. Frame đầu của ba đoạn còn chờ xác nhận.
- Bộ ảnh gồm 10 đoạn từ 6 video. Đề HTML yêu cầu một đoạn mỗi video. Cần ghi nhận cách Coach xử lý các đoạn cùng nguồn trước khi chốt phát hành.
- QCD-26. Đã dùng bộ ảnh trong frames_blurred để rà. Bằng chứng rà ảnh để nội bộ cho đến khi nhóm kiểm quyền riêng tư của ảnh dùng trong hồ sơ.
- QCD-27. Bộ gốc có 200 ảnh, 20 ảnh mỗi thư mục, 0 ảnh trùng SHA-256 trong cùng thư mục. Đã tạo bộ riêng 200 ảnh rộng 1280 px và quy đổi đồng bộ 7 XML `1260`. Dùng đúng bộ ảnh và hệ tọa độ khi nộp.

## Quyết định đề xuất

**⏸ Hold.** Còn thiếu kết quả kiểm chéo c03 của thành viên nhóm và xác nhận bộ nguồn. Trong 45 mẫu Đức có 2 lượt lỗi chính đề xuất (4,4% của 45 mẫu), 2 lượt còn mơ hồ. Tỷ lệ lỗi chính của toàn bộ nhóm chưa chốt.

[Phiếu rà 60 mẫu chờ xác nhận](qc/qc2_sheet_60_mau_cho_xac_nhan.csv) · [Bảng nguồn](sources.csv) · [Quy tắc nộp](../SUBMISSION.md)

## XML đầu vào

- N05_seg_01_duc.xml · SHA-256 eae9d19ccffcdd6223e4dc17bd2b2eac7ae7658d4901b9553ce94e3811648488
- N05_seg_02_duc.xml · SHA-256 04d352f04165709887b36e6fe68a2e73adb2315c6f7e58babd8020dc517bd136
- N05_seg_03_duc.xml · SHA-256 9354b296a1a4fea48f7e9c2cba408f44f7efc3abe3b8e2ab115027e6b9fabd88
- N05_c03_LuuNam.xml · SHA-256 e1d38744b93ec6f69ca28d217a2c601f740ffb4ea7ee5d24e8832ee317e68d60
