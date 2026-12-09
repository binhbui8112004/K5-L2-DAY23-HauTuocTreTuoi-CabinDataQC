# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Bùi Quốc Bình (`2A202603260`) & Nhóm HauTuocTreTuoi   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

> **Trạng thái hiện tại:** Đã hoàn tất phần **Hồ sơ (`hoso`)** (`TODO-1`, `TODO-2`, `danh_tinh` nâng cao). Các số liệu DMS (`TODO-3..5`) và OMS (`TODO-6..7`) sẽ được cập nhật sau khi Hưng, Ngọc, Long ghép code và kiểm tay đủ mẫu.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest / 110 người / 56 phiếu / 354 dòng chia tập | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip (`[bổ sung tổng frame sau khi ghép TODO-3..5]`) | `[chờ TODO-3..5]` (hiện 2 starter) | `[chờ TODO-3..5]` (hiện 2) |
| OMS (Bài 1, 2, 4) | 40 ảnh (`[bổ sung tổng nhãn sau khi ghép TODO-6..7]`) | `[chờ TODO-6..7]` (hiện 3 starter) | `[chờ TODO-6..7]` (hiện 3) |

## 2. Người xem gì
- Đã mở/đối chiếu bảng & ảnh: `13` issue hồ sơ (`I-001`–`I-013`) + `[bổ sung các cờ OMS mức cao & mẫu DMS/Bài 3 từ Hưng, Ngọc, Long; tổng phải ≥ 20 cờ]`.
- Trong số đã mở (nhánh Hồ sơ): `13` lỗi thật, `0` hợp lệ (đã kiểm thêm `cab_2019.mp4` `GPS tắt khi thu` không bị cờ nhầm) -> precision nhánh Hồ sơ = `100 %` *(chờ cập nhật tổng hợp cả 3 phần)*.
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): `[chờ Hưng & Long bổ sung số mục ngoài cờ DMS/OMS]`.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được: tên/thông tin cá nhân xuất hiện trực tiếp trong hình ảnh hoặc âm thanh video không ghi ở `manifest.csv`; tên viết tắt hoặc không dấu không khớp regex; các lỗi gán nhãn trực quan (box lỏng, thiếu box, lệch nhãn nhỏ) cần mắt người mở `src/xem.py` kiểm tra ngoài cờ.
- Quy tắc còn báo nhầm nhiều: đã xử lý bẫy `GPS tắt` ở `hoso_danh_tinh_co_ban` và `tuychon_danh_tinh_nang_cao`; cần theo dõi thêm tỷ lệ báo nhầm của `TODO-4` (EAR trên clip đeo kính), `TODO-6` (tay đặt trên dây an toàn) và `tuychon_bai3_vi_tri` (`thu_tu_doc` khi ngửa mặt) sau khi ghép đủ 7 TODO.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định (dự kiến từ phần Hồ sơ): **Hold / Rework**
- Lý do (dẫn mã issue): Lô tồn tại lỗi tuân thủ và phân chia tập nghiêm trọng: `I-008` (5 clip của `P021` có phiếu `C021` đã rút đồng ý), `I-006` (`cab_2033.mp4`, `cab_2275.mp4` thiếu phiếu), `I-007` (`cab_2094.mp4` sai người trên phiếu), `I-009` & `I-010` (phiếu `C045` nhân viên tick hộ, `C026` thiếu mục `rut_lai`), `I-001`–`I-005` (lộ tên thật, toạ độ GPS, biển số `30A-512.34`), `I-011` (`syn_0001`–`syn_0003` nằm ở `test`), `I-012` (rò rỉ người `P002` giữa `train` và `test`), và `I-013` (thiếu clip thật nhóm `khau_trang` ở `nang_gat`, `dem_ir`, `ham`). `[Bổ sung thêm mã issue DMS & OMS sau khi ghép bài nhóm.]`
- Việc phải xong trước khi gửi khách:
  1. Xoá vĩnh viễn 5 clip + nhãn của `P021` (`I-008`), tạm giữ hoặc bổ sung/sửa phiếu hợp lệ cho `P035`, `P039`, `P002`, `P045`, `P026` (`I-006`, `I-007`, `I-009`, `I-010`).
  2. Ẩn danh tên file và xoá toàn bộ toạ độ/biển số trong `manifest.csv` (`I-001`–`I-005`).
  3. Chuyển `syn_0001.png`–`syn_0003.png` về `train` (`I-011`) và gom toàn bộ clip của `P002` về một tập (`I-012`).
  4. Bổ sung dữ liệu thật nhóm `khau_trang` (`I-013`) và xử lý toàn bộ lỗi DMS/OMS mức `cao` sau khi nhóm hoàn tất kiểm tra.
