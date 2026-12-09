# Báo cáo cá nhân · Day 23

- MSSV: `2A202603297`
- Họ và tên: Nguyễn Công Bảo Long
- Tên nhóm: HauTuocTreTuoi (`K5-L2`)

## Phần việc và bằng chứng

- **Hoàn thành quy tắc OMS trong `src/kiem_cabin.py`:**
  - `todo6_bai2_mat_na` (Bài 2 · mặt nạ dây an toàn): kiểm tra `thieu_mat_na` (`person` có `belt=fastened` nhưng ghế thiếu mặt nạ `diagonal`), `mat_na_phu_tay` (rasterize polygon bằng `PIL.ImageDraw.polygon` + `numpy`, kiểm cổ tay pose `10`, `11` Visible nằm trong mặt nạ dây chéo), và `mat_na_trung` (hai mặt nạ chồng > 30% diện tích mặt nạ nhỏ hơn).
  - `todo7_bai4_pose` (Bài 4 · pose 17 điểm, `L = trái ảnh = số lẻ`): kiểm tra `thieu_pose`, `pose_occ_out` (điểm vừa `occluded=1` vừa `outside=1`), `pose_thieu_scope` (dưới 6 điểm Visible khi còn mốc đầu `1–5` mà thiếu `UNCERTAIN_SCOPE`), và `pose_dao_lr` (`x(7) < x(6)` và `x(13) < x(12)`). Không kiểm L/R cổ tay (khoanh tay là hợp lệ) và không gắn cờ `can_review=true` ở trẻ em.
  - `tuychon_oms_nang_cao` (+2,5đ): kiểm tra `seat_theo_hong` (đọc vùng ghế từ `so_do_ghe.json` của từng lô, tránh hardcode theo Day 22 vì camera trần S1/S3 nằm bên phải ảnh), `belt_khong_can_cu` (`belt=fastened` khi cả hai vai `6`, `7` không Visible), `ghe_tre_lech` (`person` nằm trong box `child_seat` nhưng lệch `seat`), và `ghe_tre_khong_tre` (`child_seat` không có trẻ, mức `thap`).
  - Kết quả kiểm thử trên `luyen/CAB-L01` (`src/cham_report.py`): nhánh OMS đạt **7/7 lỗi bắt buộc** (100% Recall, 0 cờ nhầm) và **3/3 lỗi điểm cộng** (100% Recall); `python -m unittest discover tests` đạt 8/8 test.
- **Mở ảnh xác nhận 100% cờ OMS mức `cao` trên `lo/CAB-B01`:**
  - Chạy `src/kiem_cabin.py` trên `lo/CAB-B01` (40 ảnh, 264 nhãn, 1.632 dòng pose) thu được **20 cờ OMS**, gồm **10 cờ mức `cao`**, **5 cờ mức `tb`** và **5 cờ mức `thap`**.
  - Dùng `src/xem.py oms lo/CAB-B01 <image_id>` mở ảnh xác nhận **100% (10/10) cờ OMS mức `cao`**, cùng 3 cờ `tb` và 2 cờ `thap` (`oms_0036`, `oms_0037`), ghi đầy đủ `I-014` đến `I-028` vào `ket-qua/issue_list.csv` kèm 15 ảnh bằng chứng trong `ket-qua/issue/oms_XXXX.png` (14 `loi_that`, 1 `hop_le`).
- **Kiểm tay mẫu ngoài cờ (OMS):** Mở kiểm tra ngẫu nhiên 5 ảnh OMS không bị script gắn cờ (`oms_0001`, `oms_0008`, `oms_0016`, `oms_0025`, `oms_0035`) → ghi nhận **0/5 ảnh có lỗi bỏ lọt**.
- **Kiểm chéo cho Bùi Quốc Bình (`2A202603260`):** Đã soát `todo1_hoso_phieu`, `todo2_hoso_chia_tap_ma_tran`, `tuychon_danh_tinh_nang_cao` (đã bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`, xử lý đúng ngoại lệ `source=synthetic` và bẫy `GPS tắt`), và đối chiếu số liệu phần Hồ sơ trong `report/team/group_report.md` (29 cờ, 26 mức `cao`) khớp 100% với đầu ra script trên `CAB-B01`.

## Điều rút ra

- **Cờ cần kiểm tay (`ghe_tre_khong_tre` ở `I-027` vs `I-028`):** Script chỉ đọc JSON không thể phân biệt một `child_seat` không có `person` đi kèm là ghế trống hay bị sót nhãn trẻ. Khi mở ảnh bằng `src/xem.py`, `oms_0036` (`#237`, `I-027`) lộ rõ có trẻ em ngồi trong ghế nhưng thiếu nhãn `person` (`loi_that`), còn `oms_0037` (`#242`, `I-028`) là ghế trẻ em trống hoàn toàn (`hop_le`). Do đó cờ này bắt buộc để mức `thap` và xác nhận bằng mắt người.
- **Lỗi có thể bỏ lọt ở nhánh OMS:** Script hiện tại chỉ phát hiện sai cấu trúc/thuộc tính/hình học cơ bản; các lỗi như bỏ sót hoàn toàn nhãn `person` ở ghế thường (không có `child_seat`), bỏ sót `item`, vẽ box quá lỏng hoặc mặt nạ dây bị lệch nhẹ nhưng không chạm cổ tay (`10`, `11`) sẽ không bị gắn cờ. Cách xử lý là duy trì bước bốc mẫu kiểm tay ngoài cờ (như 5 ảnh `oms_0001`, `0008`, `0016`, `0025`, `0035`) và yêu cầu QC mở ảnh với mọi cờ ứng viên mức thấp.
