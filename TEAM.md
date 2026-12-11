# TEAM · Day 25

- Mã nhóm: PTV
- Lớp: K5-L2A

Mỗi người có một mã vai `P1` … `P5`; dùng đúng mã này trong mọi nhật ký. T4 có 3 vòng, sau mỗi vòng lô chuyển sang người kế tiếp, nên mỗi lô qua 3 người. `lo1` … `lo6` trong bảng là 6 lô; số lô trong ô là lô bạn phụ trách ở vòng đó.

## Thành viên

Mỗi người một dòng. Giữ nguyên cột MSSV vì `labkit` đối chiếu cột này với tên tệp báo cáo cá nhân.

| MSSV | Họ và tên | Mã vai | Phần việc |
| --- | --- | --- | --- |
| 03037 | Nguyễn An Phú (2A202603037) | P1 | Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc; giữ lo1, lo2 (vòng 1), lo6 (vòng 2), lo5 (vòng 3) |
| 03076 | Nguyễn Minh Nam Hải (2A202603076) | P2 | Phụ trách script: `batch_checks.py`, `fix_lot.py`; giữ lo3 (vòng 1), lo1, lo2 (vòng 2), lo6 (vòng 3) |
| 03132 | Trần Xuân Bắc (2A202603132) | P3 | Phụ trách nhật ký: `audit_log.csv`, `fix_log.csv`, ngân sách, báo cáo lỗi model, phiếu lỗi; giữ lo4 (vòng 1), lo3 (vòng 2), lo1, lo2 (vòng 3) |
| 03154 | Hà Tiến Trịnh (2A202603154) | P4 | Phụ trách QC: QC 60 box, `qc.csv`, `decision.md`; giữ lo5 (vòng 1), lo4 (vòng 2), lo3 (vòng 3) |
| 03205 | Kiều Quang Trường (2A202603205) | P5 | Nhắc giờ, đổi vòng, tên tệp, slide `present.pdf`; giữ lo6 (vòng 1), lo5 (vòng 2), lo4 (vòng 3) |

## Chia vòng

**Nhóm 5 người** (nhóm PTV dùng bảng này)

| Vòng | P1 | P2 | P3 | P4 | P5 |
| --- | --- | --- | --- | --- | --- |
| 1 · Đọc báo cáo script | lo1, lo2 | lo3 | lo4 | lo5 | lo6 |
| 2 · Mở box và sửa | lo6 | lo1, lo2 | lo3 | lo4 | lo5 |
| 3 · Xác minh sau sửa | lo5 | lo6 | lo1, lo2 | lo3 | lo4 |

| Vai trò | Thành viên |
| --- | --- |
| Phụ trách hướng dẫn: kế hoạch, mã lỗi, luật quyết định, nguyên nhân gốc | P1 |
| Phụ trách script: `batch_checks.py`, `fix_lot.py` | P2 |
| Phụ trách nhật ký: nhật ký mở box và sửa, ngân sách, báo cáo lỗi model, phiếu lỗi | P3 |
| Phụ trách QC: QC ≥ 60 box, `qc.csv`, `decision.md` | P4 |
| Thành viên thứ 5: nhắc giờ, đổi vòng, tên tệp, slide | P5 |

Làm lô nào thì ngồi máy giữ task của lô đó; máy chung giữ đủ 6 lô (xem [RULES](RULES.md)). Mỗi người ghi một quyết định mình đã đổi sau khi mở box, đưa vào slide 4.
