# Báo cáo cá nhân · Day 25 · P1

- MSSV: 03037 (đầy đủ: 2A202603037) · Họ tên: Nguyễn An Phú · Mã vai: P1
- Phần việc: kế hoạch, luật quyết định, nguyên nhân gốc

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | s02f40: sửa pre-label tốn 2,5 công, vẽ mới tốn 8 công, tiết kiệm 69%. Tính đến bản Day 24 v1 thì 3,0 công, tiết kiệm 62% | 5 box bị xóa chiếm 1,5/2,5 công; 1 Car bị model bỏ sót ở 36,5 m tốn 1 công thêm. Car p5 phải lật 179° ở v1: lượt tác giả Day 24 (của tôi) không thấy, K1 mới bắt | Box xa, ít điểm phải xem camera để kiểm đầu–đuôi. Đề nghị nhóm có luật hướng trong `batch_checks.py` |
| Lô của tôi ở vòng 1 (lo1, lo2) | lo1: nghi L-XY cả lô. lo2: L-NONE | lo1: best_shift Car (−0,4; +0,3) gom thêm 45,9% điểm, Cyclist (−0,4; +0,4) thêm 72%; 5 lô còn lại (0; 0). lo2: Car 4,39 × 1,83 × 1,56 khác 5 lô kia nhưng khớp Car VF 4,42 × 1,80 × 1,55 | lo1: vòng 2 mở box trên camera để xác nhận hướng dịch. lo2: khác nguồn pre-label, không đem kích thước so với peers |
| Lô của tôi ở vòng 2 (lo6) | Xác nhận L-Z cả lô, sửa dz −0,45 | s01f43:p30 (cam05): đáy cao hơn bánh xe khoảng 0,45 m; s01f56:p11 và s01f43:p6 lơ lửng. Car base−ground 0,518 so với lô khác 0,079; script gợi ý dz −0,44 | Vòng 3 xác minh trên box khác. Kiểm đáy − điểm thấp nhất sau sửa không xuống dưới −0,40 |
| Lô của tôi ở vòng 3 (lo5) | Không có lỗi cả lô, giữ Release | s04f13:p17: van trắng, box khớp. s01f40:p38: box Cyclist đè lên nắp capo ô tô (E6). QC lo5 tôi chấm: 5/9 E6, 2 E7, 2 OK | E6 cũng 50–90% ở các lô PointPillars khác, nên ghi vào TK-1, không coi là lỗi lô |
| Một cảnh báo của script mà tôi cho là nhầm | Quy tắc mẫu `batch_rule_base` cờ L-Z ở lo1 | Cờ do Cyclist: đáy tuyệt đối −1,18 so với REF_BASE −1,56. Car lo1 base−ground 0,068 (lô khác 0,091) bình thường; lỗi thật của lo1 là lệch XY | Bỏ đáy tuyệt đối, đo theo mặt đất quanh box và điểm thấp nhất, cần ≥ 12 box (P2 sửa) |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo5 s01f40:p38 (Cyclist) | Trên LiDAR có cụm điểm sát một ô tô, tưởng xe máy đỗ cạnh xe. Camera cho thấy box nằm trên nắp capo, các điểm là của chính ô tô | Xóa (E6), ghi vào nhóm box ma TK-1 |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: lo6 dz −0,45 có thể hơi nhiều. Sau sửa, đáy − điểm thấp nhất của Car là −0,081, sâu hơn lô khác (−0,015). Tôi vẫn giữ vì base−ground 0,063 đã ngang lô khác (0,079), nhưng có lẽ dz −0,40 là đủ.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?**
   Lỗi một box chỉ nằm ở box đó, box bên cạnh vẫn đúng. Ví dụ lo1 s05f39:p32 là xe buýt bị gán Car (E4): không có phép biến đổi chung nào sửa được, phải sửa tay. Lỗi cả lô thì mọi box cùng lệch một kiểu, nên đo được bằng thống kê cả lô và một phép sửa là hết.
   Lô tôi đọc ở vòng 1 là **lo1, mã L-XY**. Dò lưới dịch box, Car dịch (−0,4; +0,3) m thì gom thêm 45,9% điểm LiDAR, Cyclist dịch (−0,4; +0,4) m thêm 72%. Ở 5 lô còn lại, phép dịch tốt nhất là (0; 0) hoặc ≤ 0,1 m. Hai class cùng lệch một hướng thì không thể là sai ngẫu nhiên từng box.
   Cách xác minh: mở `ket-qua/batch_report.json`, lô lo1, đọc `car_best_shift` và `cyclist_best_shift`.

2. **Sau một phép sửa, bằng chứng nào cho giữ hay hoàn tác?**
   Ở vòng 2, tôi mở lo6 (s01f43:p30, s01f56:p11, s01f43:p6) và thấy box lơ lửng trên bánh xe, nên chọn dz −0,45.
   - Car base−ground từ 0,518 về 0,063 (lô khác 0,079); Cyclist từ 0,555 về 0,105 (lô khác 0,116), theo `batch_report_sau_sua.json`.
   - Đáy − điểm thấp nhất của Car từ +0,336 về −0,081.
   Tôi giữ phép sửa vì cả hai chỉ số đã về ngang lô khác. Tôi đặt sẵn điều kiện hoàn tác: nếu đáy − điểm thấp nhất xuống dưới −0,40 (box chìm vào vật) thì bỏ. Mức −0,081 vẫn sâu hơn lô khác (−0,015), nên tôi còn phân vân dz −0,40 có đủ không.
   Box dùng để xác minh khác với 3 box tôi đã dùng để chọn dz: ở vòng 3, P2 mở s03f57:p9 (Car) và s01f56:p8 (Cyclist), đáy cả hai chạm mặt đường.

3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?**
   Chọn **Hold**. Luật nhóm cần ít nhất 8 box QC mỗi lô mới tin được kết luận "lô tốt". Với 7 box, nhóm không chứng minh được lô tốt để Release, cũng không có bằng chứng lô còn hỏng để Rework.
   Ghi trong `ket-qua/diagnosis.json`, mục của lô đó: `"verdict": "Hold"`, `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`, và `root_cause`. Phải có `root_cause` vì Hold thiếu trường này chỉ được nửa điểm. Giữ Hold tới lúc nộp.
