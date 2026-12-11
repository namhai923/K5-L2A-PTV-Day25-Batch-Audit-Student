# Báo cáo cá nhân · Day 25 · P4

- MSSV: 03154 (đầy đủ: 2A202603154) · Họ tên: Hà Tiến Trịnh · Mã vai: P4
- Phần việc: rút và chấm QC 60 box (`qc.csv`), `decision.md`

## Phiếu cá nhân

| Phần | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Cần xem thêm gì, làm gì tiếp |
| --- | --- | --- | --- |
| T1 · Frame đo mốc đối chiếu | Tin model ở Car < 30 m, score ≥ 0,85, trên 150 điểm và đáy chạm nền. Không tin box score < 0,8 hoặc box xa dưới 100 điểm | 5 box bị xóa đều có score ≤ 0,79 (p11 0,50, p10 0,57, p8 0,68, p6 0,79). 3 box tin (p1, p2, p3) có score ≥ 0,89. Riêng p5 score 0,82 nhưng chỉ 78 điểm ở 35 m, và bị quay ngược 179° | Khi QC, ưu tiên mở camera với box score thấp, ở xa, ít điểm. Score cao không đảm bảo đúng hướng |
| Lô của tôi ở vòng 1 (lo5) | L-NONE, dự kiến Release | Không quy tắc nào vượt ngưỡng; best_shift (0; 0); Car trong Bảng 4.3 69% (lô khác 53%). Pedestrian base−ground 0,494 nhưng chỉ có 10 box | Vòng 2 (P5) mở ngẫu nhiên vài box lo5 để chắc không bỏ sót |
| Lô của tôi ở vòng 2 (lo4) | Xác nhận L-SIZE, sửa Car × 1,15, giữ đáy | cam09: s02f27:p17 nhỏ hơn xe Audi rõ rệt; cam01: s05f09:p6 hụt cả dài lẫn cao; cam08: xe MPV s05f09:p5 vượt box, sau × 1,15 trùm đủ. s02f06:p33 là bụi cây (E6) | Hệ số từng chiều 1,14 và 1,12–1,17, chọn chung 1,15. Vòng 3 xác minh trên box khác |
| Lô của tôi ở vòng 3 (lo3) | Phép lật π cho Cyclist đạt | s03f45:p10: xe máy đi cùng chiều, mũi tên mới đúng; s03f45:p34: đi về +x trên cam08, đúng; s04f59:p14: bên trái đường đi −x, đúng luật. Tỉ lệ ngược luồng 0,833 → 0,167 | QC lo3 tôi chấm có 2 Car ngược lẻ (s03f14:p12, p19, E1 nặng). Tỉ lệ Car ngược 0,296 ngang lô khác nên không phải lỗi lô, ghi vào phiếu |
| Một cảnh báo của script mà tôi cho là nhầm | `qc_sample.py summary` gợi ý Rework cho lo1, lo3, lo4, lo5, lo6 | E6 vượt 30% mẫu (5/9, 6/11, 6/12, 5/9, 8/9), nhưng lặp ở cả 5 lô PointPillars, kể cả lo5 không có lỗi cả lô nào | Không theo gợi ý; Release theo luật README. Ghi box ma vào TK-1 và giải thích trong `decision.md` |
| Một box tôi định giữ nguyên nhưng xem kỹ lại phải sửa | lo3 s03f14:p19 (Car) | Car lo3 không bị cờ hướng và box có kích thước bình thường, nên tôi định giữ. Trên cam09, xe đỏ bám sau chạy về +x, trong khi box có yaw 179° | Lật hướng box này trên CVAT (E1 nặng). Chỉ sửa lẻ, không lật cả class Car |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: Tôi chấm E6 bằng ảnh camera có chiếu box, chỉ đối chiếu lại một phần trên CVAT. Tôi vẫn còn phân vân vài box trong bụi cây có thể là xe đạp đỗ thật. Release vẫn đúng vì E6 lặp ở mọi lô.

## Exit ticket

1. **Lỗi cả lô khác lỗi một box thế nào?**
   Lô tôi đọc ở vòng 1 là **lo5, mã L-NONE**. Script không cờ quy tắc nào. Có một dấu hiệu dễ nhầm: Pedestrian base−ground 0,494 m (lô khác 0,125). Nhưng mẫu chỉ có n = 10, dưới mức 12 box để bỏ phiếu, và đáy − điểm thấp nhất là −0,245, tức đáy không hề nổi. Đó là người đứng trên vỉa hè.
   Với vai QC, tôi thấy chỗ dễ nhầm nhất là box ma: E6 có 5/9 box QC ở lo5. Số này nhiều nhưng không phải lỗi lô, vì lo1 cũng 5/9, lo3 6/11, lo4 6/12, lo6 8/9. Mỗi box ma nằm ở một chỗ khác nhau (bụi cây, dải phân cách), không có một phép sửa chung, nên đây là lỗi model ở từng box (TK-1). Lỗi cả lô phải lệch so với các lô khác của cùng model.
   Cách xác minh: đếm `code = E6` theo `lot` trong `ket-qua/qc.csv`, và đọc `pedestrian_n` = 10 của lo5 trong `batch_report.json`.

2. **Sau một phép sửa, bằng chứng nào cho giữ hay hoàn tác?**
   Lần rút QC đầu tiên, tôi gặp lo5 s01f18:p16 (tâm (1,3; 0,1) m, 213 điểm) và s01f40:p18 (tâm (0,3; 0,4) m, 472 điểm). Cả hai không chiếu được lên camera nào, tức đang nằm trên chính xe ego. Nhóm xóa mọi box có |x| < 2,5 m và |y| < 1,5 m.
   - Trước: 31 box trong vùng này ở 6 lô (gần như 1 box mỗi frame).
   - Sau: 0 box.

   Tôi giữ phép xóa vì các box này chứa 213–472 điểm của thân xe ego, không phải vật thật. Điều kiện hoàn tác: có box nào trong vùng đó chiếu lên camera thấy xe thật thì trả box đó lại, vì xóa nhầm vật thật tốn 1 công còn giữ box ma chỉ tốn 0,3.
   Xác minh trên box khác 2 box tôi đã dùng: frame lo6 s04f47 từng có 2 box ego (p11, p15 theo pre-label gốc). Trong `lo6_fixed.json`, frame này không còn box nào có |x| < 2,5 m và |y| < 1,5 m. Đếm cả 6 tệp `lo<n>_fixed.json` cũng ra 0 box trong vùng này, và 60 box QC rút lại trên tệp cuối không gặp box ego nào.

3. **Lô sau sửa chỉ còn 7 box đủ điều kiện QC?**
   `qc_sample.py draw` lấy đủ 7 box của lô đó và tự bù box từ lô khác để tổng vẫn là 60. Tôi vẫn chấm hết 7 box đó. Quyết định là **Hold**, vì 7 box chưa đạt mức tối thiểu 8 để kết luận lô tốt.
   Ghi `"verdict": "Hold"`, `"qc_shortfall"` và `root_cause` vào mục lô đó trong `ket-qua/diagnosis.json`. Ở `decision.md`, ghi số box thực tế của lô đó trong dòng số box QC từng lô.
