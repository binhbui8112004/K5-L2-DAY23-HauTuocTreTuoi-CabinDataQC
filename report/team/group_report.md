# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Bùi Quốc Bình (`2A202603260`) & Nhóm HauTuocTreTuoi (`K5-L2`)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---:|---:|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest / 110 người / 56 phiếu / 354 dòng chia tập | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2.880 frame / 11 sự kiện / 143.695 điểm Bài 3 | 18 | 14 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn COCO / 1.632 dòng pose | 20 | 10 |
| **Tổng toàn lô (`CAB-B01`)** | **354 dòng hồ sơ · 8 clip DMS · 40 ảnh OMS** | **67** | **50** |

## 2. Người xem gì
- Đã mở/đối chiếu bảng & ảnh: **46 mục** trong `ket-qua/issue_list.csv` (vượt ngưỡng tối thiểu 20 cờ), gồm:
  - **10/10 (100%) cờ OMS mức `cao`** (`I-014`–`I-023`), cộng 3 cờ OMS `tb` (`I-024`–`I-026`) và 2 cờ OMS `thap` (`I-027`, `I-028`) kèm ảnh `ket-qua/issue/oms_*.png`.
  - **18/18 (100%) cờ DMS & Bài 3** (11 cờ DMS sự kiện/EAR/MAR `I-DMS-01`–`I-DMS-11` kèm ảnh `xem_*.png`, và 7 cờ Bài 3 `I-B3-01`–`I-B3-07` kèm ảnh `bai3_*.png`).
  - **13 đại diện nhánh Hồ sơ** (`I-001`–`I-013`, bao phủ toàn bộ các nhóm lỗi từ 29 cờ hồ sơ).
- Trong số đã mở: **44 lỗi thật, 2 hợp lệ** (`I-028` ghế trẻ em `#242` trống hoàn toàn; `I-B3-07` mặt ngửa `head=up` làm mắt và mũi ngang nhau) → precision ước lượng trên tập đã mở = **95,7 %** (`44/46`).
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ):
  - OMS: 5 ảnh (`oms_0001`, `oms_0008`, `oms_0016`, `oms_0025`, `oms_0035`) → **0/5** lỗi bỏ lọt.
  - DMS: 4 clip/đoạn (`cab_1002` ngoài đoạn phone, `cab_1005`, `cab_1006`, và 2 đoạn phone của `cab_1008`) → **0/4** lỗi bỏ lọt (riêng `cab_1006` có `head=up` làm EAR giảm còn ~0,22 nhưng vẫn > 45% mức mở nên hợp lệ).
  - Ước lượng lỗi lọt: **~0 %** trên mẫu đã rà, nhưng vẫn tồn tại rủi ro ở các nhóm nhãn không có đại lượng hình học đối chiếu (mục 3).

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được:
  - **Hồ sơ:** Tên/thông tin cá nhân xuất hiện trực tiếp trong hình ảnh hoặc âm thanh video không ghi ở `manifest.csv`; tên viết tắt hoặc không dấu không khớp regex.
  - **DMS & Bài 3:** Nhãn bị gán sai **nhất quán** giữa frame, sự kiện và điểm; lỗi `head`/`gaze` không có chỉ số hình học đối chiếu (ví dụ liếc gương gán nhầm `road`); `TODO-5` so trung bình `x` nên không bắt được khi chỉ tráo 1–2 điểm giữa hai mắt (`18 ↔ 22`), hoặc `nhay_diem` nếu lỗi kéo dài nhiều frame.
  - **OMS:** Bỏ sót hoàn toàn nhãn `person` ở ghế thường (không có `child_seat`), bỏ sót `item`, vẽ box quá lỏng hoặc mặt nạ dây lệch nhẹ nhưng không chạm cổ tay (`10`, `11`).
- Quy tắc dễ báo nhầm hoặc cần mắt người chốt:
  - `ear_vs_nhan`: một quy tắc tạo ra 2 cách sửa ngược nhau (lóa kính một mắt chỉ sửa điểm Bài 3 như `I-DMS-04`, còn hai mắt nhắm thật thì sửa nhãn `eye=closed` như `I-DMS-05`/`I-DMS-06`), bắt buộc phải mở ảnh mới quyết định được.
  - `ghe_tre_khong_tre` (`I-027` vs `I-028`) và `thu_tu_doc` (`I-B3-07`) luôn để mức `thap` làm cờ ứng viên để người kiểm mở ảnh loại trừ ngoại lệ hợp lệ (`child_seat` trống, `head=up`).

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Hold / Rework**
- Lý do (dẫn mã issue): Lô `CAB-B01` có **44 lỗi thật** (trong đó nhiều lỗi mức `cao` về tuân thủ dữ liệu, phân chia tập và gán nhãn ở cả 3 nhánh):
  - **Hồ sơ (`I-001`–`I-013`):** 5 clip của `P021` đã rút đồng ý (`I-008`), thiếu phiếu (`I-006`), sai người ký phiếu (`I-007`), phiếu tick hộ / thiếu mục `rut_lai` (`I-009`, `I-010`), lộ tên thật/GPS/biển số `30A-512.34` (`I-001`–`I-005`), synthetic lọt vào `test` (`I-011`), rò rỉ người `P002` giữa `train`/`test` (`I-012`), và thiếu clip thật nhóm `khau_trang` (`I-013`).
  - **DMS & Bài 3 (`I-DMS-01`–`I-DMS-11`, `I-B3-01`–`I-B3-06`):** Lệch sự kiện `yawn` 60 frame (`I-DMS-01`/`02`), thiếu sự kiện `eyes_closed` (`I-DMS-03`), nhãn `eye=open` sai khi nhắm mắt (`I-DMS-05`/`06`), lóa kính sai điểm mắt (`I-DMS-04`), thiếu `gaze` (`I-DMS-07`), chồng lấn sự kiện (`I-DMS-08`), ngáp gán `talk`/`closed` (`I-DMS-09`), đảo `start/end` (`I-DMS-10`), sự kiện 6 frame (`I-DMS-11`), đảo trái/phải Bài 3 (`I-B3-01`), trùng `point_id` (`I-B3-02`), thiếu skeleton lông mày (`I-B3-03`), `occ=1 & out=1` (`I-B3-04`), điểm ngoài hộp mặt (`I-B3-05`), và nhảy điểm môi (`I-B3-06`).
  - **OMS (`I-014`–`I-027`):** Trùng ghế `S5` (`I-014`), tài xế gán `age=child` (`I-015`), thiếu `belt` (`I-016`), thiếu mặt nạ `diagonal` (`I-017`), trùng mặt nạ 92% (`I-018`), mặt nạ phủ cổ tay (`I-019`), đảo L/R pose (`I-020`), `occ=1 & out=1` (`I-021`), thiếu `UNCERTAIN_SCOPE` (`I-022`), thiếu pose (`I-023`), `child_seat` lệch `seat` (`I-024`), đoán `belt` khi che 2 vai (`I-025`), gán `seat` theo đầu (`I-026`), và thiếu nhãn `person child` trong ghế `#237` (`I-027`).
- Việc phải xong trước khi gửi khách:
  1. Xoá vĩnh viễn 5 clip + nhãn của `P021` (`I-008`), tạm giữ hoặc bổ sung/sửa phiếu hợp lệ cho `P035`, `P039`, `P002`, `P045`, `P026` (`I-006`, `I-007`, `I-009`, `I-010`).
  2. Ẩn danh tên file và xoá toàn bộ toạ độ/biển số khỏi `manifest.csv` (`I-001`–`I-005`).
  3. Chuyển `syn_0001.png`–`syn_0003.png` về `train` (`I-011`), gom toàn bộ clip của `P002` về một tập (`I-012`), và thu bổ sung dữ liệu thật nhóm `khau_trang` (`I-013`).
  4. Sửa toàn bộ nhãn/điểm DMS & Bài 3 (`I-DMS-01`–`I-DMS-11`, `I-B3-01`–`I-B3-06`) và OMS (`I-014`–`I-027`); giữ nguyên 2 ca hợp lệ `I-028` và `I-B3-07`, sau đó chạy lại `src/kiem_cabin.py` xác nhận sạch lỗi mức `cao` trước khi chốt Release.
