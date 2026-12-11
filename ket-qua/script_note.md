# Ghi chú script · Nhóm PTV

Lệnh: `python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv` (khoảng 9 giây cho 6 lô). Sau sửa: `--fixed ket-qua --out ket-qua/batch_report_sau_sua.json`.

Script chạy 2 lượt. Lượt 1 tóm tắt từng class của từng lô. Lượt 2 chạy quy tắc của mỗi lô và so với trung vị **các lô khác** (`ctx.peers`). Một class chỉ được bỏ phiếu khi có ≥ 12 box (`MIN_N`; kế hoạch gốc 15, xem mục thay đổi trong audit_plan.md).

## 1. Quy tắc đo cả batch bắt được gì, với ngưỡng nào

| Quy tắc | Ngưỡng | Lô bị cảnh báo (bản gốc) | Số chính |
|---|---|---|---|
| `batch_rule_xy` (L-XY) | dịch ≥ 0,25 m, +10% điểm, ≥ 2 class cùng hướng | **lo1** | Car (−0,4; +0,3) +45,9% điểm; Cyclist (−0,4; +0,4) +72%. Các lô khác: (0; 0) hoặc ≤ 0,1 m |
| `batch_rule_yaw` (L-YAW) | ≥ 65% đi ngược luật đi bên phải, cao hơn Car cùng lô ≥ 0,30 | **lo3** (Cyclist) | 10/12 = 0,833; Car lo3 0,296; Cyclist lô khác 0,353; ngược Car gần nhất 0,412 (lô khác 0,20) |
| `batch_rule_size` (L-SIZE) | trong Bảng 4.3 < 30% và extent lệch lô khác > 12% ở ≥ 2 chiều | **lo4** (Car) | trung vị 3,54 × 1,49 × 1,27 (lô khác 4,04 × 1,74 × 1,50); trong Bảng 4.3 0% (lô khác 57%); extent/box 1,14/1,12/1,12 lần lô khác |
| `batch_rule_z` (L-Z) | \|đáy − đất\| > 0,25 m và đáy − điểm thấp nhất > +0,15 / < −0,40 | **lo6** (Car, Cyclist) | base−ground Car 0,518, Cyclist 0,555 (lô khác 0,079 / 0,116); đáy − điểm thấp nhất Car +0,336 (lô khác −0,023) |
| `batch_rule_ecodes` | không cảnh báo | — | tỉ lệ E2/E3/E6 từng lô, dùng cho báo cáo lỗi model |

Sau sửa (`batch_report_sau_sua.json`) **không lô nào còn cảnh báo**. lo1 dịch về (0; 0). lo3 Cyclist ngược luồng còn 0,167. lo4 extent về 1,00/0,98/0,97 lần lô khác. lo6 base−ground Car 0,068.

Hệ số sửa script gợi ý (`suggested_*` trong evidence) khớp phép nhóm dùng: lo1 (−0,4; +0,35), dò mịn 0,05 m ra (−0,35; +0,35); lo4 1,14–1,17, chọn 1,15; lo6 dz −0,44, chọn −0,45.

## 2. Cảnh báo nhầm đã thấy (batch nào, vì sao)

- **Quy tắc mẫu `batch_rule_base` (starter) cảnh báo nhầm lo1, lo3, lo4 là L-Z.** Nó so đáy tuyệt đối với REF_BASE và cho phép cả class 5 box bỏ phiếu. lo1 và lo4 bị cờ do Cyclist (đáy −1,18 / −1,14 so với −1,56), lo3 do 7 Pedestrian (−1,73 so với −1,46). Nhóm thay bằng `batch_rule_z`: đo theo mặt đất quanh box, cần ≥ 12 box, đáy tuyệt đối chỉ giữ làm bằng chứng.
- **lo1 sau sửa XY bị cờ L-Z ở Cyclist** khi `batch_rule_z` mới chỉ dùng base−ground: 0,314 so với lô khác 0,105. Đáy box lại chạm điểm thấp nhất của vật (−0,077, lô khác −0,091), và IQR base−ground rộng (−0,04…0,60). Đó là xe đạp/xe máy đỗ trên vỉa hè: vòng đất 0–4 m lấy mặt đường thấp hơn. Nhóm thêm điều kiện điểm thấp nhất, cờ biến mất, evidence ghi `off_ground_but_bottom_on_object: Cyclist`.
- **lo5 Pedestrian base−ground 0,494** (n = 10) và lo6 Pedestrian sau sửa 0,423 (n = 5). Mẫu nhỏ, người đứng trên vỉa hè. `MIN_N = 12` chặn không cho cảnh báo (với MIN_N = 10, Pedestrian lo5 bị cờ nhầm L-SIZE: l = 0,98, chỉ 20% trong Bảng 4.3). Ghi vào phiếu, không coi là lỗi cả lô.
- **lo4 Car `best_shift` (−0,4; −0,1), +20% điểm** khi chưa sửa kích thước. Box bị co thì dịch kiểu gì cũng gom thêm điểm. Quy tắc XY đòi ≥ 2 class cùng hướng (Cyclist lo4 = (0,1; 0)) nên không cờ nhầm L-XY. Sau co giãn, Car lo4 về (0; 0).
- **lo2 lệch kích thước so với 5 lô kia** (Car 4,39 × 1,83 × 1,56) nhưng khớp Car điển hình VF 4,42 × 1,80 × 1,55. Extent/box của lo2 (0,98/0,99/1,05) cũng bình thường. Không cảnh báo là đúng: lo2 khác nguồn pre-label, không phải lỗi cả lô.

## 3. Thứ script không bắt được và cách nhóm bù bằng cách mở box

- **Hướng đầu–đuôi 180°**: LiDAR không phân biệt được (PCA cho trục, không cho chiều). Luật đi bên phải chỉ là dấu hiệu thống kê, nên nhóm đã chiếu box lên camera cam08/cam06. 3/4 box vòng 2 và 3/3 box vòng 3 xác nhận Cyclist lo3 bị ngược. Còn 1 box (lo3 s05f24:p30, đi ngang) hướng gốc có vẻ đúng, lật cả class làm box này sai (TK-2).
- **Box ma (E6) trong bụi cây / hàng rào** ở cả 5 lô PointPillars: `rule_points` (< 5 điểm) bỏ sót vì bụi cây cho hàng trăm điểm. QC thấy E6 ở 5/9 (lo1), 6/11 (lo3), 6/12 (lo4), 5/9 (lo5), 8/9 (lo6); lo2 chỉ 1/10. Script không có quy tắc phân biệt cây với vật, phải mở camera (TK-1).
- **Box trên chính xe thu dữ liệu**: không quy tắc nào bắt vì box có nhiều điểm và đúng kích thước. QC phát hiện, rồi lọc bằng tọa độ (|x| < 2,5, |y| < 1,5 m): 31 box ở 6 lô (TK-3).
- **Sai class (E4)**: xe buýt gán Car (lo1 s05f39:p32), SUV gán Truck (lo2), người đi bộ gán Cyclist (lo2, lo5), đầu xe tải gán Car (lo4). Kích thước vẫn nằm trong Bảng 4.3 nên `rule_size` không bắt. Chỉ thấy khi mở camera (TK-4).
- **Car ngược hướng lẻ** (lo3 s03f14:p12, p19 trong QC): luật đi bên phải chỉ nhìn tỉ lệ cả lô (Car lo3 30% ngược, ngang các lô khác 0,19–0,35), không chỉ ra box lẻ.
- Script đo trên box trong 50 m. Box ngoài 50 m không được kiểm.
