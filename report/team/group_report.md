# Báo cáo nhóm · Day 25

- **Mã nhóm và level:** PTV · K5-L2A
- **Phân công:** [TEAM.md](../../TEAM.md) (5 người, P1–P5, bảng chia vòng nhóm 5)
- **Ngân sách:** 36/40 lượt mở box (`python scripts/audit_report.py ket-qua/audit_log.csv`); T1 không dùng lượt của 6 lô.

## Bảng 6 batch

| Lô | Chẩn đoán ban đầu (`batch_report.json`) | Bằng chứng chính | Phép sửa giữ lại (`fix_log.csv`) | Sau sửa (`batch_report_sau_sua.json`) | QC (`qc.csv`) | Quyết định |
|---|---|---|---|---|---|---|
| lo1 | **L-XY** (all) | best_shift Car (−0,4; +0,3) +46%, Cyclist (−0,4; +0,4) +72% điểm | dx −0,35, dy +0,35; xóa 6 box ego | L-NONE, shift (0; 0) | 9 box: 4 OK, 5 E6 | Release |
| lo2 | L-NONE | Car 4,39 × 1,83 × 1,56 khớp Car VF; mọi chỉ số trong ngưỡng | xóa 1 box ego | L-NONE | 10 box: 7 OK, 2 E4, 1 E6 | Release |
| lo3 | **L-YAW** (Cyclist) | Cyclist ngược luồng 0,833 (Car 0,296, lô khác 0,353); camera 6/7 | dyaw π cho Cyclist; xóa 7 box ego | L-NONE, ngược luồng 0,167 | 11 box: 2 E1 Car lẻ, 6 E6, 1 E7, 2 OK | Release |
| lo4 | **L-SIZE** (Car) | Car 3,54 × 1,49 × 1,27; trong Bảng 4.3 0%; extent 1,14/1,12/1,12 × lô khác | Car × 1,15 (giữ đáy); xóa 5 box ego | L-NONE, extent 1,00/0,98/0,97 | 12 box: 6 E6, 2 E7, 1 E4, 3 OK | Release |
| lo5 | L-NONE | không quy tắc vượt ngưỡng; Pedestrian nổi nhưng n = 10 | xóa 5 box ego | L-NONE | 9 box: 5 E6, 2 E7, 2 OK | Release |
| lo6 | **L-Z** (all) | base−ground Car 0,518 / Cyclist 0,555 (lô khác 0,079 / 0,116) | dz −0,45; xóa 7 box ego | L-NONE, 0,068 / 0,105 | 9 box: 8 E6, 1 OK | Release |

**Ghi chú về số sau sửa.** Số sau sửa trong bảng trên, `diagnosis.json`, `decision.md` và slide được đo trên bản sửa **trước khi xóa box ego**:
- lo6: Car base−ground 0,068 (n = 128), đáy − điểm thấp nhất −0,11.
- lo4: Car trong Bảng 4.3 45%, extent so với lô khác 1,00/0,98/0,97.

Đo lại trên tệp cuối đã xóa box ego (`batch_report_sau_sua.json`) thì ra:
- lo6: 0,063 (n = 121) và −0,081.
- lo4: 46,9% (lô khác 60,3%) và 1,00/0,96/0,96.

Báo cáo cá nhân dùng bộ số của tệp cuối. Mức chênh nhỏ, không đổi cảnh báo hay quyết định nào.

Dẫn chứng trong [thư mục bài nộp](../../ket-qua/):
- Kế hoạch: `audit_plan.md`
- Script: `script_note.md`, `batch_report.json`, `flags.csv`
- Sửa: `fix_log.csv`, `lo1…lo6_fixed.json`, `batch_report_sau_sua.json`
- Mở box: `audit_log.csv`
- Lỗi model: `model_defect_report.md`, `tickets/TK-1…TK-5.md`
- QC và quyết định: `qc.csv`, `decision.md`, `diagnosis.json`

## Điểm chính

- Script nhóm viết (`src/batch_checks.py`) bắt đúng 4 kiểu lỗi cả lô ở 4 lô khác nhau. Mỗi lô được so với 5 lô còn lại (`ctx.peers`) và với LiDAR.
- Quy tắc mẫu của starter cảnh báo nhầm L-Z ở lo1, lo3, lo4 (do Cyclist/Pedestrian ít box). Nhóm thay bằng quy tắc theo mặt đất + điểm thấp nhất của vật, cần ≥ 12 box.
- Lỗi chung của model (không phải lỗi lô):
  - Box ma trong bụi cây: 30/50 box QC ở lô PointPillars.
  - Box trên chính xe ego: 31 box, đã xóa.
  - Sai class: 6 box.
- QC gợi ý Rework do E6 > 30%, nhưng nhóm chọn Release. Lý do: lỗi lặp y hệt ở mọi lô của cùng model (luật README).

## Kết luận sau phản biện và điều nhóm bỏ sót

Coach không công bố đáp án (dùng làm ground truth để chấm), nên nhóm tự đối chiếu: so kết quả với LiDAR, camera và việc mở lại box trên CVAT (task gốc 65–70, task đã sửa 71–76).

- **Điều tôi bỏ sót:**
  - **lo3:** lật cả class Cyclist làm sai 1/7 box nhóm mở (s05f24:p30 đi ngang, hướng gốc đúng; TK-2). Sửa cả lô cần kèm sửa lẻ trên CVAT.
  - **lo1 và lo4:** trên CVAT vẫn thấy box hơi lệch và Car hơi ngắn. Đo lại thì giống các lô không bị cài lỗi: lệch > 0,3 m ở 56% Car lo1, 56% lo3, 59% lo5; Car < 3,8 m ở 25% lo4, 22% lo3. Đây là sai số chung của model, không phải phép sửa thiếu.
  - **Chưa kiểm:** E5 (vật bị model bỏ sót, chỉ thấy ngẫu nhiên khi xem camera), cờ occluded E8, box ngoài 50 m, Pedestrian và Truck/Bus quá ít box để kết luận.
- **Giữ hay đổi quyết định, vì số liệu nào:** **giữ Release cả 6 lô, không tạo `verdict_revised.json`.**
  - Sau sửa, `batch_report_sau_sua.json` không còn cờ lô nào. Các chỉ số đã về ngang lô khác: lo1 shift (0; 0); lo3 tỉ lệ ngược luồng 0,833 → 0,167; lo4 extent 1,14 → 1,00; lo6 base−ground 0,518 → 0,068.
  - QC gợi ý Rework vì E6. Nhưng E6 cao ngang nhau ở cả 5 lô PointPillars (5/9, 6/11, 6/12, 5/9, 8/9), kể cả lo5 không có lỗi cả lô. Vì vậy đây là lỗi của model (TK-1), Rework lô không sửa được.
