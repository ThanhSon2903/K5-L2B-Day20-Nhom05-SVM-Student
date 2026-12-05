# Nộp bài Day 20

Nộp trước **23:59 giờ Việt Nam (ICT) cùng ngày lab**, trừ khi Coach thông báo khác.

## 1. Fork repo nhóm hoặc cá nhân

Mỗi nhóm nộp **một fork Public** của repo đề, tên theo mẫu `K5-<Level>-DAY20-TenNhom-SVM`. Nhóm trưởng tạo fork theo [Bước 0 trong README](README.md#bước-0-fork-và-chạy-setup) và cấp quyền ghi cho thành viên cần push.

Làm cá nhân thì nộp fork của riêng bạn, tên `K5-<Level>-DAY20-<MaCaNhan>-SVM`, và thêm `--solo` vào các lệnh `svmlab.session` ở mục 3. Xem [hình thức làm cá nhân](README.md#làm-nhóm-hay-cá-nhân).

## 2. Gói nộp: thư mục `submission/`

Điền [TEAM.md](TEAM.md) ở thư mục gốc bằng tên tài khoản GitHub và phần việc của từng thành viên. Làm cá nhân thì ghi tên bạn và các bạn trong nhóm đối chiếu. Nếu lớp yêu cầu MSSV, gửi qua kênh riêng của lớp. Đặt các tệp bên dưới trong `submission/`.

| Tệp | Cần có |
|---|---|
| `session.md` | Bảng phân clip và mã băm do lệnh `session assign` tạo đầu buổi. Giữ nguyên tệp được tạo. |
| `guideline_v0.pdf`, `guideline_v1.pdf` | Guideline có Rule ID. Viết v0 tối đa một trang theo [mẫu v0](templates/guideline_v0.md), rồi lưu v0 và v1 thành hai PDF riêng. |
| `changelog.md` | Các thay đổi đã duyệt từ v0 sang v1, mỗi dòng có CR ID. Nếu chưa áp dụng CR nào, ghi `Chưa áp dụng thay đổi`. Dùng [mẫu changelog](templates/changelog.md). |
| `cvat_export/v0/` | Bản xuất độc lập của từng annotator trên overlap clip, trước khi trao đổi ở Task 5. |
| `cvat_export/v1/` | Một XML cuối cho mỗi clip riêng, từng bản độc lập trên overlap clip và bản `team-gold` đã phân xử. Xuất đủ 50 frame trên mỗi clip. Clip stretch được phân là tùy chọn. |
| `iaa_report.md` | Báo cáo hai vòng tạo bằng lệnh `iaa_video … --v1 …` bên dưới. Ghi tối đa ba bất đồng kèm clip/frame vào mục **Phân tích bất đồng**. Nếu thấy ít hơn ba ca, ghi số ca thực tế. |
| `prelabel_report.md`, `prelabel/` | Ghi nguồn pre-label, ID track đã review, tỷ lệ accept/edit/delete và số track missed. Chọn tối đa 3 ví dụ missed để giải thích. Lưu XML gốc và XML đã sửa trong `prelabel/`. |
| `edge_cases.csv` | Ít nhất 5 ca (làm cá nhân: 3 ca) có clip, frame và Rule ID. Dùng [mẫu edge case](templates/edge_cases.csv). |
| `cr_ids.txt` hoặc `cr_form.csv` | Ít nhất 3 đề xuất (CR), có trạng thái và bằng chứng phản hồi nếu có. Với tệp TXT, ghi một đề xuất mỗi dòng theo mẫu `CR ID - trạng thái - người duyệt hoặc nơi xem phản hồi`. Nếu Coach thu qua CSV, dùng [mẫu CR](templates/cr_form.csv). Xem [cách duyệt đề xuất](lab/AGENTS.md#task-5--gửi-và-duyệt-đề-xuất). |
| `qc2_sheet.csv` | Ít nhất 60 nhãn hợp lệ trên 7 clip bắt buộc. Mỗi clip có nhãn cần có mẫu. Dòng lỗi phải có mã, mức độ và Rule ID. Dùng [Phiếu QC 2](templates/qc2_sheet.csv). |
| `decision.md` | [Memo 5 dòng](templates/decision.md). Dòng `Quyết định:` ghi đúng một kết luận Release, Hold hoặc Rework khớp báo cáo Gold. Ghi thêm lý do và số liệu QC. |
| `gold_report.md` | Báo cáo do người phụ trách QA tạo bằng `gold_compare --gold`. Có F1, kappa và điểm F1 /15 của từng annotator v1 trên overlap clip. |
| `clip_metadata.csv` | Nguồn, giấy phép và cách xử lý dữ liệu nhạy cảm của clip. Dùng [mẫu metadata](templates/clip_metadata.csv). |
| `exit_ticket_retro.md` | Ba câu tự chấm và ba câu retro. Dùng [mẫu exit ticket và retro](templates/exit_ticket_retro.md) nếu Coach thu trong repo. Nếu lớp dùng form, điền form theo thông báo của Coach. |
| `present.pdf` | Năm slide theo [khuôn trình bày](lab/AGENTS.md#nhiệm-vụ). |

**Lưu export CVAT.** Dùng cùng bí danh cho một người ở v0 và v1, ví dụ `N03_clip_07_an.xml` đặt trong hai thư mục khác nhau. Tạo task riêng cho bản phân xử và đặt bí danh `team-gold`, ví dụ `N03_clip_07_team-gold.xml`. Xuất từ **Actions → Export task dataset**, chọn **CVAT for video 1.1** và để **Save images** tắt. Giải nén và chỉ chép XML đã đổi tên vào bài nộp. Chạy lệnh làm sạch metadata ở mục 3 trên các bản sao đó. Lưu v0 trước khi sửa nhãn, rồi xuất bản độc lập v1 trước khi phân xử.

**Điền Phiếu QC 2.** Với mỗi clip, lấy bản cuối làm nguồn kiểm. Trên overlap clip, dùng bản `team-gold`. Mỗi nhãn được xác định bằng bộ `clip,frame,track_id`. Nếu một nhãn có nhiều lỗi, dùng cùng `label_id` và bộ giá trị đó trên từng dòng lỗi. Nhãn đạt để trống cả `qc_code` lẫn `severity`. Khi có lỗi, điền cả hai cột và Rule ID liên quan. Ở cột `ambiguous_pending`, ghi `yes` cho nhãn đang kiểm nếu còn bất đồng vì quy tắc chờ duyệt. Các nhãn khác ghi `no` hoặc để trống.

Chỉ lấy mẫu từ overlap clip và các clip riêng bắt buộc trong `session.md` (nhóm: 6, cá nhân: 3). Mỗi clip có nhãn trong XML v1 cần ít nhất một nhãn được kiểm. Có thể chọn 8 nhãn mỗi clip ở các đoạn đầu, giữa và cuối, rồi thêm 4 nhãn để đủ 60. Nếu clip có ít nhãn, lấy mẫu trên số hiện có và bù từ clip bắt buộc khác. Khi báo cáo ghi 0 nhãn đã kiểm và 0 nhãn trong XML, Reviewer mở lại clip trong CVAT để xác nhận thật sự không có nhãn. Clip stretch có thể nộp để luyện thêm và nằm ngoài mẫu chấm.

Mã `QCV-21`, `QCV-22`, `QCV-24` có mức `chính`. Mã `QCV-23` có mức `nhẹ`. Nếu dùng `QC1-01`–`QC1-12` hoặc `QC2-13`–`QC2-20`, tra mức theo quy ước Day 11 do Coach cung cấp.

### Khi CR còn chờ duyệt

Nộp đúng hạn và ghi trạng thái thực tế, ví dụ `CR-03 - chờ duyệt - đã gửi trên form lớp`. Nếu chưa CR nào được duyệt, dùng nội dung v0 cho `guideline_v1.pdf` và ghi `Chưa áp dụng thay đổi` trong changelog. [Tiêu chí 3 trong rubric](Rubric.md) chấm số CR đã gửi và đã duyệt.

## 3. Kiểm trước khi nộp

Thay `N03`, `clip_07` và các bí danh trong ví dụ bằng tên thật trên overlap clip. Nếu có ba annotator, thêm XML độc lập thứ ba cho từng vòng trong lệnh IAA và cho vòng v1 trong lệnh `gold_compare`. Chạy `check_tracks` cho từng bản v1 và mở CVAT kiểm các ứng viên trước khi ghi lỗi vào phiếu.

Chạy `scrub` trên bản sao XML nộp bài. Lệnh bỏ thông tin chủ task, người được giao và link công việc, đồng thời chỉ giữ tên tệp video trong thẻ `<source>`. Giữ bản xuất gốc ở máy.

### Tạo báo cáo từ XML và Phiếu QC 2

**macOS / Linux**

```bash
python3 scripts/selftest.py
python3 -m svmlab.cvat_video scrub submission
python3 -m svmlab.check_tracks submission/cvat_export/v1/N03_clip_07_an.xml
python3 -m svmlab.iaa_video submission/cvat_export/v0/N03_clip_07_an.xml submission/cvat_export/v0/N03_clip_07_binh.xml --v1 submission/cvat_export/v1/N03_clip_07_an.xml submission/cvat_export/v1/N03_clip_07_binh.xml --out submission/iaa_report.md
python3 -m svmlab.gold_compare --gold submission/cvat_export/v1/N03_clip_07_team-gold.xml submission/cvat_export/v1/N03_clip_07_an.xml submission/cvat_export/v1/N03_clip_07_binh.xml --qc submission/qc2_sheet.csv --qc-exports submission/cvat_export/v1 --team N03 --session-report submission/session.md --out submission/gold_report.md
```

**Windows (PowerShell)**

```powershell
py scripts/selftest.py
py -m svmlab.cvat_video scrub submission
py -m svmlab.check_tracks submission/cvat_export/v1/N03_clip_07_an.xml
py -m svmlab.iaa_video submission/cvat_export/v0/N03_clip_07_an.xml submission/cvat_export/v0/N03_clip_07_binh.xml --v1 submission/cvat_export/v1/N03_clip_07_an.xml submission/cvat_export/v1/N03_clip_07_binh.xml --out submission/iaa_report.md
py -m svmlab.gold_compare --gold submission/cvat_export/v1/N03_clip_07_team-gold.xml submission/cvat_export/v1/N03_clip_07_an.xml submission/cvat_export/v1/N03_clip_07_binh.xml --qc submission/qc2_sheet.csv --qc-exports submission/cvat_export/v1 --team N03 --session-report submission/session.md --out submission/gold_report.md
```

### Điền phần phân tích và memo

1. Điền **Phân tích bất đồng** trong `iaa_report.md`. Nếu xuất lại hoặc làm sạch XML v0/v1, chạy lại IAA. Script giữ phần phân tích. Với báo cáo từng ghép thủ công, lưu tệp cũ dưới tên khác rồi chép phần phân tích sang báo cáo mới.
2. Mở `gold_report.md`, sửa dòng QC lỗi hoặc lấy thêm mẫu ở clip còn thiếu. Chạy lại `gold_compare` sau khi sửa phiếu hoặc xuất lại XML v1. Điền `decision.md` theo báo cáo mới nhất, gồm kết luận và số liệu làm căn cứ.

### Kiểm hồ sơ hoàn chỉnh

Chạy lệnh sau khi đã điền phần phân tích, memo và chuẩn bị đủ tệp ở mục 2. Dùng mã phiên đã nhập khi phân clip.

**macOS / Linux**

```bash
printf 'Mã phiên: '
read -r session_code
python3 -m svmlab.session verify --team N03 --code "$session_code" --pool data/pool.txt --submission submission
```

**Windows (PowerShell)**

```powershell
$sessionCode = Read-Host 'Mã phiên'
py -m svmlab.session verify --team N03 --code $sessionCode --pool data/pool.txt --submission submission
```

`verify --submission` kiểm phân clip, các tệp bắt buộc, XML v0/v1, báo cáo IAA, báo cáo Gold, mẫu QC và kết luận trong memo. Sửa các mục được liệt kê rồi chạy lại trước khi commit. Coach chấm nội dung PDF, ca khó, đề xuất, phần phân tích bất đồng và lập luận trong memo theo rubric.

Nếu Coach thu exit ticket và retro trên form, thêm `--exit-ticket-in-form`. Coach có thể thêm `--after "YYYY-MM-DD HH:MM"` với giờ bắt đầu đã thông báo, tính theo giờ Việt Nam nếu không ghi múi giờ. Để chỉ kiểm phân clip, bỏ `--submission` và truyền `submission/cvat_export`.

## 4. Gửi bài

### Đẩy bài lên fork

Chỉ đưa tệp bài nộp vào staging và xem lại danh sách trước khi commit. Bỏ video, ảnh chứa khuôn mặt hoặc biển số rõ, file `.env`, MSSV, email và các link nội bộ trước khi push lên fork public. Với CR hoặc metadata clip, ghi mã tham chiếu hoặc nguồn công khai nếu có.

Trước lần commit đầu tiên, đặt tên tác giả và email cho repo này. Thay các giá trị ví dụ bằng tài khoản của bạn và địa chỉ `noreply` có trong **GitHub → Settings → Emails**. [Cách đặt email commit trên GitHub](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address)

```bash
git config --local user.name "TEN-TAI-KHOAN"
git config --local user.email "DIA-CHI-NOREPLY-GITHUB"
```

```bash
git add -- TEAM.md submission/
git diff --cached --name-only
git commit -m "Nộp bài Day 20"
git push -u origin main
```

### Nộp link trên LMS

1. Mở trang chính của fork trong cửa sổ ẩn danh. Kiểm tra trang mở được và nhánh `main` có `TEAM.md` cùng thư mục `submission/`.
2. Sao chép URL trang chính của fork trên thanh địa chỉ. Ví dụ `https://github.com/TAI-KHOAN/K5-L3-DAY20-Nhom03-SVM`.
3. Mỗi thành viên đăng nhập LMS bằng tài khoản của mình, mở mục nộp Day 20, dán **cùng link fork của nhóm** và xác nhận nộp.
