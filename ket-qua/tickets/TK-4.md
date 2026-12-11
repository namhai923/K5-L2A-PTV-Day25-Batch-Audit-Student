# TK-4 · Sai class: xe lớn gán Car, người đi bộ gán Cyclist

- **Mã:** TK-4
- **Batch:** lo1, lo2, lo4, lo5
- **Mức:** chinh (đáng kể); lo1 s05f39:p32 là nang
- **Trạng thái:** mở
- **Kiểu:** E4
- **Hiện tượng:** 6 box sai class trong 36 lượt mở + 60 box QC:
  - Xe buýt gán Car, 4,90 × 1,87 × 1,87 m: thiếu khoảng 6 m chiều dài.
  - Đầu xe tải gán Car.
  - SUV hoặc ô tô con gán Truck (2 box).
  - Người đi bộ gán Cyclist (2 box).
- **Bằng chứng:** `audit_log.csv`: lo1 s05f39:p32 (E4 nang), lo2 s05f28:p15, lo5 s04f58:p7. `qc.csv`: lo2 s01f44:p26, lo2 s04f12:p17, lo4 s04f07:p22.
- **Ví dụ:** lo1 s05f39:p32 (pp_id 931, id theo prelabel gốc): cam01 thấy rõ xe buýt vàng.
- **Tác động:** tỉ lệ khoảng 6% trong mẫu đã xem. Kích thước vẫn nằm trong Bảng 4.3 ±15% nên `rule_size` không bắt. Xe buýt gán Car làm thiếu Bus trong dữ liệu huấn luyện (lo1 không có Bus nào).
- **Đề nghị:** đội model thêm mẫu Bus/Truck (model gần như không ra Bus ở lô PointPillars); kiểm luật "Cyclist mà l < 1,0 m" → chuyển Pedestrian.
- **Đã làm:** chưa sửa (fix_lot không đổi class). Ghi cho người gán sửa tay trong CVAT.
