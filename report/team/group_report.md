# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Bùi Quốc Bình (`2A202603260`) & Nhóm HauTuocTreTuoi   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

> **Trạng thái hiện tại:** Đã hoàn tất và kiểm chéo xong phần **Hồ sơ (`hoso`)** (`TODO-1`, `TODO-2`, `danh_tinh` nâng cao) và phần **OMS (`oms`)** (`TODO-6`, `TODO-7`, `OMS` nâng cao). Hiện còn chờ phần **DMS & Bài 3** (`TODO-3`, `TODO-4`, `TODO-5`, `prompt_ai.md`) từ Hưng và Ngọc để chốt số liệu cuối cùng.

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest / 110 người / 56 phiếu / 354 dòng chia tập | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip (`[bổ sung tổng frame sau khi ghép TODO-3..5]`) | `[chờ TODO-3..5]` (hiện 2 starter) | `[chờ TODO-3..5]` (hiện 2) |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn COCO / 1.632 dòng pose | 20 | 10 |

## 2. Người xem gì
- Đã mở/đối chiếu bảng & ảnh: `28` issue đã xác nhận (`13` issue hồ sơ `I-001`–`I-013` + `15` ảnh OMS `I-014`–`I-028` gồm **10/10 (100%) cờ OMS mức `cao`**, 3 cờ `tb` và 2 cờ `thap`) + `[bổ sung mẫu cờ DMS/Bài 3 từ Hưng và Ngọc]`.
- Trong số đã mở (Hồ sơ + OMS): `27` lỗi thật, `1` hợp lệ (`I-028`: `oms_0037` ghế trẻ em trống hoàn toàn) -> precision ước lượng hiện tại (Hồ sơ + OMS) = `96,4 %` (`27/28`) *(sẽ cập nhật lại tổng hợp cả 3 phần sau khi ghép DMS/Bài 3)*.
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): `5` ảnh OMS (`oms_0001`, `oms_0008`, `oms_0016`, `oms_0025`, `oms_0035`) ghi nhận `0/5` lỗi bỏ lọt; `[chờ Hưng bổ sung mẫu kiểm tay ngoài cờ nhánh DMS]`.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được:
  - Hồ sơ: tên/thông tin cá nhân xuất hiện trực tiếp trong hình ảnh hoặc âm thanh video không ghi ở `manifest.csv`; tên viết tắt hoặc không dấu không khớp regex.
  - OMS: bỏ sót hoàn toàn nhãn `person` ở ghế thường (không có `child_seat`), bỏ sót `item`, box vẽ quá lỏng hoặc mặt nạ dây lệch nhẹ nhưng không chạm cổ tay (`10`, `11`).
  - DMS/Bài 3: `[bổ sung sau khi ghép TODO-3..5]`.
- Quy tắc còn báo nhầm nhiều: đã xử lý bẫy `GPS tắt` ở danh tính hồ sơ, loại trừ `can_review=true` của trẻ em và ngoại lệ khoanh tay ở `TODO-7`; riêng `ghe_tre_khong_tre` ở mức `thap` luôn cần mở ảnh xác nhận để phân biệt ghế trống (`I-028`) với thiếu nhãn trẻ (`I-027`). Cần theo dõi thêm tỷ lệ báo nhầm của `TODO-4` (EAR trên clip đeo kính) và `tuychon_bai3_vi_tri` (`thu_tu_doc`) sau khi ghép đủ 7 TODO.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định (dự kiến từ phần Hồ sơ + OMS): **Hold / Rework**
- Lý do (dẫn mã issue):
  - **Nhánh Hồ sơ:** `I-008` (5 clip của `P021` có phiếu `C021` đã rút đồng ý), `I-006` (`cab_2033.mp4`, `cab_2275.mp4` thiếu phiếu), `I-007` (`cab_2094.mp4` sai người trên phiếu), `I-009` & `I-010` (phiếu `C045` nhân viên tick hộ, `C026` thiếu mục `rut_lai`), `I-001`–`I-005` (lộ tên thật, toạ độ GPS, biển số `30A-512.34`), `I-011` (`syn_0001`–`syn_0003` ở `test`), `I-012` (rò rỉ người `P002` giữa `train` và `test`), `I-013` (thiếu dữ liệu thật nhóm `khau_trang`).
  - **Nhánh OMS:** `I-014`–`I-016` (lỗi Bài 1: trùng ghế S5, tài xế gán `age=child`, thiếu `belt`), `I-017`–`I-019` (lỗi Bài 2: thiếu mặt nạ `diagonal`, trùng mặt nạ 92%, mặt nạ đè cổ tay), `I-020`–`I-023` (lỗi Bài 4: đảo L/R toàn bộ pose, `occ=1 & out=1`, thiếu `UNCERTAIN_SCOPE`, thiếu pose cho `person`), `I-024`–`I-027` (trẻ trong `child_seat` lệch `seat`, đoán `belt=fastened` khi che 2 vai, `seat` theo đầu thay vì hông, thiếu nhãn `person child` cho trẻ trong ghế `#237`).
  - **Nhánh DMS/Bài 3:** `[bổ sung mã issue DMS & Bài 3 sau khi ghép code của Hưng và Ngọc]`.
- Việc phải xong trước khi gửi khách:
  1. Xoá vĩnh viễn 5 clip + nhãn của `P021` (`I-008`), tạm giữ hoặc bổ sung/sửa phiếu hợp lệ cho `P035`, `P039`, `P002`, `P045`, `P026` (`I-006`, `I-007`, `I-009`, `I-010`).
  2. Ẩn danh tên file và xoá toàn bộ toạ độ/biển số trong `manifest.csv` (`I-001`–`I-005`).
  3. Chuyển `syn_0001.png`–`syn_0003.png` về `train` (`I-011`), gom toàn bộ clip của `P002` về một tập (`I-012`), và thu bổ sung nhóm `khau_trang` (`I-013`).
  4. Sửa toàn bộ nhãn OMS lỗi thật `I-014`–`I-027` (giữ nguyên `I-028` ghế trẻ em trống hợp lệ) và hoàn tất kiểm tra/sửa lỗi nhánh DMS & Bài 3.
