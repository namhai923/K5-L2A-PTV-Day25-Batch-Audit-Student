# TK-5 · lo6 mọi box nổi cao khoảng 0,45 m

- **Mã:** TK-5
- **Batch:** lo6
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** trung vị (đáy box − mặt đất) của lo6: Car 0,518 m (n = 128), Cyclist 0,555 (n = 59), Pedestrian 0,873 (n = 5). Các lô khác: 0,079 / 0,116 / 0,125. Đáy box cao hơn điểm thấp nhất của vật +0,336 m (lô khác −0,023).
- **Bằng chứng:** `batch_report.json` lo6 `batch_rule_z`, `suggested_dz = −0,44`. `audit_log.csv` vòng 2: s01f43:p30, s01f56:p11, s01f43:p6, camera thấy box lơ lửng trên bánh xe. Vòng 3 sau sửa: s03f57:p9, s01f56:p8 chạm đất.
- **Ví dụ:** lo6 s01f43:p30 (Car, cam05), s01f56:p11 (Car, cam01).
- **Tác động:** 192 box (cả lô), E2 63–100% ở Car và Cyclist. Nếu Release bản gốc thì mọi box phải sửa z (0,5 công/box).
- **Đề nghị:** kiểm extrinsic z / chiều cao gắn LiDAR của lô thu này (lỗi đều mọi class → nghi cảm biến hoặc quy trình hiệu chuẩn).
- **Đã làm:** `fix_lot.py --dz -0.45` → `lo6_fixed.json`. Sau sửa base−ground Car 0,068, Cyclist 0,105; lô hết cảnh báo.
