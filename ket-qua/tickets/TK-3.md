# TK-3 · Mỗi frame có một box trên chính xe thu dữ liệu

- **Mã:** TK-3
- **Batch:** lo1–lo6 (lo1 6, lo2 1, lo3 7, lo4 5, lo5 5, lo6 7 = 31 box)
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** 31/36 frame có một box Car (lo2: Truck) với tâm cách gốc LiDAR < 2,5 m dọc và < 1,5 m ngang, tức nằm trên chính xe ego. Box chứa 213–472 điểm thân xe ego.
- **Bằng chứng:** phát hiện khi rút QC lần đầu: lo5 s01f18:p16 (tâm (1,3; 0,1), 213 điểm) và s01f40:p18 (tâm (0,3; 0,4), 472 điểm) không chiếu được lên camera nào vì nằm sát dưới cảm biến. Danh sách đủ ở `fix_log.csv` (dòng drop) và `audit_log.csv` (dòng opened=N).
- **Ví dụ:** lo1 s01f59:p40 (0,5; 0,1); lo6 s04f47:p11 và p15 (hai box ego trong một frame).
- **Tác động:** 31 box, mỗi box tốn 0,3 công xóa. Nếu Release, mọi frame có một "xe" chồng lên ego. Nguy hiểm khi dùng cho đánh giá va chạm.
- **Đề nghị:** cắt bỏ điểm trong hộp thân xe ego (khoảng ±2,5 × ±1,2 m) trước khi đưa vào PointPillars, hoặc lọc box sau suy luận.
- **Đã làm:** `fix_lot.py --drop` 31 box ở cả 6 lô (tệp `lo<n>_fixed.json`). Kiểm lại: không còn box nào trong vùng này.
