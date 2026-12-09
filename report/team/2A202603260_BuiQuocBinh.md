# Báo cáo cá nhân · Day 23

- MSSV: `2A202603260`
- Họ và tên: Bùi Quốc Bình (Nhóm trưởng)
- Tên nhóm: HauTuocTreTuoi (`K5-L2`)

## Phần việc và bằng chứng

- **Setup & Tích hợp script:** Cập nhật danh sách nhóm và phân công trong `TEAM.md`, chạy kiểm thử trên lô luyện `luyen/CAB-L01` bằng `src/cham_report.py` và sinh `ket-qua/report_CAB-B01.csv`.
- **Hoàn thành quy tắc Hồ sơ trong `src/kiem_cabin.py`:**
  - `todo1_hoso_phieu` (đã bỏ `hoso_thieu_phieu_co_ban` khỏi `main()`): chỉ kiểm phiếu với `source=real`, phát hiện `thieu_phieu` (`cab_2033.mp4`, `cab_2275.mp4`), `phieu_sai_nguoi` (`cab_2094.mp4`), và `phieu_khong_hop_le` (`C021` đã rút, `C045` do `nhan_vien` tick thay người tham gia, `C026` thiếu mục `rut_lai`).
  - `todo2_hoso_chia_tap_ma_tran`: phát hiện `synth_trong_test` (`syn_0001.png`–`syn_0003.png`), `ro_ri_nguoi` (`P002` có `cab_2074.mp4` ở `train` và 5 clip ở `test`), và `o_thieu` ở ma trận phủ clip thật (`khau_trang|dem_ir`, `khau_trang|nang_gat`, `khau_trang|ham`).
  - `tuychon_danh_tinh_nang_cao` và tinh chỉnh `hoso_danh_tinh_co_ban`: bắt tên chữ thường (`tran.thi.binh_dms03.mp4` → `danh_tinh_ten_nang_cao`), toạ độ không kèm chữ GPS (`cab_2078.mp4` → `danh_tinh_gps_nang_cao`), biển số (`cab_2276.mp4` → `danh_tinh_bien_so`), đồng thời tránh cờ nhầm các ghi chú chỉ có chữ `GPS` không kèm toạ độ (`cab_2019.mp4`).
- **Xác nhận issue & Ô 4:** Ghi nhận `I-001` đến `I-013` nhánh `hoso` trong `ket-qua/issue_list.csv` kèm bảng, khoá dòng, cột bằng chứng và khởi tạo số liệu phần Hồ sơ trong `report/team/group_report.md`. Trên `luyen/CAB-L01`, nhánh `hoso` đạt 11/11 lỗi bắt buộc (100% recall, 0 cờ nhầm).

## Điều rút ra

- **Cờ dễ nhầm và cách xác nhận:** Ở `CAB-L01` (`cab_2019.mp4`: `GPS tắt`) và `CAB-B01` (`cab_2019.mp4`: `GPS tắt khi thu`), quy tắc đơn giản tìm chữ `GPS` sẽ báo nhầm vì ghi chú không chứa toạ độ vị trí. Cần kiểm tra trực tiếp cột `ghi_chu` trong `manifest.csv` và ràng buộc regex đi kèm cặp toạ độ số thay vì chỉ bắt từ khoá `GPS`.
- **Lỗi có thể bỏ lọt ở phần Hồ sơ:** Các tên riêng tiếng Việt không dấu viết liền hoặc không theo mẫu dấu chấm/gạch dưới phổ biến (hoặc thông tin cá nhân nằm trong nội dung video/âm thanh thay vì `file`/`ghi_chu`) sẽ không bị regex phát hiện nếu không có bước nghe/xem mẫu thủ công.
