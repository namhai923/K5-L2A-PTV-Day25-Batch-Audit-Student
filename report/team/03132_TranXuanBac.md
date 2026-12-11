# Báo cáo cá nhân · Day 25 · P3

- MSSV: 03132 (đầy đủ: 2A202603132) · Họ tên: Trần Xuân Bắc · Mã vai: P3
- Phần việc: `audit_log.csv`, `fix_log.csv`, ngân sách 36/40, báo cáo lỗi model, phiếu TK-1…TK-5

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | s02f40: giữ 7, sửa 0, xóa 5, thêm 1, tổng 2,5 công. Riêng phần xóa đã chiếm 1,5 công | 5 box bị xóa (p6, p8–p11) đều ở 15–25 m, nhưng `audit_log` Day 24 không ghi lý do từng box, nên không biết box nào là box ma | Ở Day 25, mỗi dòng `audit_log.csv` phải có mã, mức, phạm vi lô/box và ghi chú camera, để tính được công và ngân sách |
| Lô của tôi ở vòng 1 (lo4) | Nghi L-SIZE ở Car | Car trung vị 3,54 × 1,49 × 1,27 (lô khác 4,04 × 1,74 × 1,50). Trong Bảng 4.3 0% (lô khác 57%). Extent LiDAR/box bằng 1,14/1,12/1,12 lần lô khác | Script gợi ý hệ số 1,14 (theo extent) đến 1,17 (theo kích thước lô khác). Giữ đáy vì base−ground 0,091 bình thường. Vòng 2 mở box trên camera |
| Lô của tôi ở vòng 2 (lo3) | Xác nhận Cyclist bị ngược, lật π cả class | cam08: s03f45:p2 (yaw 174°) và s05f24:p9 (184°) có người lái quay về +x; s03f45:p5 quay mặt về camera. 3/4 box ngược. s05f24:p30 đi ngang, hướng gốc 296° có vẻ đúng | Lật cả class sẽ làm p30 sai, nên ghi TK-2 để sửa lẻ. Vòng 3 xác minh trên box khác |
| Lô của tôi ở vòng 3 (lo1, lo2) | lo1: vị trí đã đúng sau phép dịch. lo2: không có lỗi lô | lo1: s01f59:p8 trùm đúng xe tối màu giữa hai xe trắng; s05f39:p13 đúng vị trí nhưng là box ma. lo2: s01f05:p23 khớp xe đối diện; s01f44:p28 là người dắt xe đạp, box Pedestrian đúng | Không hoàn tác phép dịch lo1. Box ma ghi TK-1. Ngân sách sau vòng 3: 36/40 |
| Một cảnh báo của script mà tôi cho là nhầm | Quy tắc mẫu `batch_rule_base` cờ L-Z ở lo3 | Cờ do 7 Pedestrian: đáy −1,73 so với REF_BASE −1,46. Car lo3 base−ground 0,049 (lô khác 0,091) bình thường; lỗi thật của lo3 là hướng Cyclist | Báo P2 chỉ cho class có ≥ 12 box bỏ phiếu và đo theo mặt đất quanh box |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo1 s05f39:p13 (Cyclist) | Tôi mở box này để xác minh phép dịch. Sau sửa nó nằm đúng cụm điểm LiDAR nên định ghi OK, nhưng camera chỉ thấy rặng cây | Ghi E6 (box ma), cần xóa. Đưa vào TK-1 |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: Trên CVAT, lo4 vẫn còn 25% Car ngắn dưới 3,8 m. Tôi đã lo là hệ số 1,15 chưa đủ, nhưng lo3 có 22% nên đây là sai số chung của model. Tôi giữ 1,15 và không tách hệ số theo từng chiều.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?**
   Lô tôi đọc ở vòng 1 là **lo4, mã L-SIZE**. Car trung vị 3,54 × 1,49 × 1,27 m, các lô khác 4,04 × 1,74 × 1,50 m. Tỉ lệ Car nằm trong Bảng 4.3 là 0%, các lô khác 57%. Cyclist cùng lô vẫn bình thường (97% trong bảng). Cả class Car bị co cùng khoảng 0,87 lần, nên là lỗi cả lô và nhân một hệ số là sửa được.
   Lỗi một box thì khác: lo4 s02f06:p33 cũng là "Car" nhỏ (2,88 × 1,42 × 1,20 m), nhưng camera chỉ thấy bụi cây. Đó là box ma (E6): phóng to không cứu được, phải xóa riêng.
   Cách xác minh: trong `ket-qua/batch_report.json`, lô lo4, `car_inside_4_3` = 0,0 còn `car_peer_inside_4_3` = 0,574.

2. **Sau một phép sửa, bằng chứng nào cho giữ hay hoàn tác?**
   Ở vòng 2, tôi mở 4 Cyclist của lo3. 3 box ngược hướng (s03f45:p2, s05f24:p9, s03f45:p5), còn s05f24:p30 đi ngang và hướng gốc 296° có vẻ đúng. Nhóm lật π cả class.
   - Tỉ lệ Cyclist ngược luồng từ 0,833 về 0,167 (lô khác 0,353).
   - Tỉ lệ Cyclist ngược với Car gần nhất từ 0,412 về 0,176 (lô khác 0,20).

   Tôi giữ phép lật vì 3/4 box tôi mở bị ngược và hai chỉ số đã về ngang lô khác. Hoàn tác cả class chỉ để cứu p30 thì 38 Cyclist lại sai hướng, nên tôi ghi p30 vào TK-2 để sửa lẻ.
   Box dùng để xác minh khác với 4 box của tôi: ở vòng 3, P4 mở s03f45:p10, s03f45:p34 và s04f59:p14, cả 3 đúng hướng sau khi lật (`audit_log.csv`, pass 3).

3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?**
   Xem đủ cả 7 box và chọn **Hold**, vì chưa đạt mức tối thiểu 8 box để tin lô đã tốt. Ghi ở ba chỗ:
   - `ket-qua/diagnosis.json`: `"verdict": "Hold"`, `"qc_shortfall": "Còn 7 box trong bán kính 50 m sau sửa"`, kèm `root_cause`.
   - `qc.csv`: đủ 7 dòng của lô đó.
   - `decision.md`: số box thực tế của lô đó.

   Lô này giữ Hold tới lúc nộp.
