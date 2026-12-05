# Hồ sơ Day 20 · Nhóm N05

Phạm vi hiện tại là đề HTML, 2 overlap `c01` và `1260`, mỗi clip 20 frame.

| Hạng mục | Hồ sơ trên máy | Việc còn lại |
|---|---|---|
| Dữ liệu | [10 dòng nguồn](sources.csv), [metadata 10 clip](clip_metadata.csv). Contact sheet và bộ ảnh 1280 px lưu ở gói duyệt nội bộ. | Xác nhận ba mốc cắt của Đức, quy định một đoạn mỗi video với Coach và riêng tư của ảnh được chia sẻ. 10 đoạn hiện lấy từ 6 video. |
| Gán nhãn | 6 XML v0 và 13 XML v1. Có 2 team-gold và 5 XML clip riêng, gồm [c02 đã sửa trên Job 55](cvat_export/v1/N05_c02_LuuNam.xml). | Thu XML `450`, `1037`, `1379` nếu các clip này nằm trong bộ Coach chấp nhận. Xác nhận nguồn xuất độc lập của v1 overlap. |
| Đo lường | [IAA v0 → v1](iaa_report.md), [so với team-gold](gold_report.md), [báo cáo pre-label](prelabel_report.md), [đối chiếu c02](prelabel/doi_chieu_c02.md), [lệnh chạy lại](code/README.md) | Dùng cùng hệ tọa độ giữa ảnh, XML và báo cáo. Bảng so gốc và bản 1280 px của `1260` nằm trong thư mục bộ ảnh chuẩn hóa. |
| Quy tắc | `guideline_v0.pdf` 1 trang, `guideline_v1.pdf`, [changelog](changelog.md), [6 ca khó](edge_cases.csv), [3 CR ở trạng thái chưa gửi](cr_form.csv) | Nhóm bổ sung 3 mã/biên nhận form đã gửi và phản hồi thật nếu có, đồng thời hoàn tất phân loại ca còn mở. |
| QC và quyết định | [Rà 60 mẫu](qc_report.md), [memo 5 dòng](decision.md) | Chờ kết luận kiểm chéo 15 mẫu c03, chốt hai lỗi đề xuất ở `seg_03` và xác nhận nguồn. Khi nhóm có kết luận từng mẫu, dùng các cột theo mẫu để lưu `qc2_sheet.csv`. |
| Trình bày | `present.pdf` đủ 5 slide theo đề | Cập nhật slide 5 nếu kết luận QC thay đổi. Mỗi người tự điền exit ticket và retro theo form lớp. |

Ảnh rà nhãn và contact sheet dành cho kiểm tra nội bộ cho đến khi nhóm xác minh quyền riêng tư của ảnh được đưa ra ngoài nhóm. Bộ số liệu hiện tại dùng cho báo cáo tiến độ và có các điểm chờ xác nhận nêu trên.
