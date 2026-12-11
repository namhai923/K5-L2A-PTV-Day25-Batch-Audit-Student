# TK-2 · Cyclist lo3 quay ngược 180° cả class

- **Mã:** TK-2
- **Batch:** lo3
- **Mức:** nang (nặng)
- **Trạng thái:** mở
- **Kiểu:** L-YAW
- **Hiện tượng:** 10/12 Cyclist nằm dọc đường của lo3 đi ngược luật đi bên phải (0,833). Car cùng lô 0,296, Cyclist các lô khác 0,353. 41% Cyclist lệch > 135° so với Car gần nhất trong 8 m (lô khác 0,20).
- **Bằng chứng:** `batch_report.json` lo3 `batch_rule_yaw`. `audit_log.csv` vòng 2: s03f45:p2, s05f24:p9, s03f45:p5. Trên cam08 (nhìn sau-phải, trái ảnh = +x), người lái quay về +x hoặc về camera, trong khi yaw gốc chỉ −x hoặc ra xa. Vòng 3 sau lật: s03f45:p10, s03f45:p34, s04f59:p14 đều đúng hướng.
- **Ví dụ:** lo3 s03f45:p2 (pp_id theo prelabel gốc, yaw 174° → 354°), s05f24:p9 (184° → 4°).
- **Tác động:** 38 Cyclist (toàn bộ class trong lô). Nếu Release bản gốc, mô hình dự đoán chuyển động sẽ đoán xe máy lao ngược chiều.
- **Đề nghị:** kiểm quy ước góc của class Cyclist ở bước xuất pre-label lô này (nghi cộng π hai lần hoặc đổi trục đầu xe).
- **Đã làm:** `fix_lot.py --class Cyclist --dyaw 3.1416` → `lo3_fixed.json`. Sau sửa tỉ lệ ngược luồng 0,167. **Còn lại:** s05f24:p30 (id gốc) đi ngang, hướng gốc 296° có vẻ đúng, lật cả class làm box này sai. Cần người gán sửa lẻ trong CVAT.
