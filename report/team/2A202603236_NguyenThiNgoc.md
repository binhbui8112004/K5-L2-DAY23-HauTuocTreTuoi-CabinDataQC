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

## Điều rút ra

Cờ I-B3-07 (`thu_tu_doc`, cab_1006 f122–188) cho thấy quy tắc đúng hình học vẫn có thể cờ một ca hợp lệ. Trên ảnh f150, sống mũi co ngắn ngang tầm mắt. Đối chiếu `frames.csv` thì `head=up` suốt f119–190, phủ trọn đoạn cờ, nên đây là mặt ngửa và tôi quyết định `hop_le`, không sửa. Nếu chạy lại, tôi sẽ cho quy tắc bỏ qua frame `head=up`, hoặc ghi rõ `head` vào `chi_tiet` để người kiểm thấy ngay.

Một lỗi có thể bỏ lọt: TODO-5 chỉ so **trung bình** x của cả skeleton. Nếu người gán nhãn đổi nhầm 1–2 điểm giữa hai mắt (vd 18 ↔ 22), trung bình vẫn đúng thứ tự nên script không bắt được. `nhay_diem` cũng không bắt được nếu lỗi kéo dài nhiều frame. Muốn bắt ca này phải so từng điểm với vị trí của nó ở frame lân cận hoặc với hình dạng mắt chuẩn. Việc này nên được ghi vào phần "còn lọt" của Ô 4.

Bài học khi nhờ AI: code AI v1 đúng với mặt "sạch" nhưng crash ngay khi có ô x trống (khẩu trang, điểm ra ngoài khung). Một crash ở mục (d) còn làm mất luôn cờ `thieu_skeleton` của mục (b). Bộ ca đúng phải có dữ liệu thiếu hoặc trống thì mới lộ ra lỗi này.
