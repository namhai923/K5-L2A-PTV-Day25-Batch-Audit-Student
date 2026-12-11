# Quyết định cho 6 batch · Nhóm PTV

Seed QC: `random.seed("PTV")` · lệnh: `python scripts/qc_sample.py draw data --group PTV --fixed ket-qua --out ket-qua/qc.csv` · số box: 60. Mỗi lô ≥ 8: lo1 9, lo2 10, lo3 11, lo4 12, lo5 9, lo6 9. Rút trên tệp cuối `lo1…lo6_fixed.json`, sau khi đã xóa box ego.

Tổng hợp: `python scripts/qc_sample.py summary ket-qua/qc.csv --data data --fixed ket-qua`

| Batch | Quyết định | Lỗi hàng loạt | Số lỗi `chinh` trong mẫu | Số lỗi `nang` | Nguyên nhân gốc | Số liệu |
|---|---|---|---|---:|---|---|
| lo1 | Release | L-XY (đã sửa dx −0,35, dy +0,35) | 5 (E6 ×5) | 0 | quy trình | best_shift Car (−0,4; +0,3) +46% điểm, Cyclist (−0,4; +0,4) +72% → sau sửa (0; 0); không còn cảnh báo |
| lo2 | Release | L-NONE | 3 (E4 ×2, E6 ×1) | 0 | — | không quy tắc nào vượt ngưỡng; Car 4,39 × 1,83 × 1,56 khớp Car VF 4,42 × 1,80 × 1,55; 7/10 QC OK |
| lo3 | Release | L-YAW Cyclist (đã sửa dyaw π) | 7 (E6 ×6, E7 ×1) | 2 (E1 Car lẻ) | quy trình | Cyclist ngược luồng 0,833 → 0,167 (Car 0,296); camera 6/7 box xác nhận |
| lo4 | Release | L-SIZE Car (đã sửa ×1,15, giữ đáy) | 8 (E6 ×6, E7 ×1, E4 ×1) | 0 | quy trình | Car 3,54 × 1,49 × 1,27, trong Bảng 4.3 0% → 4,07 × 1,71 × 1,47, 45%; extent/box về 1,00/0,98/0,97 lần lô khác |
| lo5 | Release | L-NONE | 7 (E6 ×5, E7 ×2) | 0 | — | không quy tắc nào vượt ngưỡng; Pedestrian base−ground 0,494 chỉ n = 10, người đứng vỉa hè |
| lo6 | Release | L-Z (đã sửa dz −0,45) | 8 (E6 ×8) | 0 | cảm biến | base−ground Car 0,518 / Cyclist 0,555 → 0,068 / 0,105 (lô khác 0,079 / 0,116); không còn cảnh báo |

Luật quyết định nhóm dùng: giữ luật trong README, xét trên **tệp đã sửa**.

- Sau sửa, `batch_report_sau_sua.json` không còn cảnh báo ở lô nào. Mọi chỉ số đã về ngang các lô khác, nên không lô nào "vẫn còn lỗi cả lô" → không Rework.
- `qc_sample.py summary` gợi ý **Rework** cho lo1, lo3, lo4, lo5, lo6 vì E6 lặp trên > 30% mẫu (5/9, 6/11, 6/12, 5/9, 8/9). Nhóm **không theo gợi ý này**. Theo README: "các lô khác của cùng model cũng lệch y như vậy → lỗi của model, ghi vào báo cáo lỗi model, lô vẫn Release". Box ma trong bụi cây lặp ở **cả 5 lô PointPillars** với tỉ lệ 50–90%, kể cả lo5 vốn không có cờ cả lô nào. Đây là lỗi model, không phải lỗi riêng của lô nào. Đã ghi ở `model_defect_report.md` và TK-1.
- E1 nặng ở lo3 là 2 **Car** lẻ (s03f14:p12, p19). Car lo3 chỉ 30% ngược luồng (0,296), ngang các lô khác (0,19–0,35), nên không phải lỗi cả lô (ghi phiếu).
- Không lô nào có dưới 8 box QC, nên không cần `qc_shortfall`.
