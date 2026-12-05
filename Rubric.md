# Rubric Day 20 · Xưởng nhãn video Road/SVM (100 điểm)

| # | Tiêu chí | Cách đo | Điểm |
|---|---|---|---|
| 1 | Guideline v0 → v1 | v0 tối đa một trang, giải thích vì sao chọn 4–5 lớp dùng ở cả hai vòng. Mỗi thay đổi trong changelog v1 có mã CR. | 12 |
| 2 | Đo đồng thuận | Có F1, độ lệch polyline, kappa, α (CI 95%), ID switch và flicker trên cùng overlap clip ở v0 và v1. Giải thích ý nghĩa hoặc ghi lý do nếu một chỉ số chưa đo được. | 13 |
| 3 | Ca khó và đề xuất (CR) | Ít nhất 5 ca có bằng chứng và 3 CR đúng mẫu, trong đó ít nhất 1 CR được duyệt. [Cách nộp khi CR còn chờ duyệt](SUBMISSION.md#khi-cr-còn-chờ-duyệt). | 15 |
| 4 | QA và quyết định | Mẫu ≥ 60 nhãn khớp XML v1, có mẫu ở mỗi clip bắt buộc có nhãn. Dòng lỗi có mã, mức và Rule ID. Quyết định khớp số liệu và memo đầy đủ. | 15 |
| 5 | Kết quả nhãn | So với team-gold trên overlap clip (F1, kappa). Điểm F1 tăng tuyến tính từ 0 điểm ở F1 0,50 đến 15 điểm ở F1 0,85. Tỷ lệ lỗi chính ≤ 5% được 10 điểm. | 25 |
| 6 | Slide trình bày | `submission/present.pdf` có đủ 5 slide và số liệu cụ thể. | 10 |
| 7 | Exit ticket + retro | 3 câu tự chấm (7) + 3 câu retro (3). Câu 4 nếu có trong form không tính điểm. Xem [mẫu và cách thu](templates/exit_ticket_retro.md). | 10 |
| | **Tổng** | | **100** |

Xem [hồ sơ cần nộp](SUBMISSION.md#2-gói-nộp-thư-mục-submission) và [cách nộp link fork public](SUBMISSION.md#nộp-link-trên-lms).

## Trừ điểm

- −5 cho mỗi kết luận không có số liệu đi kèm (tối đa −10).
- −5 nếu nhóm thay đổi quy tắc mà không qua form.

**Làm cá nhân.** Cùng 7 tiêu chí và thang 100. Điều chỉnh: tiêu chí 3 cần ít nhất 3 ca khó và 2 CR (≥ 1 CR được duyệt). Tiêu chí 4 kiểm overlap và 3 clip riêng bắt buộc. Tiêu chí 2 và 5 tính trên overlap clip với các bạn trong nhóm đối chiếu; mỗi người nộp `gold_report.md` của mình, điểm F1 lấy theo dòng của chính người nộp.

Điểm kết quả nhãn tính theo nhóm; điểm quy trình có thể cộng/trừ cá nhân nếu coach quan sát một người không tham gia (có ghi lý do).

**Cách tính tiêu chí 5.** Nhóm nộp `submission/gold_report.md` gồm F1, kappa và điểm F1 /15 của từng bản độc lập v1 so với `team-gold` trên overlap clip. Lấy trung bình cột **Điểm F1 /15** để chấm phần F1. Nếu có kết quả “—”, Coach kiểm lại bản xuất và dữ liệu trước khi chấm. Coach dùng tỷ lệ lỗi chính từ Phiếu QC 2 hợp lệ để chấm 10 điểm còn lại. Quyết định Release, Hold hay Rework được đối chiếu ở tiêu chí 4.
