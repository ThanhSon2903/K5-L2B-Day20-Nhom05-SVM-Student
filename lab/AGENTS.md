# Lab Day 20 — tóm tắt nhiệm vụ (bản cho học viên)

Buổi 240′, 14:00–18:00. Nhóm 4–5 người, hoặc cá nhân (`--solo`: 1 overlap + 3 clip riêng, ghép nhóm đối chiếu 2–3 người để đo IAA/gold). Mỗi nhóm: 1 overlap clip + 6 clip riêng (10 s, 5 fps, gán mọi frame).
Tải pool và danh sách `pool.txt` trước buổi. Đầu buổi Coach đọc mã phiên, nhóm làm theo [hướng dẫn phân clip](../README.md#đầu-buổi-phân-clip-theo-session-code) để tạo `submission/session.md`.
Lab không dạy lại taxonomy hay QCVN 41; trọng tâm là quy trình nhóm: thống nhất quy tắc, đo đồng thuận,
đổi quy tắc có kiểm soát, bàn giao bằng số liệu.

Quy tắc buổi: (1) mọi quyết định về quy tắc phải ghi lại; (2) không sửa guideline miệng, mọi thay đổi đi qua form; (3) mọi chỉ số phải có số liệu, không "khoảng".

## Vai (round 1, đổi ở Task 6)

| Vai | Việc chính |
|---|---|
| Annotator ×2–3 | Review pre-label trên clip riêng và gán overlap clip độc lập. Trao đổi về overlap clip từ Task 5. |
| Reviewer / QA | Kiểm chéo clip của người khác, phân xử bất đồng trên overlap clip để tạo team-gold, rồi kiểm mẫu. |
| Guideline owner (+ Data lead nếu nhóm 4 người) | Giữ guideline v0/v1, changelog; gửi form đề xuất; quản lý tệp, tên clip |

## Nhiệm vụ

| Task | Thời gian | Việc | Đầu ra | Script hỗ trợ |
|---|---|---|---|---|
| 1 Guideline v0 | 20′ | Chọn 4–5 lớp để gán trong cả hai vòng và giải thích lý do; viết 5 quy tắc có Rule ID; gán thử 3 frame | guideline v0, edge-case log ≥ 3 dòng | `templates/guideline_v0.md` |
| 2 Pre-label | 20′ | Dùng nguồn Coach cấp cho một clip riêng được phân. Kiểm tối đa 10 track, rồi đo accept / edit / delete và ghi track missed quan sát được. | prelabel_report.md và hai XML | `svmlab.prelabel_acceptance` |
| 3 Round 1 | 35′ | Gán độc lập overlap clip rồi clip riêng. Giữ ID và đổi màu đèn đúng frame. | Xuất các bản độc lập của overlap clip vào `cvat_export/v0/`. Giữ phần gán clip riêng để làm tiếp vòng 2. | `svmlab.check_tracks` |
| 4 IAA v0 | 20′ | Đo F1, độ lệch polyline, kappa, α, ID switch, flicker. Mở CVAT và chọn 3 bất đồng để phân tích. | Báo cáo v0 dùng trong buổi | `svmlab.iaa_video` |
| 5 Triage + guideline | 20′ | Phân loại A/B/C; ghi ≥ 5 ca; gửi ≥ 3 đề xuất bằng form Coach cung cấp, có ≥ 1 được duyệt; lưu v1 và changelog | edge_cases.csv, CR, changelog | [Cách lưu mã đề xuất](../SUBMISSION.md#2-gói-nộp-thư-mục-submission) |
| 6 Round 2 + QA | 25′ | Giữ cùng annotator trên overlap clip đến khi xuất v1 và đo IAA. Sau đó đổi vai kiểm chéo, phân xử team-gold và kiểm ≥ 60 nhãn. | `cvat_export/v1/`, Phiếu QC 2, `gold_report.md`, memo | `svmlab.gold_compare` |
| 7 Present | 10′ + 45′ | Khuôn 5 slide; suất 4′ + 1′ hỏi đáp, xung phong | present.pdf | — |

Triage (Task 5): (A) một người sai · (B) quy tắc mơ hồ · (C) khung hình quá khó nên "không gán" cũng đúng. Chỉ B và C dẫn đến đổi guideline.

Khuôn quy tắc: `[R-<NHÓM>-<số>] Khi <kịch bản>, thì <lớp | thuộc tính | hình học> phải <hành vi>, đạt <tiêu chí đo được>.`

Khuôn 5 slide: (1) clip và pre-label, tỉ lệ accept/edit/delete; (2) quy trình và phân vai; (3) đồng thuận v0 → v1; (4) 2 edge case + form và kết quả duyệt; (5) quyết định + 1 bài học.

### Task 5 · Gửi và duyệt đề xuất

1. Đầu Task 5, guideline owner gửi ít nhất ba đề xuất theo kênh Coach công bố. Mỗi đề xuất có mã CR, Rule ID, clip/frame, quy tắc hiện tại và câu chữ đề nghị.
2. Coach hoặc người được Coach chỉ định duyệt. Trước khi bắt đầu vòng 2, guideline owner kiểm tra phản hồi và ghi trạng thái từng CR là `đã duyệt`, `chờ duyệt` hoặc `từ chối`, kèm người duyệt hoặc nơi đối chiếu phản hồi nếu có.
3. Chỉ áp dụng CR đã duyệt và ghi thay đổi vào changelog. Nếu chưa có phản hồi, tiếp tục gán theo quy tắc v0 tương ứng và giữ CR ở trạng thái `chờ duyệt`. Nếu vẫn còn bất đồng trên *nhãn đã lấy mẫu QC* vì quy tắc này, đánh dấu `ambiguous_pending=yes` ở dòng nhãn đó. Nộp hồ sơ đúng hạn với trạng thái thực tế. Tiêu chí 3 yêu cầu ít nhất một CR **đã duyệt** theo rubric.

### Task 2 · Review pre-label trong CVAT

1. Chọn một clip riêng đã được phân và có nguồn pre-label. Nhận XML từ Coach, hoặc chạy model Coach chỉ định nếu instance CVAT của lớp có model đã ánh xạ sang Road v2.0. [Đặt tên task theo README](../README.md#nhãn-cvat) để script nhận diện đúng mã clip. Khi tải video lên để review, giữ cùng tên tệp video với bản pre-label. Nếu chưa có nguồn phù hợp, báo Coach trước khi review.
2. Giữ bản XML gốc. Nạp nhãn vào task của clip, mở danh sách track và review tối đa 10 track đầu theo thứ tự ID. Đối với mỗi track, giữ nguyên (accept), sửa (edit) hoặc xóa (delete). Nếu thấy đối tượng bị bỏ sót ở phần đã xem, thêm track đó (missed). Giữ nguyên các track chưa review. Script ghép track cùng lớp trước. Track đổi lớp được tính là edit khi vị trí và các frame khớp rõ giữa hai bản. Nếu đổi cả lớp lẫn hình học nhiều, xem lại dòng delete và missed trước khi giải thích.
3. Xuất XML đã sửa. Lấy ID đã review từ **XML gốc** rồi chạy script theo ví dụ dưới. Sửa tên file, nguồn model và dãy ID theo bài nhóm. Nếu đã review toàn bộ track, bỏ tùy chọn `--reviewed-ids`.

```bash
python3 -m svmlab.prelabel_acceptance --prelabel submission/prelabel/N03_clip_07_model.xml --corrected submission/prelabel/N03_clip_07_review.xml --model "Nguồn Coach cấp" --reviewed-ids "0,1,2" --out submission/prelabel_report.md
```

Trên Windows dùng `py` thay `python3`. Tỷ lệ accept/edit/delete tính trên các ID đã review. Missed là số track nhóm bổ sung trong phạm vi đã xem. Chọn tối đa ba ví dụ có clip/frame để giải thích.

### Task 4 và Task 6 · Lưu kết quả đo hai vòng

Chạy `iaa_video` trên các file độc lập của overlap clip ở `cvat_export/v0/` và lưu báo cáo v0. Để tìm ba ca bất đồng, chọn lớp hoặc thuộc tính đáng xem trong bảng IAA rồi mở hai bản gán ở cùng frame trên CVAT. Ghi clip, frame, điều mỗi người gán và khác biệt thấy được. Nếu tìm được ít hơn ba ca, ghi số ca thực tế.

Vòng 2 giữ cùng người gán overlap clip và cùng bí danh để so được với v0. Xuất bản v1 của từng người trước khi đổi người phụ trách kiểm chéo và phân xử. Khi nộp, dùng [lệnh IAA hai vòng](../SUBMISSION.md#3-kiểm-trước-khi-nộp) để tạo `submission/iaa_report.md`, rồi ghi cách nhóm xử lý các bất đồng trong mục **Phân tích bất đồng**.

### Task 6 · Tạo team-gold

1. Sau khi lưu các bản v1 độc lập, Reviewer tạo **task mới** trong cùng project, dùng đúng overlap clip và toàn bộ 50 frame.
2. Trong task mới, chọn **Actions → Upload annotations**, định dạng **CVAT for video 1.1**, rồi nhập một XML v1 làm bản khởi đầu. [Hướng dẫn nhập nhãn của CVAT](https://docs.cvat.ai/docs/dataset_management/import-datasets/#uploading-annotations-to-a-task)
3. Mở các bản v1 độc lập ở cùng frame. Reviewer đối chiếu theo rule đang áp dụng, sửa bản khởi đầu và ghi các bất đồng quan trọng vào `edge_cases.csv`, kèm clip/frame, Rule ID và lý do chọn nhãn cuối. Giữ nguyên các task v1 độc lập để chấm IAA và F1.
4. Lưu task phân xử rồi export thành `team_clip_team-gold.xml` trong `submission/cvat_export/v1/`. Dùng XML này làm nguồn QC cho overlap clip. Dùng `gold_compare --gold` để so từng XML v1 độc lập với team-gold và lưu `submission/gold_report.md`. [Lệnh và cách nộp](../SUBMISSION.md#3-kiểm-trước-khi-nộp) · [Rubric](../Rubric.md)

### Sau Task 7

Điền exit ticket và retro ở [nơi Coach quy định](../SUBMISSION.md#2-gói-nộp-thư-mục-submission), rồi kiểm đủ các tệp trước khi nộp.

Stretch (không tính điểm): IDF1 và HOTA bằng TrackEval trên traffic_light và traffic_sign (A làm GT, B làm tracker, đổi vai rồi lấy trung bình). Không áp dụng cho polyline.
