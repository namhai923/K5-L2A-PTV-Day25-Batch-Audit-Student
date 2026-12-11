# Kế hoạch kiểm định · Nhóm PTV

Viết lúc chỉ có `python check_setup.py --data data --counts` (số box theo class, danh sách frame). Mỗi lô 6 frame; Car 61–141 box, Cyclist 30–69, Pedestrian 5–13; chỉ lo2 có Truck (8) và Bus (2) và để trống `pp_score`.

## 1. Giả thuyết (≥ 3, mỗi giả thuyết có cách bác bỏ)

- **H1 (L-Z):** có lô mà cả lô lơ lửng hoặc chìm vì pre-label bị cộng sai z. Đo trung vị (đáy box − mặt đất quanh box) theo class. **Bác bỏ** nếu mọi class có ≥ 12 box đều có |trung vị| ≤ 0,25 m, hoặc nếu đáy box vẫn chạm điểm thấp nhất của vật (−0,40…+0,15 m). Kiểu sau là box đứng trên vỉa hè, không phải lỗi z.
- **H2 (L-SIZE):** có lô mà một class bị co hoặc giãn đều. **Bác bỏ** nếu tỉ lệ box nằm trong Bảng 4.3 của class đó ≥ 30%, và tỉ lệ (độ trải điểm LiDAR / kích thước box) lệch ≤ 12% so với các lô khác ở ít nhất 2 trong 3 chiều.
- **H3 (L-XY):** có lô mà mọi box bị dịch cùng một vector trên mặt bằng. **Bác bỏ** nếu phép dịch (dx, dy) trên lưới ±0,8 m gom nhiều điểm LiDAR nhất có độ dài < 0,25 m, hoặc gom thêm < 10% điểm, hoặc chỉ một class bị dịch (co box cũng làm điểm dồn về một phía).
- **H4 (L-YAW):** có lô mà Cyclist (hoặc Car) bị quay ngược 180°. **Bác bỏ** nếu trong các box nằm dọc đường (yaw cách trục x ≤ 45°, |y| ≤ 15 m), tỉ lệ box đi ngược luật đi bên phải < 65%, hoặc không cao hơn tỉ lệ của Car cùng lô ít nhất 0,30. Đây chỉ là dấu hiệu: phải xem camera ≥ 2 box trước khi lật cả class.
- **H5 (L-NONE, bẫy):** lo2 khác nguồn (không có score, có Truck/Bus) nên kích thước có thể khác 5 lô kia mà không phải lỗi cả lô. **Bác bỏ** "lo2 sạch" nếu lo2 lệch Bảng 4.3 / mặt đất / LiDAR, không chỉ lệch các lô khác.

## 2. Thống kê sẽ tính (script)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
|---|---|---|---|
| Trung vị đáy box (z − h/2) | Car, Cyclist, Pedestrian, Truck, Bus | đáy tham chiếu trong README | \|Δ\| > 0,30 m (chỉ ghi bằng chứng) |
| Trung vị (đáy box − `ctx.ground_z`) | mọi class n ≥ 15 | 0 và trung vị các lô khác | \|Δ\| > 0,25 m |
| Trung vị (đáy box − z phân vị 2% điểm trong box) | mọi class n ≥ 15 | ≈ −0,1 m ở lô thường | > +0,15 m (lơ lửng) hoặc < −0,40 m (chìm) |
| Trung vị dài/rộng/cao, % box trong Bảng 4.3 | mọi class | Bảng 4.3, các lô khác | trong bảng < 30% |
| Độ trải điểm LiDAR / kích thước box | class n ≥ 15 | trung vị các lô khác | lệch > 12% ở ≥ 2 chiều |
| Phép dịch (dx, dy) gom nhiều điểm nhất | class n ≥ 15 | (0, 0) | ≥ 0,25 m và +10% điểm, ≥ 2 class cùng hướng (sai khác ≤ 0,2 m) |
| % box đi ngược luật đi bên phải | Cyclist, Car | Car cùng lô, các lô khác | ≥ 65% và cao hơn Car ≥ 0,30 |
| % Cyclist lệch yaw > 135° so với Car gần nhất trong 8 m | Cyclist | các lô khác | bằng chứng phụ |
| % box theo mã E2/E3/E6 (quy tắc box Day 24) | mọi class | các lô khác | chỉ ghi bằng chứng, không tự cảnh báo |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
|---|---:|---:|---:|---:|---:|
| lo1 | 0 | 4 | 2 | 1 | 7 |
| lo2 | 0 | 3 | 2 | 0 | 5 |
| lo3 | 0 | 4 | 3 | 1 | 8 |
| lo4 | 0 | 4 | 2 | 0 | 6 |
| lo5 | 0 | 3 | 2 | 0 | 5 |
| lo6 | 0 | 4 | 2 | 0 | 6 |
| **Cộng** | 0 | 22 | 13 | 2 + 3 chung | **40** |

(3 lượt dự phòng chung cho lô nào cần thêm bằng chứng. T1 đo trên frame Day 24 nên không tốn lượt của 6 lô.)

Cách rút box: lô bị script cảnh báo: chọn 3–4 box trong class bị cảnh báo, gần (< 25 m), có ≥ 30 điểm LiDAR, rút ngẫu nhiên có seed `random.Random("audit-lo<n>")`. Lô không bị cảnh báo: 3 box ngẫu nhiên cùng điều kiện. Vòng 3 xác minh trên box **khác** box vòng 2.

## 4. Khi nào dừng, khi nào kết luận

- Script cảnh báo một batch: mở tối đa 4 box (3 + 1 dự phòng), xem camera (và LiDAR) để xác nhận trước khi sửa cả batch. Riêng L-YAW cần ≥ 2 box camera thấy rõ hướng đi.
- Coi batch không có lỗi hàng loạt khi không quy tắc nào vượt ngưỡng ở class có ≥ 15 box; vẫn mở ngẫu nhiên 3 box để tránh bỏ sót.
- Kết luận là lỗi hàng loạt khi script vượt ngưỡng ở ít nhất một class đủ box **và** ≥ 2/3 box mở thấy cùng kiểu lỗi, **và** sau phép sửa chỉ số về ngang các lô khác. Nếu sửa làm chỉ số xấu đi thì hoàn tác.
- Lỗi lặp ở **mọi** lô của cùng model (ví dụ box ma) là lỗi model: ghi phiếu, không tính là lỗi cả lô.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

- thay đổi 15:35: thêm điều kiện "đáy box − điểm thấp nhất của vật" vào L-Z vì sau khi sửa lo1, Cyclist lo1 có base−ground 0,314 nhưng đáy vẫn chạm vật (−0,077). Đó là xe đứng trên vỉa hè, không phải lơ lửng.
- thay đổi 15:45: L-YAW dùng thêm tỉ lệ đi ngược luật đi bên phải vì tỉ lệ ngược Car gần nhất (lo3 0,41 so với lo6 0,37) không đủ tách lô.
- thay đổi 16:30: thêm phép xóa box trên chính xe thu dữ liệu (|x| < 2,5 m, |y| < 1,5 m) ở cả 6 lô vì mở QC thấy box Car có 213–472 điểm thân xe ego. Phép này không dùng lượt soi.
- thay đổi 16:30: lo3 dùng 7/8 lượt, lo5 dùng 6/5 lượt (thêm 1 từ dự phòng chung để xem box Cyclist đè lên ô tô). Tổng 36/40.
- thay đổi 15:40: `MIN_N` 15 → 12 vì bộ test tổng hợp của repo (12 Car/lô) không bỏ phiếu được. Đã thử 10: Pedestrian lo5 (n = 10) bị cờ nhầm L-SIZE. Với 12, Pedestrian lo5 vẫn bị chặn, kết quả 6 lô thật không đổi.
- thay đổi 15:40: L-YAW tính box trong làn xe ego (|y| < 1,75 m) là phải đi +x (trước đây y = 0 bị tính ngược luồng). Cyclist lo3 vẫn 10/12 = 0,833; Car lo3 0,272 → 0,296.
