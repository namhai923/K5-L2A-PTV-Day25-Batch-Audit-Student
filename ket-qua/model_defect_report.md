# Báo cáo lỗi model · Nhóm PTV

## 1. Tóm tắt

4/6 lô có lỗi cả lô, mỗi lô một kiểu:
- **lo1 L-XY**: mọi box lệch khoảng (+0,35; −0,35) m.
- **lo3 L-YAW**: Cyclist quay ngược 180°.
- **lo4 L-SIZE**: Car bị co còn khoảng 0,87 lần.
- **lo6 L-Z**: mọi box nổi lên khoảng +0,45 m.

Nhóm sửa mỗi lô bằng một phép biến đổi (`fix_lot.py`). Sau sửa `batch_report_sau_sua.json` không còn cảnh báo. lo2 và lo5 không có lỗi cả lô.

Ngoài ra có hai lỗi **chung của model PointPillars** ở cả 5 lô có score:
- Box ma trong bụi cây, hàng rào: QC thấy 30/50 box ở 5 lô này.
- Một box Car nằm trên chính xe thu dữ liệu ở mỗi frame: 30 box.

lo2 (khác nguồn, không có score) cũng có 1 box ego. Nhóm đã xóa 31 box ego. Box ma trong cây thì để lại cho người gán vì không lọc được bằng quy tắc an toàn.

## 2. Lỗi theo class × khoảng cách × batch

Nguồn: `flags.csv` (quy tắc box trên **pre-label gốc**, box trong 50 m). Mỗi ô ghi: `số box / %E2 (đáy lệch đất > 0,3 m) / %E3 (ngoài Bảng 4.3 ±15%) / %E6 (< 5 điểm)`.

| Batch | Class | < 15 m | 15–30 m | 30–50 m | Nguồn số |
|---|---|---:|---:|---:|---|
| lo1 | Car | 29 / 31 / 0 / 7 | 55 / 33 / 2 / 11 | 57 / 40 / 0 / 7 | flags.csv |
| lo1 | Cyclist | 9 / 78 / 0 / 0 | 35 / 60 / 0 / 6 | 25 / 28 / 0 / 8 | flags.csv |
| lo2 | Car | 17 / 6 / 0 / 0 | 17 / 18 / 0 / 0 | 27 / 11 / 4 / 0 | flags.csv |
| lo2 | Cyclist | 3 / 0 / 0 / 0 | 16 / 25 / 25 / 0 | 11 / 9 / 36 / 0 | flags.csv |
| lo3 | Car | 31 / 10 / 3 / 0 | 43 / 12 / 0 / 5 | 64 / 34 / 0 / 3 | flags.csv |
| lo3 | Cyclist | 9 / 44 / 0 / 0 | 15 / 33 / 0 / 0 | 14 / 43 / 0 / 0 | flags.csv |
| lo4 | Car | 28 / 36 / **54** / 0 | 51 / 27 / **35** / 8 | 56 / 21 / **27** / 9 | flags.csv |
| lo4 | Cyclist | 4 / 75 / 0 / 0 | 16 / 62 / 0 / 0 | 10 / 10 / 0 / 0 | flags.csv |
| lo5 | Car | 29 / 28 / 0 / 0 | 36 / 36 / 0 / 22 | 58 / 26 / 0 / 3 | flags.csv |
| lo5 | Cyclist | 4 / 75 / 0 / 0 | 24 / 38 / 0 / 0 | 21 / 29 / 0 / 0 | flags.csv |
| lo6 | Car | 32 / **91** / 0 / 3 | 51 / **63** / 0 / 6 | 45 / **67** / 0 / 9 | flags.csv |
| lo6 | Cyclist | 9 / **100** / 0 / 0 | 31 / **81** / 0 / 0 | 19 / 32 / 0 / 0 | flags.csv |
| lo1–lo6 | Pedestrian | 6 box | 22 box | 21 box | E2 33–100%, mẫu nhỏ, không kết luận |

Đọc bảng:
- lo6 có E2 cao ở mọi khoảng cách. Đó là L-Z: dịch đều nên không phụ thuộc khoảng cách.
- lo4 có E3 cao nhất ở gần (< 15 m: 54%). Ở xa, tia LiDAR thưa nên box co ít bị lộ hơn.
- E2 ở các lô "sạch" vẫn 10–40% vì vòng mặt đất lấy cả vỉa hè. Ngưỡng 0,3 m của quy tắc box quá chặt cho cảnh đô thị.
- L-XY (lo1) và L-YAW (lo3) không hiện trong mã E2/E3/E6. Phải dùng quy tắc cả lô (`batch_rule_xy`, `batch_rule_yaw`).

QC trên **tệp cuối** (`qc.csv`, 60 box, xem bằng camera), theo khoảng cách:

| Batch | n | < 15 m | 15–30 m | 30–50 m | Mã lặp nhiều nhất |
|---|---:|---|---|---|---|
| lo1 | 9 | 2: 2 OK | 4: 3 E6, 1 OK | 3: 2 E6, 1 OK | E6 5/9 |
| lo2 | 10 | 5: 4 OK, 1 E4 | 4: 2 OK, 1 E4, 1 E6 | 1: 1 OK | E4 2/10 |
| lo3 | 11 | 1: 1 OK | 4: 2 E6, 1 E1, 1 OK | 6: 4 E6, 1 E1, 1 E7 | E6 6/11 |
| lo4 | 12 | 1: 1 E4 | 5: 3 E6, 2 OK | 6: 3 E6, 2 E7, 1 OK | E6 6/12 |
| lo5 | 9 | 1: 1 E6 | 6: 4 E6, 2 E7 | 2: 2 OK | E6 5/9 |
| lo6 | 9 | 0 | 4: 4 E6 | 5: 4 E6, 1 OK | E6 8/9 |

Box ma tập trung ở 15–50 m (29/30 E6 của 5 lô PointPillars). Gần xe (< 15 m) gần như chỉ có OK hoặc sai class.

**Kiểm lại sau khi xem CVAT (task fixed 71–76).** Trên CVAT thấy lo1 còn vài box hơi lệch xe và lo4 còn vài Car nhỏ hơn xe. Nhóm đo trên Car < 30 m có ≥ 100 điểm ở tệp cuối, so với các lô không bị cài lỗi đó:

| Lô | Car lệch > 0,3 m (dịch từng box) | Car dài < 3,8 m | extent/box (dài, rộng, cao) |
|---|---|---|---|
| lo1 | 25/45 (56%) | 9% | 0,98 / 1,07 / 1,05 |
| lo3 | 30/54 (56%) | 22% | 0,96 / 1,09 / 1,04 |
| lo4 | 21/53 (40%) | 25% | 0,97 / 1,09 / 1,07 |
| lo5 | 27/46 (59%) | 11% | 0,98 / 1,17 / 1,15 |
| lo6 | 21/44 (48%) | 16% | 0,94 / 1,08 / 1,09 |
| lo2 | 9/28 (32%) | 4% | 0,99 / 1,01 / 1,06 |

Lệch lẻ ở lo1 (56%) bằng lo3 và lo5, nơi không có lỗi XY. Car ngắn ở lo4 (25%) ngang lo3 (22%). Extent/box của lo4 nằm trong khoảng các lô khác. Như vậy phần còn lại là sai số tự nhiên của PointPillars (Car ngắn hơn chuẩn khoảng 0,4 m ở mọi lô), không phải phép sửa thiếu. Nhóm giữ nguyên dx/dy của lo1 và hệ số 1,15 của lo4. Cách đo "dịch từng box" khá nhiễu nên tỉ lệ tuyệt đối chỉ dùng để so giữa các lô.

## 3. Nguyên nhân gốc

| Batch | Nguyên nhân (nhãn / model / cảm biến / quy trình) | Bằng chứng |
|---|---|---|
| lo1 | quy trình | Mọi class dịch cùng một vector (Car (−0,4; +0,3), Cyclist (−0,4; +0,4)), tức sai khi ghép/xuất tọa độ cả lô, không phải model đoán sai từng box. Sau dịch ngược, best_shift = (0; 0) ở mọi class |
| lo3 | quy trình | Chỉ Cyclist ngược (83% ngược luồng), Car cùng lô bình thường (30%). Lật đúng π cho cả class khớp camera ở 6/7 box xem. Kiểu lỗi quy ước góc theo class khi chuyển định dạng |
| lo4 | quy trình | Chỉ Car co đều khoảng 0,87 lần cả 3 chiều, đáy giữ nguyên. Cyclist cùng lô bình thường. Kiểu nhân hệ số kích thước sai cho một class |
| lo6 | cảm biến | Mọi class nổi cùng khoảng +0,45 m (Car 0,518, Cyclist 0,555, Ped 0,873 so với ~0,08–0,12). Kiểu sai chiều cao gắn LiDAR / extrinsic z của lô thu |
| lo1–lo6 (box ma, box ego) | model | Lặp ở mọi lô PointPillars với tỉ lệ tương tự: E6 trong QC 5/9, 6/11, 6/12, 5/9, 8/9. Box ego 5–7 mỗi lô, đúng 1/frame. Model không lọc điểm thân xe ego và nhầm tán cây/hàng rào với Car/Cyclist ở score thấp |
| lo2, lo5 | — (không có lỗi cả lô) | Không quy tắc nào vượt ngưỡng; QC chỉ thấy lỗi lẻ |

## 4. So với Day 24

Nguồn Day 24 của nhóm: `member_report_v1.md`, `audit_log_r1.csv` và `gold_report.md` (repo Day 24), cùng phép đo T1 trên frame s02f40 (`prelabel_report.md`).

| Mã | Day 24 (người gán, sửa pre-label) | Day 25 (model, 6 lô) | Nhận xét |
|---|---|---|---|
| E3 kích thước | lỗi nhiều nhất: 15/41 dòng audit vòng 1. Điểm yếu cá nhân của P4 và P5 khi làm K1 là bỏ lọt E3 (3/6 và 6/7 lỗi bỏ lọt) | lo4 L-SIZE: mọi Car nhỏ đi khoảng 13%. Ở mọi lô Car vẫn ngắn hơn chuẩn khoảng 0,4 m | Cùng điểm yếu: người kiểm khó thấy box nhỏ hơn xe nếu không so Bảng 4.3. Day 25 script so được cả lô với peers, nên bắt được thứ Day 24 bỏ lọt |
| E2 đáy | 7 dòng vòng 1. P1 bỏ lọt E2 2/5 khi làm K1 | lo6 L-Z: cả lô lệch +0,45 m. Ở T1, p10 lơ lửng 0,42 m | Day 24 lệch lẻ từng box, phải sửa tay. Day 25 lệch cùng một giá trị, `--dz` sửa một lần |
| E1 hướng | 7 dòng vòng 1, gồm Car 8986 quay ngược 179°: tác giả bỏ qua, K1 mới bắt | lo3 L-YAW: 83% Cyclist ngược chiều | Cùng nguyên nhân: LiDAR không cho biết đầu–đuôi, phải xem camera. `checks.py` Day 24 không có luật hướng; Day 25 thêm luật so với chiều xe chạy |
| E6 box ma | trong 30 m pre-label có 270 box, v1 còn 223: 47 box bị xóa, chủ yếu trên cây, cột, rào | E6 chiếm 30/50 mẫu QC của 5 lô PointPillars, 29/30 nằm ở 15–50 m | Lỗi riêng của model, lặp ở cả hai ngày. Day 24 đã thấy nhưng chưa đo thành tỉ lệ |
| E4 lớp | L3 #9173 (xe tải nhỏ ghi Car) còn sai trong v1 vì R-PTV-05 chỉ xét kích thước | lo2: SUV gán Truck | Cả người lẫn model nhầm Car/Truck ở xe 4,5–5,3 m; quy tắc chỉ theo kích thước không đủ |

Kết luận: các mã lỗi cả lô Day 25 (E3, E2, E1) trùng đúng ba mã nhóm mắc nhiều nhất ở Day 24. Khác biệt là Day 24 lỗi rải rác từng box, phải sửa tay; Day 25 lỗi đồng loạt nên một phép sửa cả lô xử lý được. Điểm yếu Day 24 vẫn còn: nhóm chưa tự kiểm được hướng đầu–đuôi và E6 nếu không mở camera.

## 5. Chưa xem

- Box ngoài 50 m: script và QC đều bỏ qua.
- Pedestrian (49 box trong 50 m ở cả 6 lô) và Truck/Bus (chỉ lo2, 12 box): quá ít để kết luận lỗi cả lô. Mới mở 1 Pedestrian ở vòng 3.
- E5 (thiếu box): không có nhãn chuẩn nên chưa đếm vật bị bỏ sót, chỉ thấy ngẫu nhiên khi xem camera.
- E8 (cờ occluded): pre-label không có cờ này, chưa kiểm.
- Hệ số co giãn lo4 dùng chung 1,15 cho 3 chiều. Ước lượng từng chiều là 1,14 / 1,12–1,17 / 1,12–1,17, chưa tách riêng.
- Box ma trong bụi cây: chưa xóa vì không có quy tắc phân biệt an toàn. Xóa nhầm vật thật tốn 1 công (thêm lại), giữ box ma chỉ tốn 0,3.
