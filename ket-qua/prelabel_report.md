# Pre-label có tiết kiệm công không · Nhóm PTV

Frame Day 24 đã đo: `s02f40`, frame đầu tiên của phần việc L1 ở Day 24 (`local/frames_L1.txt` của repo Day 24). Ba tệp dùng để so:

- **Pre-label:** `local/t1_pre.csv`. Đây là PointPillars Day 14 của nhóm (`pre_L1.csv` Day 24, cùng `pp_L1.json`), có 12 box ở frame này.
- **Bản sửa:** `local/t1_final.csv`. Đây là lượt tác giả sửa pre-label ở Day 24, snapshot `r1_L1_T.csv`, tác giả P1. Nhóm không sửa lại frame này trên CVAT hôm nay mà dùng lượt sửa đầu tiên của chính nhóm trên đúng pre-label đó.
- **Day 24 v1:** `local/day24_v1.csv`. Đây là bản khóa cuối Day 24, `r2_L1_K2.csv`, sau hai vòng tác giả → K1 → K2.

```sh
python scripts/prelabel.py cost local/t1_pre.csv local/t1_final.csv --frame s02f40
python scripts/prelabel.py cost local/t1_pre.csv local/day24_v1.csv --frame s02f40
python scripts/prelabel.py cost local/t1_final.csv local/day24_v1.csv --frame s02f40
```

| So sánh | Giữ nguyên | Sửa | Xóa | Thêm | Công sửa (0,3·xóa + 1·thêm + 0,5·sửa) |
|---|---:|---:|---:|---:|---:|
| pre-label → bản sửa | 7 | 0 | 5 | 1 | 2,5 |
| pre-label → Day 24 v1 | 6 | 1 | 5 | 1 | 3,0 |
| bản sửa → Day 24 v1 | 7 | 1 | 0 | 0 | 0,5 |

Vẽ mới toàn bộ Day 24 v1 tốn 8 công (1 × 8 box). Sửa pre-label tốn 2,5 công, tiết kiệm (8 − 2,5) / 8 = **69%**. Tính đến bản v1 thì tốn 3,0 công, tiết kiệm 62%.

**Cách đọc:**
- 5 trong 12 box pre-label bị xóa, chiếm 1,5 trong 2,5 công. Các box này (p6, p8–p11) nằm cách xe 15–25 m. Ngay lượt tác giả Day 24 đã xóa chúng; `audit_log` Day 24 không ghi lý do từng box, nhưng p10 có đáy cao hơn nền 0,42 m.
- Công "thêm" là một Car ở 36,5 m bị model bỏ sót (E5, id 9362).
- Bản sửa còn cách v1 một lần sửa: Car 8986 (p5) bị quay ngược 179° (E1, nặng) và thấp hơn xe khoảng 0,27 m. Tác giả không thấy lỗi này, K1 vòng 1 bắt được (`audit_log_r1.csv` Day 24).

**Một lỗi `checks.py` Day 24 bắt được.** Đây là luật R_DAY (E2) trên p10. Box có đáy ở −0,89 m trong khi nền quanh box ở −1,31 m, tức lơ lửng 0,42 m. Box này đã bị xóa ở v1. `checks.py` gắn 11 cờ trên 12 box của frame (`python ket-qua/checks.py t1_pre.csv --data-vf Data-VF`, chạy ở repo Day 24).

**Một lỗi nó bỏ sót.** p5 quay ngược đầu (E1). `checks.py` chỉ gắn R_DAY cho p5, không có luật nào bắt hướng đầu–đuôi. Nó cũng không thể bắt Car bị thiếu ở 36,5 m (E5), vì script chỉ soát box đang có.

## 3 box tôi tin

| Frame | box_id | Class | pp_score | Vì sao tin |
|---|---|---|---|---|
| s02f40 | p2 | Car | 0,92 | 18 m, 719 điểm, đáy cách nền 0,13 m, 4,52 × 1,82 × 1,44 m nằm trong Bảng 4.3. v1 giữ, chỉ nới rộng/cao khoảng 0,1 m |
| s02f40 | p3 | Car | 0,89 | 24 m, 227 điểm, đáy cách nền 0,07 m. v1 giữ nguyên hoàn toàn |
| s02f40 | p1 | Car | 0,94 | 29 m, 168 điểm, kích thước đúng Car. v1 chỉ hạ đáy 0,09 m |

## 3 box tôi không tin

| Frame | box_id | Class | pp_score | Vì sao không tin |
|---|---|---|---|---|
| s02f40 | p11 | Cyclist | 0,50 | score 0,50, thấp nhất frame (cùng Pedestrian p12), 21 m. v1 xóa |
| s02f40 | p10 | Car | 0,57 | đáy lơ lửng 0,42 m trên nền, 3,64 m (ngắn). v1 xóa |
| s02f40 | p5 | Car | 0,82 | score cao nhưng chỉ 78 điểm ở 35 m, đáy lệch nền 0,25 m. v1 lật 179° và nâng chiều cao. Score cao không đảm bảo đúng hướng |

Tôi tin model ở **Car gần hoặc vừa (< 30 m), score ≥ 0,85, có trên 150 điểm và đáy chạm nền**. Cả 3 box như vậy ở frame này đều được v1 giữ. Tôi không tin model ở **box score < 0,8** (3/4 box score < 0,6 bị xóa là p9, p10, p11; thêm p6 0,79 và p8 0,68 cũng bị xóa) và ở **box xa dưới 100 điểm**: hướng đầu–đuôi không đáng tin dù score cao. Điều này khớp với 6 lô hôm nay: box ma tập trung ở Cyclist/Car score thấp, 15–50 m (`model_defect_report.md` mục 2).
