# Báo cáo cá nhân · Day 25 · P2

- MSSV: 03076 (đầy đủ: 2A202603076) · Họ tên: Nguyễn Minh Nam Hải · Mã vai: P2
- Phần việc: viết `src/batch_checks.py` (4 quy tắc cả lô + so lô khác), chạy `fix_lot.py`

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Luật kiểm từng box của Day 24 quá nhiễu và thiếu luật hướng. Day 25 cần luật đo cả lô | `checks.py` Day 24 gắn 11 cờ trên 12 box của s02f40. Nó bắt đúng p10 lơ lửng 0,42 m (đáy −0,89, nền −1,31) nhưng bỏ sót p5 quay ngược 179° | Viết `batch_rule_yaw` theo luật đi bên phải. Mọi quy tắc so với trung vị 5 lô còn lại (`ctx.peers`) |
| Lô của tôi ở vòng 1 (lo3) | Nghi L-YAW ở Cyclist | Cyclist ngược luồng 10/12 = 0,833, Car cùng lô 0,296, Cyclist lô khác 0,353. Ngược với Car gần nhất 0,412 (lô khác 0,20) | Chỉ 12 Cyclist nằm dọc đường nên phải mở camera ở vòng 2. Script gợi ý dyaw π |
| Lô của tôi ở vòng 2 (lo1, lo2) | lo1: xác nhận L-XY, sửa dx −0,35, dy +0,35. lo2: không có lỗi lô | lo1: cam01 thấy box s01f59:p30 và s03f49:p44 lệch khỏi xe khoảng 0,5 m; cam09 thấy xe máy s04f15:p3 lệch mép box. Dò mịn 0,05 m ra (−0,35; +0,35). lo2: 2 box OK, s05f28:p15 là ô tô con bị gán Truck (E4) | lo1: vòng 3 xác minh trên box khác. lo2: ghi E4 vào TK-4 |
| Lô của tôi ở vòng 3 (lo6) | Phép dz −0,45 đạt | s03f57:p9 (Car) và s01f56:p8 (Cyclist): đáy chạm mặt đường. Sau sửa base−ground Car 0,063, Cyclist 0,105 (lô khác 0,079 / 0,116) | QC lo6 tôi chấm 8/9 là E6, ví dụ s01f56:p18 vẫn có base−ground 0,88 sau sửa. Đó là box ma, không phải z sửa thiếu, nên ghi TK-1 |
| Một cảnh báo của script mà tôi cho là nhầm | Với `MIN_N = 10`, Pedestrian lo5 bị cờ L-SIZE | Pedestrian lo5 chỉ có 10 box, l = 0,98, 20% trong Bảng 4.3. Car và Cyclist lo5 đều bình thường | Nâng `MIN_N` lên 12 (kế hoạch gốc 15), ghi vào mục thay đổi của `audit_plan.md` |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo1 s05f39:p32 (Car) | Kích thước 4,90 × 1,87 × 1,87 nằm trong Bảng 4.3 ±15% nên script không cờ. Camera cam01 thấy rõ xe buýt vàng | Đổi class thành Bus và kéo dài box. `fix_lot.py` không đổi class được, nên ghi TK-4 để sửa tay trên CVAT |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: Lật cả class Cyclist ở lo3 làm sai s05f24:p30 (1/7 box đã mở). Lần sau tôi sẽ chỉ lật box ngược luồng và có xác nhận camera, không lật cả class.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?**
   Lô tôi đọc ở vòng 1 là **lo3, mã L-YAW**. `batch_rule_yaw` đếm box đi ngược luật đi bên phải:
   - Cyclist lo3: 10/12 = 0,833.
   - Car cùng lô: 24/81 = 0,296.
   - Cyclist ở 5 lô khác: 0,353.

   Chỉ một class lệch hẳn, còn class kia cùng lô bình thường. Vì vậy đây là lỗi cả class (hướng bị lật π), không phải xe đi ngược chiều thật.
   Lỗi một box thì khác: QC thấy 2 Car lo3 quay ngược (s03f14:p12, p19, mã E1). Tỉ lệ Car ngược của lo3 (0,296) vẫn nằm trong khoảng của các lô khác (0,19–0,35), nên chỉ cần sửa tay 2 box đó.
   Cách xác minh: chạy `python src/batch_checks.py data --out r.json`, xem lô lo3, đọc `cyclist_against_traffic` và `car_against_traffic`.

2. **Sau một phép sửa, bằng chứng nào cho giữ hay hoàn tác?**
   Ở vòng 2, tôi sửa lo1 bằng dx −0,35, dy +0,35. `best_shift` của Car từ (−0,4; +0,3) với 45,9% điểm thêm về (0; 0) với 0%, Cyclist từ 72% về 0%.
   Nhưng sau khi sửa, bản đầu của `batch_rule_z` lại cờ L-Z cho Cyclist lo1: base−ground 0,314 so với lô khác 0,105. Tôi đã cân nhắc hoàn tác phép dịch, rồi quyết định giữ:
   - Đáy − điểm thấp nhất của Cyclist gần như không đổi (−0,085 trước, −0,077 sau; lô khác −0,091), tức đáy box vẫn nằm đúng trên vật.
   - base−ground cao vì xe đỗ trên vỉa hè, còn vòng đất 0–4 m lấy cả mặt đường thấp hơn.

   Vì vậy tôi sửa quy tắc (thêm điều kiện điểm thấp nhất) chứ không hoàn tác phép dịch.
   Box dùng để xác minh khác với 3 box tôi dùng để chọn phép dịch (s01f59:p30, s03f49:p44, s04f15:p3): ở vòng 3, P3 mở s01f59:p8, box trùm đúng xe.

3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?**
   `qc_sample.py draw` lấy hết 7 box của lô đó và bù box từ lô khác cho đủ 60. Quyết định là **Hold**. Trong `ket-qua/diagnosis.json`, mục lô đó ghi `"verdict": "Hold"`, `"qc_shortfall"` (vì sao thiếu box) và `root_cause`.
   `python -m labkit --checkpoint lock` kiểm đúng điều này: lô dưới 8 box mà không Hold hoặc thiếu `qc_shortfall` thì báo lỗi. Sau phản biện cũng không được đổi lô đó bằng `verdict_revised.json`.
