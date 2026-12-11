# Báo cáo cá nhân · Day 25 · P5

- MSSV: 03205 (đầy đủ: 2A202603205) · Họ tên: Kiều Quang Trường · Mã vai: P5
- Phần việc: đồng hồ, đổi vòng, kiểm tên tệp, slide `present.pdf`

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Có hai kiểu lỗi script không tự xử lý hết: box lơ lửng (bắt được) và vật bị bỏ sót (không bắt được) | p10 có đáy −0,89 trong khi nền −1,31, tức lơ lửng 0,42 m; `checks.py` bắt bằng R_DAY. Car thiếu ở 36,5 m (E5) tốn 1 công thêm, nhưng script chỉ soát box đang có | Lỗi lơ lửng hôm nay xuất hiện ở cả lô (lo6) nên phải đo theo lô. E5 chỉ thấy khi xem camera, nên ghi "chưa kiểm" trên slide |
| Lô của tôi ở vòng 1 (lo6) | Nghi L-Z cả lô | base−ground Car 0,518 (n = 128), Cyclist 0,555 (n = 59), lô khác 0,079 / 0,116. Đáy − điểm thấp nhất +0,336 (lô khác −0,023). Script gợi ý dz −0,44 | Vòng 2 (P1) mở camera xem box có lơ lửng trên bánh xe không |
| Lô của tôi ở vòng 2 (lo5) | Không có lỗi lô, chỉ có lỗi lẻ | s04f58:p22: box khớp. s02f33:p10: Car trên dải phân cách (E6). s05f19:p27: Cyclist trong bụi cây (E6). s04f58:p7: hai người đi bộ sau hàng rào bị gán Cyclist (E4) | So tỉ lệ E6 với lô khác ở bước QC. E4 ghi TK-4 |
| Lô của tôi ở vòng 3 (lo4) | Phép × 1,15 đạt | s04f07:p2: box trùm đủ xe; s04f27:p6: khớp xe đen. Car trong Bảng 4.3 từ 0% lên 46,9% | QC lo4 tôi chấm 12 box: 6 E6, 2 E7, 1 E4, 3 OK, không có E3, tức không còn Car nhỏ hàng loạt |
| Một cảnh báo của script mà tôi cho là nhầm | Dấu hiệu L-XY giả ở lo4 | Trước khi sửa kích thước, Car lo4 best_shift (−0,4; −0,1) gom thêm 20% điểm: box bị co thì dịch hướng nào cũng gom thêm điểm. Cyclist lo4 (0,1; 0) không dịch cùng hướng, nên quy tắc XY (cần ≥ 2 class) không cờ | Sửa kích thước trước rồi mới đọc lại quy tắc dịch: sau × 1,15, Car lo4 về (0; 0) |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo5 s04f58:p7 (Cyclist) | Box nằm sau hàng rào, có điểm LiDAR, nhìn từ trên xuống giống người đi xe đạp. Camera cho thấy đó là hai người đi bộ | Đổi class thành Pedestrian. `fix_lot.py` không đổi class được, nên ghi TK-4 để sửa tay trên CVAT |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: lo5 Pedestrian có base−ground 0,494 nhưng chỉ n = 10, dưới MIN_N. Nhóm mới mở 1 box nên chưa chắc đó là người đứng trên vỉa hè hay lỗi z của riêng class này.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?**
   Lô tôi đọc ở vòng 1 là **lo6, mã L-Z**:
   - Car base−ground 0,518 m (n = 128), lô khác 0,079.
   - Cyclist 0,555 m (n = 59), lô khác 0,116.
   - Đáy Car cao hơn điểm thấp nhất của vật +0,336 m (lô khác −0,023).

   Cả hai class nổi cùng khoảng 0,45 m, nên là lỗi cả lô. Script gợi ý `suggested_dz` = −0,44.
   Để so, lo5 có Pedestrian base−ground 0,494 m, nhìn giống "nổi", nhưng chỉ có 10 box và đáy − điểm thấp nhất là −0,245 (đáy vẫn chạm người). Đó là người đứng trên vỉa hè, tức chỉ là chuyện của vài box chứ không phải lô bị nổi.
   Cách xác minh: trong `ket-qua/batch_report.json`, lô lo6, đọc `car_base_minus_ground`, `car_peer_base_minus_ground` và `suggested_dz`.

2. **Sau một phép sửa, bằng chứng nào cho giữ hay hoàn tác?**
   Ở vòng 3, tôi xác minh lo4 sau phép nhân Car × 1,15 (giữ đáy). Số liệu lấy từ `batch_report_sau_sua.json`:
   - Car nằm trong Bảng 4.3 từ 0% lên 46,9% (lô khác 60,3%).
   - Extent LiDAR/box so với lô khác từ 1,14/1,12/1,12 về 1,00/0,96/0,96.
   - Car base−ground 0,089 (lô khác 0,072), nên giữ đáy không làm box chìm hay nổi.

   Tôi giữ phép sửa vì các chỉ số đã về gần lô khác mà không vượt quá. Nếu extent xuống dưới khoảng 0,90, tức box to hơn vật, thì tôi sẽ đề nghị giảm hệ số.
   Hai box tôi mở để xác minh là s04f07:p2 và s04f27:p6, khác với 3 box P4 dùng để chọn hệ số (s02f27:p17, s05f09:p6, s05f09:p5). Cả hai box mới đều trùm đủ xe trên camera.

3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?**
   Chọn **Hold** và không đổi tới lúc nộp. Trong mục lô đó ở `ket-qua/diagnosis.json`, ghi `"verdict": "Hold"`, `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"` và `root_cause`. Trên slide 4 (bảng quyết định), lô đó ghi Hold kèm lý do thiếu box. Không đưa lô này vào `verdict_revised.json`, vì labkit không cho đổi lô thiếu box QC.
