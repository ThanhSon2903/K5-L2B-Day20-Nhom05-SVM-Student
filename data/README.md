# data/

Thư mục này **không chứa clip**. `.gitignore` chặn mọi file trong `data/` (trừ file này) và mọi file video.

## Clip của buổi lab

- Trước buổi, Coach cấp một **pool ít nhất 27 clip** đã làm mờ, đã cắt (10 s, 5 fps, 1280 px ngang, 50 frame, không âm thanh) và một file `pool.txt` dùng chung. Mỗi dòng của file ghi một tên clip không có đuôi, ví dụ `clip_07`. Coach cấp thêm XML pre-label theo tên clip hoặc thông báo model, lớp nhãn và instance CVAT dùng cho [Task 2](../lab/AGENTS.md#task-2--review-pre-label-trong-cvat).
- Tải clip về `data/clips/` và giữ nguyên tên. Đặt file Coach cấp ở `data/pool.txt`. Lệnh phân clip trong [README](../README.md#đầu-buổi-phân-clip-theo-session-code) kiểm clip đã tải với danh sách này. Nếu có báo thiếu hoặc thừa, tải lại clip thiếu hoặc chuyển clip ngoài pool sang thư mục khác rồi chạy lại.
- Đầu buổi, Coach đọc mã phiên. Chạy lệnh phân clip để biết **1 overlap clip** dùng chung cả lớp, **6 clip riêng** (làm cá nhân: 3 clip đầu bắt buộc) và **2 clip stretch** tùy chọn. Coach có thể dùng `verify --after` để phát hiện task tạo trước giờ. Vì mốc tạo task nằm trong XML, đây chỉ là một tín hiệu kiểm lỗi.
- Tải clip được phân lên CVAT và [đặt tên task theo README](../README.md#nhãn-cvat), ví dụ `clip_07`. Coach dùng mã clip để đối chiếu bản xuất với bảng phân clip.
- Sao chép `templates/clip_metadata.csv` vào `submission/`. Ghi nguồn, giấy phép và cách làm mờ hoặc bỏ âm thanh theo thông tin Coach cấp.

Nếu dùng `svmlab.make_clips cut`, Coach cần cả `ffmpeg` và `ffprobe`. Công cụ chỉ lưu clip khi đo được đủ 50 frame. Nếu thiếu, chọn lại mốc bắt đầu.

| Nguồn | Giấy phép / điều khoản | Ghi chú |
|---|---|---|
| aap9002/UK-Road-DashCam (Hugging Face) | MIT | Dashcam 1080p, mỗi file ≈ 3 phút |
| qutegocentric/Australian_Roads_Dashcam_Driving (Hugging Face) | CC BY-NC 4.0 (phi thương mại, ghi nguồn) | Chỉ thư mục Normal |
| BDD100K video | Điều khoản của Berkeley DeepDrive, cần đăng ký | Tùy chọn, coach tải |
| Dashcam Việt Nam | Ghi giấy phép cụ thể từng clip | Ưu tiên nếu có |

## Dữ liệu cá nhân

Clip dashcam có thể chứa khuôn mặt, biển số, giọng nói. Hình ảnh cá nhân và biển số xe là dữ liệu cá nhân theo Luật Bảo vệ dữ liệu cá nhân số 91/2025/QH15 và Nghị định 356/2025/NĐ-CP (cùng hiệu lực từ 01/01/2026). Lab áp dụng tối thiểu hóa dữ liệu: coach làm mờ khuôn mặt, biển số và bỏ âm thanh **trước khi** phát clip. Nếu bạn thấy frame còn sót khuôn mặt hoặc biển số rõ, báo coach, không chụp màn hình, không chia sẻ ra ngoài lớp.

> Căn cứ pháp lý ở trên do người thiết kế lab xác nhận trong tài liệu coach; repo này chỉ tóm tắt, không phải tư vấn pháp lý.

## Dữ liệu tổng hợp

`make synthetic` (hoặc `python3 -m svmlab.synthetic --out data/synthetic`) sinh một clip giả 50 frame có đáp án biết trước để thử script. Đây không phải kết quả đo trên người thật.
