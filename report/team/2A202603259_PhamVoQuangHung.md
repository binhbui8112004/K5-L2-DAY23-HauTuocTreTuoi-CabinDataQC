# Báo cáo cá nhân · Day 23

- MSSV: `2A202603259`
- Họ và tên: Phạm Võ Quang Hưng
- Tên nhóm: HauTuocTreTuoi (`K5-L2`)

## Phần việc và bằng chứng

**Code DMS trong `src/kiem_cabin.py`**

- `todo3_dms_su_kien_vs_frame`: đối chiếu hai chiều `events.csv` ↔ `frames.csv`.
  - (a) Sự kiện → frame: trong `eyes_closed` không được có frame `eye=open` (báo đúng đoạn open, gộp bằng `gop_frame()`); `yawn`/`phone` phải có ≥ 50% frame `mouth=yawn` / `gaze=phone` → `su_kien_vs_frame`.
  - (b) Frame → sự kiện: dùng `runs()` tìm đoạn `eye=closed` ≥ 16, `mouth=yawn` ≥ 30, `gaze=phone` ≥ 30 frame mà không có sự kiện cùng loại phủ ≥ 50% → `frame_thieu_su_kien`.
  - (c) Nhãn ngoài `GIA_TRI`, kể cả ô trống → `gia_tri_khong_hop_le`; hai sự kiện cùng loại chồng nhau → `chong_lan`.
  - Một lỗi chỉ sinh một cờ: sự kiện gõ đảo (`end < start`) hoặc quá ngắn đã có cờ riêng ở `dms_bang_su_kien` nên không đối chiếu frame nữa. Sự kiện gõ đảo vẫn được tính là đã phủ đoạn frame (chuẩn hoá khoảng), và sự kiện đang chồng lấn chỉ báo `chong_lan`.
- `todo4_dms_ear`: EAR từng mắt bằng `ear_mat(..., "mattrai"/"matphai")`. Mức mở là trung vị EAR ở các frame `eye=open` của chính clip. Cờ `ear_vs_nhan` khi có đoạn ≥ 5 frame `eye=open` mà EAR của một mắt < 45% mức mở.
- `tuychon_dms_mar_kich_ban` (+): `mar_vs_nhan` khi MAR môi trong ≥ 0,5 kéo dài ≥ 10 frame mà `mouth` không phải `yawn`/`occluded`. Ngưỡng 0,5 lấy từ lô luyện: ngáp ~0,6–1,1, nói ~0,15, ngậm ~0,05. `lech_kich_ban` là cờ cấp clip, `vi_tri` để trống. Cờ này chỉ bật khi `su_kien_ky_vong` lệch **cả** số sự kiện trong `events.csv` **lẫn** số đoạn nhãn frame đủ dài. Nếu một trong hai khớp kịch bản thì chênh lệch là lỗi gán sự kiện, và lỗi đó đã có cờ TODO-3.

**Kết quả trên lô luyện `CAB-L01`** (`cham_report.py`, phần bắt buộc, đã có code hồ sơ của Bình)

| Phiên bản | Số cờ | Precision | Recall | Điểm script |
|---|---:|---:|---:|---:|
| Trước TODO-3/4 | 24 | 100% | 61,5% (16/26) | 25/40 |
| Sau TODO-3/4 + MAR/kịch bản | 29 | 100% | 73,1% (19/26) | 33/40 |

- Mọi lỗi DMS thuộc phần của tôi đều bắt được, không có cờ nhầm: `ngap_lech` cab_9001, `nham_khong_su_kien` cab_9002, `nhan_mat_sai` cab_9004 (cùng với `end_nho_hon_start` và `su_kien_qua_ngan` có sẵn). Ba lỗi DMS còn lọt (`dao_trai_phai`, `trung_point_id`, `occ_va_out`) thuộc TODO-5 của Ngọc.
- Bẫy `ear_thap_do_kinh` (cab_9002 đeo kính, EAR mở ~0,22) không bị cờ. Thử ngưỡng chung 0,2 thì ra 3 đoạn cờ nhầm ở cab_9002, còn ngưỡng theo clip ra 0.
- Ở bản nháp đầu, `lech_kich_ban` cờ nhầm 2 clip (cab_9002 thiếu một sự kiện, cab_9004 thừa một sự kiện chớp mắt), vì hai lỗi này đã có cờ TODO-3 và `su_kien_qua_ngan`. Tôi sửa bằng điều kiện "lệch cả events lẫn nhãn frame", sau đó không còn cờ nhầm.

**Lô chấm `CAB-B01`:** 11 cờ DMS trong `ket-qua/report_CAB-B01.csv`. Tôi đã mở cả 11 cờ bằng `src/xem.py ear` và `src/xem.py dms`, ghi thành `I-DMS-01`–`I-DMS-11` trong `ket-qua/issue_list.csv` kèm ảnh trong `ket-qua/issue/`. Kết quả: 11/11 cờ trỏ tới lỗi thật, 0 cờ hợp lệ. Các cờ gom về 9 lỗi gốc, vì `I-DMS-01`/`I-DMS-02` và `I-DMS-05`/`I-DMS-06` là cùng một lỗi nhìn từ hai quy tắc.

| Issue | Clip · đoạn | Quy tắc | Kết luận sau khi mở ảnh |
|---|---|---|---|
| I-DMS-01, I-DMS-02 | cab_1001 · 286-348 / 226-288 | su_kien_vs_frame, frame_thieu_su_kien | Sự kiện yawn dòng 3 đặt lệch ~60 frame, cần dời về 226-288 |
| I-DMS-03 | cab_1003 · 230-277 | frame_thieu_su_kien | Nhắm mắt 1,6 s mà không có sự kiện (DMS-03 kỳ vọng 2 sự kiện) |
| I-DMS-04 | cab_1003 · 154-171 | ear_vs_nhan | Lóa kính: mắt vẫn mở, nhãn đúng, **điểm** mattrai sai, cần sửa điểm |
| I-DMS-05, I-DMS-06 | cab_1004 · 92-109 | su_kien_vs_frame, ear_vs_nhan | Mắt nhắm thật mà ghi `eye=open`, **nhãn** sai, cần sửa eye=closed |
| I-DMS-07 | cab_1004 · 300-304 | gia_tri_khong_hop_le | `gaze` trống 5 frame |
| I-DMS-08 | cab_1007 · 150-194 | chong_lan | Dòng 10 trùng dòng 9 và kéo lố sang lúc mắt đã mở |
| I-DMS-09 | cab_1008 · 124-175 | mar_vs_nhan (+) | Ngáp thật (MAR ~0,95) bị gán talk/closed |
| I-DMS-10 | cab_1002 · 120-269 | end_nho_hon_start | Sự kiện phone gõ đảo start/end |
| I-DMS-11 | cab_1005 · 141-146 | su_kien_qua_ngan | Chớp mắt 6 frame bị gán eyes_closed |

**Kiểm tay ngoài cờ (gửi Bình cho Mục 2 của Ô 4):** tôi mở biểu đồ EAR/MAR và nhãn frame của 4 clip hoặc đoạn không có cờ TODO-3/4: cab_1002 (ngoài đoạn phone), cab_1005, cab_1006 và 2 đoạn phone của cab_1008. Đối chiếu nhãn `eye`, `mouth`, `gaze`, `head` với EAR/MAR và ảnh frame thì không thấy lỗi DMS lọt (0/4). Riêng cab_1006 (camera táp-lô, `head=up` ở frame 119-190) có EAR tụt từ ~0,30 xuống ~0,22. Đây là do góc nhìn khi ngẩng đầu, không phải nhắm mắt, nên hợp lệ. EAR vẫn > 45% mức mở nên script không cờ là đúng. Bằng chứng: `ket-qua/issue/xem_cab_1006_ear.png`, `ket-qua/issue/xem_cab_1006_f180.png`.

## Điều rút ra

Cờ `ear_vs_nhan` chỉ là câu hỏi, không phải kết luận. Cùng một quy tắc ra hai cờ trông giống nhau nhưng cách sửa ngược nhau:

- **cab_1004 · 92-109:** EAR của **cả hai** mắt cùng tụt ~0,06, ảnh `xem_cab_1004_f100.png` cho thấy mắt nhắm. Vậy **nhãn** `eye=open` sai, cần sửa thành `closed`. Lỗi này khớp với cờ `su_kien_vs_frame` cùng đoạn.
- **cab_1003 · 154-171** (đeo kính): chỉ **một** mắt (mattrai) tụt ~0,04, mắt kia vẫn ~0,22. Ảnh `xem_cab_1003_f160.png` có vệt lóa trắng trên tròng kính trái ảnh và mắt vẫn mở. Vậy nhãn đúng, còn **điểm Bài 3** bị đặt sai vì lóa. Cần sửa điểm, giữ nguyên nhãn.

Dấu hiệu để phân biệt: một mắt hay cả hai mắt cùng tụt, và có cờ sự kiện đi kèm hay không. Vẫn phải mở ảnh mới chốt được. Nếu tự động sửa nhãn theo EAR thì sẽ làm hỏng cab_1003.

Lỗi có thể bỏ lọt: script chỉ so nhãn với chính nhãn và với EAR/MAR. Nếu một đoạn bị gán sai **nhất quán** (nhãn frame và sự kiện cùng sai, điểm Bài 3 cũng theo nhãn sai), hoặc lỗi nằm ở `head`/`gaze` vốn không có đại lượng hình học nào để đối chiếu, thì không quy tắc nào bật. Ví dụ là liếc gương bị gán `road`. Phần này chỉ bắt được bằng cách xem mẫu video ngoài cờ, nên tôi đề nghị nhóm giữ bước kiểm tay ít nhất 1–2 đoạn mỗi clip ở các lô sau.
