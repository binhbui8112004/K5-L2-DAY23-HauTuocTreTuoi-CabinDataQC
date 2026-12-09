# Báo cáo cá nhân · Day 23

- MSSV: 2A202603236
- Họ và tên: Nguyễn Thị Ngọc
- Tên nhóm: HauTuocTreTuoi (K5 · L2)

## Phần việc và bằng chứng

| Việc | Bằng chứng | Kết quả |
| --- | --- | --- |
| TODO-5 · cấu trúc Bài 3 (`trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai`) | `src/kiem_cabin.py` → `todo5_bai3_cau_truc` | Lô luyện: 3/3 lỗi Bài 3 bắt buộc, 0 cờ nhầm. Ca khẩu trang cab_9004 (môi Outside, hợp lệ) không bị cờ. Lô chấm: 4 cờ |
| Điểm cộng · vị trí Bài 3 (`diem_ngoai_hop`, `nhay_diem`, `thu_tu_doc`) | `src/kiem_cabin.py` → `tuychon_bai3_vi_tri` | Lô luyện: 2/2 lỗi vị trí, precision điểm cộng 100%. Lô chấm: 3 cờ |
| Quy tắc nhờ AI (10đ) | `ket-qua/prompt_ai.md`, `tests/test_bai3.py` | Prompt 4 phần. Code AI v1 chạy 5 ca sai được 4 cờ + 1 crash, 5 ca đúng thì 2 ca crash. Sau khi sửa, v2 ra 5/5 cờ và 0/5 cờ |
| Xác nhận cờ Bài 3 trên CAB-B01 | `ket-qua/issue_list.csv` I-B3-01…07, ảnh trong `ket-qua/issue/bai3_*.png` | Mở 7/7 cờ Bài 3 bằng `xem.py dms`: 6 lỗi thật, 1 hợp lệ (I-B3-07) |

Chi tiết cách viết quy tắc:

- **Trái/phải tính theo ảnh.** So trung bình x của mattrai với matphai và của longmaytrai với longmayphai. Chỉ dùng điểm có toạ độ và `outside=0`. Như vậy clip khẩu trang (môi Outside, x trống) không làm hỏng phép so.
- **Thiếu skeleton** xét theo `point_id` của skeleton, không dựa vào số dòng. Điểm bị che vẫn phải có dòng `occluded=1`, nên một skeleton không có dòng nào là thiếu nhãn.
- **Nhảy điểm.** Toạ độ được chuẩn hoá theo hộp mặt để trừ chuyển động đầu. Một skeleton chỉ bị cờ khi ít nhất nửa số điểm dịch > 10% bề rộng mặt **và quay lại** ở frame sau. Bản đầu chỉ so với frame trước nên cờ nhầm 3 lần trên lô luyện: biên vào/ra đoạn đảo trái/phải (f160, f191 cab_9002) và một điểm lạc đơn lẻ (f260 cab_9004, đã là `diem_ngoai_hop`). Bản sau còn 0 cờ nhầm.
- **Thứ tự dọc** chỉ để mức `thap`, vì mặt ngửa với camera táp-lô là hợp lệ.

## Kiểm chéo cho Phạm Võ Quang Hưng (TODO-3/4)

Kiểm trên bản tích hợp cuối `7726d14`:

- **Mã quy tắc và vị trí:** `su_kien_vs_frame`, `frame_thieu_su_kien`, `gia_tri_khong_hop_le`, `chong_lan`, `ear_vs_nhan`, `mar_vs_nhan`, `lech_kich_ban` đều khớp `docs/ma-quy-tac.md`. Vị trí ghi dạng `a-b`. `lech_kich_ban` là cờ cấp clip nên để trống vị trí.
- **Ngưỡng EAR theo từng clip:** code lấy trung vị EAR ở các frame `eye=open` của chính clip, xét riêng từng mắt, cờ khi EAR < 45% và kéo dài ≥ 5 frame. Code không có ngưỡng cứng 0,2. Tôi tự tính lại EAR mattrai từng clip:
  - Clip đeo kính có mức mở thấp: cab_9002 ~0,216 và cab_1003 ~0,210. Các clip khác ~0,29–0,31.
  - Phép tính độc lập ra cùng 2 đoạn cờ trên CAB-B01 như report (cab_1003 154–171 và cab_1004 92–109).
  - Ghi chú: trên hai lô này, ngưỡng 0,2 cũng ra cùng số đoạn, vì EAR lúc mở của clip đeo kính vẫn nhỉnh hơn 0,2. Ngưỡng theo clip vẫn cần giữ cho lô có người đeo kính EAR mở < 0,2.
- **Mở ảnh 2 cờ EAR:** cab_1003 f160 có vệt lóa trên tròng kính trái ảnh, mắt vẫn mở → sửa điểm Bài 3 (I-DMS-04). cab_1004 f100 cả hai mắt nhắm → sửa nhãn `eye=closed` (I-DMS-06). Tôi đồng ý với cả hai kết luận.
- **Chấm lại lô luyện bằng bản tích hợp:** precision 100%, recall 100% (26/26) phần bắt buộc. `report_CAB-B01.csv` trên fork khớp với lần chạy lại. Mọi ảnh dẫn trong `issue_list.csv` (46 dòng) đều tồn tại và không trùng mã issue.

## Điều rút ra

Cờ I-B3-07 (`thu_tu_doc`, cab_1006 f122–188) cho thấy quy tắc đúng hình học vẫn có thể cờ một ca hợp lệ. Trên ảnh f150, sống mũi co ngắn ngang tầm mắt. Đối chiếu `frames.csv` thì `head=up` suốt f119–190, phủ trọn đoạn cờ, nên đây là mặt ngửa và tôi quyết định `hop_le`, không sửa. Nếu chạy lại, tôi sẽ cho quy tắc bỏ qua frame `head=up`, hoặc ghi rõ `head` vào `chi_tiet` để người kiểm thấy ngay.

Một lỗi có thể bỏ lọt: TODO-5 chỉ so **trung bình** x của cả skeleton. Nếu người gán nhãn đổi nhầm 1–2 điểm giữa hai mắt (vd 18 ↔ 22), trung bình vẫn đúng thứ tự nên script không bắt được. `nhay_diem` cũng không bắt được nếu lỗi kéo dài nhiều frame. Muốn bắt ca này phải so từng điểm với vị trí của nó ở frame lân cận hoặc với hình dạng mắt chuẩn. Việc này nên được ghi vào phần "còn lọt" của Ô 4.

Bài học khi nhờ AI: code AI v1 đúng với mặt "sạch" nhưng crash ngay khi có ô x trống (khẩu trang, điểm ra ngoài khung). Một crash ở mục (d) còn làm mất luôn cờ `thieu_skeleton` của mục (b). Bộ ca đúng phải có dữ liệu thiếu hoặc trống thì mới lộ ra lỗi này.
