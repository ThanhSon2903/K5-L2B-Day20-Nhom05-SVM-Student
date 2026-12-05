# Day 20 · Xưởng nhãn video Road/SVM

> AI20K K5 · L2–L3 · Buổi thực hành 14:00–18:00 · làm nhóm 4–5 người hoặc cá nhân

Dựng một quy trình gán nhãn hoàn chỉnh trên video lái xe: **pre-label → gán độc lập → đo đồng thuận → xử lý ca khó → cập nhật guideline có kiểm duyệt → QA → quyết định ✓ Release / ⏸ Hold / ↻ Rework**.
Road v2.0 có 9 lớp phần tử đường. Ở Task 1, nhóm chọn 4–5 lớp có trong clip và ghi rõ trong guideline. Dùng cùng các lớp đã chọn cho cả hai vòng trên những clip phải nộp. Bỏ qua các lớp ngoài phạm vi nhóm đã chọn, xe và người.

Repo cung cấp script đo bằng thư viện chuẩn Python, mẫu nộp bài và nhãn CVAT. Coach cấp pool clip, danh sách `pool.txt` và nguồn pre-label cho buổi học. Session code công bố đầu buổi xác định clip của từng nhóm. Xem [cách chuẩn bị dữ liệu](data/README.md).

## Làm nhóm hay cá nhân

Chọn một hình thức trước buổi và báo Coach để nhận mã. Cả hai dùng chung rubric 100 điểm và chung bộ script.

| | Làm nhóm (mặc định) | Làm cá nhân |
|---|---|---|
| Mã Coach cấp | Mã nhóm, ví dụ `N03` | Mã cá nhân, ví dụ `C017` |
| Clip bắt buộc | Overlap + 6 clip riêng | Overlap + 3 clip riêng đầu. Clip riêng 4–6 và stretch tùy chọn |
| Gán độc lập, IAA, team-gold | 2–3 annotator trong nhóm trên overlap clip | Ghép **nhóm đối chiếu** 2–3 bạn cùng làm cá nhân. Cả lớp chung overlap clip nên mỗi bạn gán bản của mình, trao đổi XML để đo IAA rồi cùng phân xử gold |
| Vai Guideline, QA | Chia cho thành viên | Tự đảm nhận, đổi vai kiểm chéo với bạn trong nhóm đối chiếu |
| Fork nộp bài | Một fork của nhóm | Một fork của riêng bạn |

Người làm cá nhân thêm `--solo` vào mọi lệnh `svmlab.session` (`assign` và `verify`). Đặt tên XML theo mã của **người gán**, ví dụ `C017_clip_000_an.xml` và `C022_clip_000_binh.xml`. Chép XML của bạn đối chiếu vào `cvat_export/` trong fork của mình và ghi tên họ trong [TEAM.md](TEAM.md). Guideline, ca khó, CR, QA và memo là bài riêng của từng người.

## Chuẩn bị trước buổi

Cài Git và Python 3.10+. Nếu Coach đã cấp pool clip và `pool.txt`, tải trước về máy.

## Bước 0: Fork và chạy setup

1. Nhóm trưởng mở [repo đề Day 20](https://github.com/VinUni-AI20k/K5-L23-Day20-SVM-Student) và chọn **Fork**.
2. Chọn tài khoản nhóm trưởng ở **Owner**. Nhập tên repo theo mẫu `K5-<Level>-DAY20-TenNhom-SVM`. Dùng `L2` hoặc `L3` theo lớp, viết tên nhóm liền và không dấu. Ví dụ `K5-L2-DAY20-Nhom03-SVM` hoặc `K5-L3-DAY20-Nhom03-SVM`.
3. Bấm **Create fork**. Mỗi nhóm dùng một fork và fork phải hiển thị **Public**.
4. Trên fork của nhóm, chọn **Code → HTTPS**. Sao chép URL và dùng URL đó thay cho URL ví dụ trong lệnh `git clone` bên dưới.

**macOS / Linux**

```bash
git clone https://github.com/TAI-KHOAN/K5-L2-DAY20-Nhom03-SVM.git day20
cd day20
git remote -v
python3 check_setup.py
python3 scripts/selftest.py
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/TAI-KHOAN/K5-L2-DAY20-Nhom03-SVM.git day20
Set-Location day20
git remote -v
py check_setup.py
py scripts\selftest.py
```

`origin` cần trỏ tới fork của nhóm để lệnh push gửi bài đúng chỗ. Thấy `Selftest xanh` là máy sẵn sàng để thử script. Có `make` thì trên macOS/Linux chạy `make setup selftest test`, còn trên Windows chạy `make PY=py setup selftest test`.

Trong thư mục vừa clone, chép pool vào `data/clips/` và đặt danh sách Coach phát ở `data/pool.txt`. Giữ nguyên tên clip. [Cách kiểm thư mục tải về](data/README.md).

## Đầu buổi: phân clip theo session code

Chờ Coach đọc mã phiên đầu buổi. Thay `N03` bằng mã nhóm hoặc mã cá nhân của bạn rồi chạy lệnh theo hệ điều hành. Làm cá nhân thì thêm `--solo` vào cuối lệnh.

```bash
printf 'Mã phiên: '
read -r session_code
python3 -m svmlab.session assign --team N03 --code "$session_code" --pool data/pool.txt --clips-dir data/clips --out submission/session.md
```

```powershell
$sessionCode = Read-Host 'Mã phiên'
py -m svmlab.session assign --team N03 --code $sessionCode --pool data/pool.txt --clips-dir data/clips --out submission/session.md
```

`submission/session.md` ghi mã băm của phiên, mã băm danh sách clip, hình thức làm bài và các clip phải gán. Nếu lệnh báo thiếu hoặc thừa clip, đối chiếu với `pool.txt` của Coach rồi chạy lại.

## Luồng buổi lab

```mermaid
flowchart LR
  T1[Task 1<br/>Guideline v0] --> T2[Task 2<br/>Pre-label]
  T2 --> T3[Task 3<br/>Round 1 gán độc lập]
  T3 --> T4[Task 4<br/>IAA v0]
  T4 --> T5[Task 5<br/>Triage, form, v1]
  T5 --> T6[Task 6<br/>Round 2, QA, quyết định]
  T6 --> T7[Task 7<br/>Present 5 slide]
```

Xem [nhiệm vụ, vai trò và khuôn quy tắc](lab/AGENTS.md).

> **Quy tắc buổi**
> 1. Mọi quyết định về quy tắc phải ghi lại.
> 2. Không sửa guideline miệng: mọi thay đổi đi qua form đề xuất (−5 điểm nếu bỏ qua).
> 3. Mọi chỉ số phải có số liệu, không "khoảng" (−5 điểm mỗi kết luận không số, tối đa −10).

## Script theo task

Tạo dữ liệu thử có đáp án biết trước bằng `python3 -m svmlab.synthetic --out data/synthetic`. Các lệnh dưới đây chỉ đo clip tổng hợp. Thay đường dẫn bằng export của nhóm khi làm bài. Trên Windows, dùng `py` thay `python3`.

| Task | Lệnh | Ra |
|---|---|---|
| 0 Phân clip | Làm theo mục **Đầu buổi: phân clip theo session code** ở trên. | Overlap clip + 6 clip riêng + 2 stretch (cá nhân: 3 clip riêng bắt buộc) |
| 2 Pre-label | `python3 -m svmlab.prelabel_acceptance --prelabel data/synthetic/demo_clip01_model.xml --corrected data/synthetic/demo_clip01_team-gold.xml --model "tên model" --out prelabel_report.md` | accept / edit / delete / missed theo track |
| 3 Kiểm track | `python3 -m svmlab.check_tracks data/synthetic/demo_clip01_binh.xml` | ứng viên QCV-21…24 (reviewer xác nhận trong CVAT) |
| 4 IAA | `python3 -m svmlab.iaa_video data/synthetic/demo_clip01_an.xml data/synthetic/demo_clip01_binh.xml data/synthetic/demo_clip01_chi.xml --out iaa_v0.md` | F1, độ lệch polyline, kappa, α (CI 95%), ID switch, flicker |
| 6 So gold + quyết định | `python3 -m svmlab.gold_compare --gold data/synthetic/demo_clip01_team-gold.xml data/synthetic/demo_clip01_an.xml --qc data/synthetic/qc2_sheet.csv --qc-exports data/synthetic --team demo --demo --out gold_report.md` | F1 so team-gold, điểm F1 /15, quyết định |

Mỗi lệnh có `--help`. Các lệnh đo trong Task 2, 3, 4 và 6 có `--json file.json` để xuất số liệu thô.

**ID track khi đo và kiểm.** Số trên giao diện có thể khác ID trong XML. Dùng ID trong đúng file export và ghi thêm lớp, frame, ví dụ `#3 traffic_sign f15`. Khi dùng `--reviewed-ids` ở Task 2, lấy ID từ XML pre-label gốc. Script ưu tiên ghép track cùng lớp, rồi xét track đổi lớp có vị trí và frame gần như giữ nguyên.

Ví dụ, thẻ CVAT của một biển báo hiện số `4`, còn XML của lần xuất đó ghi `<track id="3" label="traffic_sign">`. Khi báo ca tại frame 15, ghi `#3 traffic_sign f15` và tên XML. Đối chiếu lớp, frame và vị trí cho từng lần xuất.

### Đọc chỉ số

| Chỉ số | Ngưỡng |
|---|---|
| F1 theo lớp | khớp khi IoU ≥ 0,5 (Hungarian); polyline ghép theo độ lệch ≤ 20 px |
| Độ lệch polyline | ≤ 5 px là đạt (quy ước Day 11) |
| Cohen's kappa | ≥ 0,8 tốt · < 0,6 cần sửa quy tắc |
| Krippendorff α | ≥ 0,800 tin dùng · từ 0,667 đến dưới 0,800 chỉ thăm dò · < 0,667 không dùng |
| ID switch | tách một track = 1, tráo hai track = 2; so giữa clip bằng ID switch / 100 track-frame |
| Flicker | số lần đổi thuộc tính không thật (nhấp nháy 1 frame = 2 lần đổi) |

IAA và so team-gold đều dùng các bản xuất của cùng một clip. Nếu cả hai bản rỗng, F1 thiếu dữ liệu. Cột `% thô` là phần trăm đồng thuận trước khi hiệu chỉnh theo đồng thuận ngẫu nhiên. CI 95% của α là ước lượng bootstrap trong clip. Đọc khoảng này cùng cỡ mẫu vì các frame liền nhau có thể phụ thuộc.

### Quy tắc quyết định (áp theo thứ tự)

1. ≥ 1 lỗi nặng → **↻ Rework**
2. Phiếu có dòng sai, thiếu Rule ID khi có lỗi hoặc dùng clip ngoài phạm vi → **sửa phiếu và chạy lại**
3. Mẫu < 60 nhãn hoặc bỏ sót clip bắt buộc có nhãn → **kiểm thêm**
4. Lỗi chính > 5% số nhãn kiểm → **↻ Rework**
5. Mẫu QC có nhãn còn mơ hồ vì quy tắc đang chờ duyệt → **⏸ Hold**
6. Còn lại → **✓ Release**

Ví dụ: 62 nhãn, 0 nặng, 4 lỗi chính → 6,5% > 5% → ↻ Rework.

## Nhãn CVAT

1. Trong CVAT, vào **Project → Labels → Raw** và dán [cvat/labels.json](cvat/labels.json). Tạo task video riêng cho từng annotator trên overlap clip. Dùng **Track mode** để các frame của cùng phần tử có chung track ID.
2. Đặt tên task đúng mã clip, ví dụ `clip_07`, hoặc dùng tên tệp XML bỏ đuôi, ví dụ `N03_clip_07_an`. Giữ cùng tên tệp video cho các task của cùng một clip. Mở task, chọn **Actions → Export task dataset**, chọn **CVAT for video 1.1** và để **Save images** ở trạng thái tắt nếu có.
3. Mở ZIP, lấy `annotations.xml` và đổi tên theo mẫu `team_clip_annotator.xml`, ví dụ `N03_clip_07_an.xml`. Dùng bí danh không dấu, viết liền như `an` hoặc `binh-02`. Lưu riêng export v0 và v1 rồi làm sạch metadata theo [hướng dẫn nộp](SUBMISSION.md#3-kiểm-trước-khi-nộp).

Hỗ trợ phân biệt màu: Settings (F2) → Workspace → Always show object details, tích Label và Attributes để màu đèn hiện thành chữ.

## Chấm điểm

100 điểm: Guideline 12 · Đồng thuận 13 · Ca khó và đề xuất 15 · QA và quyết định 15 · Kết quả nhãn 25 · Slide 10 · Exit ticket + retro 10. Xem [rubric](Rubric.md) và [hồ sơ cần nộp](SUBMISSION.md#2-gói-nộp-thư-mục-submission). Mỗi thành viên [nộp cùng link fork public trên LMS](SUBMISSION.md#nộp-link-trên-lms).

## Cấu trúc repo

```text
svmlab/            script đo và tiện ích (thư viện chuẩn)
scripts/selftest.py  chạy mọi script trên clip tổng hợp có đáp án
tests/             unit test (python3 -m unittest discover -s tests -t .)
cvat/labels.json   nhãn Road v2.0 cho CVAT (sinh từ svmlab/taxonomy.py)
templates/         guideline, changelog, edge case, CR, Phiếu QC 2, memo, metadata, exit ticket và retro
lab/AGENTS.md      tóm tắt nhiệm vụ buổi lab
data/              không chứa clip; xem data/README.md
```

## Gỡ lỗi

<details>
<summary><code>python3: command not found</code> (Windows)</summary>

Dùng `py` thay cho `python3`, hoặc cài lại Python và tích "Add python.exe to PATH".
</details>

<details>
<summary><code>[LỖI] ... đây là CVAT for images; bài này cần xuất CVAT for video 1.1</code></summary>

Export lại từ CVAT, chọn đúng định dạng **CVAT for video 1.1** (không phải "CVAT for images"). Task phải tạo dạng video để có track.
</details>

<details>
<summary>Đồng thuận rất cao nhưng edit = 0</summary>

Cả nhóm có thể cùng giữ lỗi của pre-label. Mở xem từng track trước khi tin số liệu.
</details>

<details>
<summary>Lớp lạ hoặc lớp xe/người trong báo cáo check_tracks</summary>

Bài chỉ gán phần tử đường. Xóa track xe/người và kiểm lại nhãn project với `cvat/labels.json`.
</details>

## Dữ liệu và quyền riêng tư

Không commit clip, ảnh có khuôn mặt hoặc biển số rõ, hay thông tin cá nhân. Xem [data/README.md](data/README.md).

## Góp ý bài lab (30 giây)

Mở [form góp ý AI20K](https://docs.google.com/forms/d/e/1FAIpQLSd8Mh7YkGEn-hnaePgbli4KqJ8-rkzCrFOIjr3YyCcrDs1UHA/viewform). Nếu học L3, chọn `L3 · Day20`. Nếu học L2, chọn `L2 · Day20` khi mục này có trong form. Trong lúc chưa có mục L2, gửi góp ý qua kênh lớp do Coach thông báo.
