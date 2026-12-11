# TK-1 · Box ma trong bụi cây và hàng rào ở mọi lô PointPillars

- **Mã:** TK-1
- **Batch:** lo1, lo3, lo4, lo5, lo6 (lỗi chung của model; lo2 khác nguồn chỉ 1/10)
- **Mức:** chinh (đáng kể)
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** 30/50 box QC ở 5 lô PointPillars là box ma trên bụi cây, hàng rào, tủ điện hoặc bãi cỏ: lo1 5/9, lo3 6/11, lo4 6/12, lo5 5/9, lo6 8/9. 29/30 box nằm ở 15–50 m.
- **Bằng chứng:** `qc.csv` (code E6). `audit_log.csv`: lo1 s05f39:p24, s05f39:p13; lo4 s02f06:p33; lo5 s02f33:p10, s05f19:p27. Camera cam07/cam08 chỉ thấy bụi cây. Box có 25–378 điểm LiDAR (tán cây), nên quy tắc `rule_points` (< 5 điểm) không bắt.
- **Ví dụ:** lo6 s01f56:p18 (Cyclist, base−ground 0,88 dù đã dz −0,45); lo4 s03f52:p21 (Car trong bụi cây); lo1 s01f29:p3 (Cyclist, 217 điểm, camera chỉ thấy bụi cây đỏ). Id theo tệp cuối `lo<n>_fixed.json`.
- **Tác động:** ước khoảng 50–60% box Car/Cyclist trong 15–50 m. Mỗi box ma tốn 0,3 công xóa. Nếu Release mà không xóa, người dùng nhãn huấn luyện lại sẽ học "cây = xe".
- **Đề nghị:** đội model thêm mẫu âm (cây, hàng rào) vào huấn luyện; tăng ngưỡng score cho Cyclist (nhiều box ma score 0,18–0,35); lọc box có điểm phân bố kiểu tán cây (không có mặt phẳng thân xe).
- **Đã làm:** chưa xóa vì không có quy tắc phân biệt an toàn (xóa nhầm vật thật tốn 1 công). Ghi để người gán xóa khi duyệt.
