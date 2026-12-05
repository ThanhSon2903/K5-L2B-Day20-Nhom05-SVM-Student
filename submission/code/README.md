# Công cụ đo Day 20 · Nhóm 05

Từ thư mục gốc của repo, chạy các lệnh sau bằng Python 3.10 trở lên.

```powershell
python -X utf8 -m submission.code.measure_overlap
python -X utf8 -m svmlab.check_tracks submission/cvat_export/v1/N05_c03_LuuNam.xml
```

`measure_overlap.py` dùng các hàm ghép hình và taxonomy của `svmlab`. Script đo F1 hình và F1 hình cộng thuộc tính từ XML `c01` và `1260` trong cả hai vòng. Điểm thứ hai chỉ tính cặp đạt ngưỡng hình có mọi thuộc tính bắt buộc trùng và hợp lệ. Script kiểm trùng ID export. Việc xác nhận mỗi thành viên tự gán cần thực hiện từ nguồn CVAT.

Cảnh báo từ `check_tracks` dùng để chọn frame cần xem khi kiểm QC. Kết quả trên phiếu do người kiểm chéo chốt sau khi so với ảnh và guideline.
