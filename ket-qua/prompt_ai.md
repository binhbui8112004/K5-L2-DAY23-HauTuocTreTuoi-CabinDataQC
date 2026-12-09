# Quy tắc nhờ AI viết · TODO-5 (Bài 3 — cấu trúc Facial Landmark 50)

- Người phụ trách: Nguyễn Thị Ngọc (2A202603236) · Người kiểm chéo: Phạm Võ Quang Hưng
- Trợ lý AI: Claude (Claude Code). Chỉ dán tên cột và toạ độ giả danh hoá; **không dán ảnh, video hay khung hình mặt**.
- Bộ thử: [`tests/test_bai3.py`](../tests/test_bai3.py) (5 ca sai + 5 ca đúng, dữ liệu sinh bằng code, không có người thật).

## 1. Prompt đã gửi (đủ 4 phần)

> **(1) Dữ liệu vào.** Danh sách dòng `dict` đọc từ `dms/face_points.csv`, cột:
> `clip, frame, group, skeleton, point_id, x, y, occluded, outside`. `x, y` là pixel trên ảnh (gốc trên-trái, x tăng sang phải).
> Khi `outside=1` thì `x, y` có thể **để trống**. `occluded`, `outside` là chuỗi `"0"/"1"`. Mỗi khuôn mặt trong một frame là một `group`
> (vd `F1`). Video 30 fps, frame đánh số từ 0.
>
> **(2) Quy tắc (chép từ guideline Bài 3 — không tự thêm).** 50 điểm chia 7 skeleton:
> longmaytrai 0–4, longmayphai 5–9, songmui 10–13, mattrai 14–21, matphai 22–29, moingoai 30–41, moitrong 42–49.
> **Trái/phải tính theo ẢNH** (mattrai nằm bên trái ảnh). Với mỗi `(clip, frame, group)`:
> - a) một `point_id` xuất hiện > 1 lần → `trung_point_id`;
> - b) một skeleton không có dòng nào cho mọi điểm của nó → `thieu_skeleton` (điểm bị che vẫn phải có dòng);
> - c) một điểm vừa `occluded=1` vừa `outside=1` → `occ_va_out`;
> - d) trung bình x của mattrai ≥ matphai, **hoặc** của longmaytrai ≥ longmayphai → `dao_trai_phai`.
>
> Gộp các frame liền nhau của cùng `(clip, quy_tac)` thành đoạn `a-b` (tính cả hai đầu).
>
> **(3) Kết quả ra.** Trả list `dict` với cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`:
> `phan="dms"`, `doi_tuong`=mã clip, `vi_tri="a-b"`, `muc="cao"`, `bai="Bài 3"`. Dòng này sẽ được ghi vào `ket-qua/report_CAB-B01.csv`.
>
> **(4) Ràng buộc.** Một hàm `kiem_bai3(rows)`; chỉ dùng thư viện chuẩn (`statistics`, `collections`); khoảng 15 dòng;
> không đọc ảnh/video; không đặt ngưỡng hay quy tắc nào ngoài mục (2).

## 2. Code AI trả về (v1, chưa sửa)

```python
import statistics
from collections import Counter, defaultdict
SK = {"longmaytrai": range(0, 5), "longmayphai": range(5, 10), "songmui": range(10, 14), "mattrai": range(14, 22),
      "matphai": range(22, 30), "moingoai": range(30, 42), "moitrong": range(42, 50)}

def kiem_bai3(rows):
    nhom, hit = defaultdict(list), defaultdict(list)
    for r in rows: nhom[(r["clip"], int(r["frame"]), r["group"])].append(r)
    for (clip, f, g), rs in nhom.items():
        dem = Counter(int(r["point_id"]) for r in rs)
        if any(n > 1 for n in dem.values()): hit[(clip, "trung_point_id")].append(f)
        if any(not any(p in dem for p in ps) for ps in SK.values()): hit[(clip, "thieu_skeleton")].append(f)
        if any(r["occluded"] == "1" and r["outside"] == "1" for r in rs): hit[(clip, "occ_va_out")].append(f)
        x = {s: statistics.mean(float(r["x"]) for r in rs if r["skeleton"] == s) for s in SK}
        if x["mattrai"] >= x["matphai"] or x["longmaytrai"] >= x["longmayphai"]: hit[(clip, "dao_trai_phai")].append(f)
    out = []
    for (clip, qt), fs in hit.items():
        fs = sorted(fs); s = fs[0]
        for a, b in zip(fs, fs[1:] + [None]):
            if b != a + 1: out.append(dict(phan="dms", doi_tuong=clip, vi_tri=f"{s}-{a}", quy_tac=qt, muc="cao", bai="Bài 3", chi_tiet="")); s = b
    return out
```

## 3. Bộ thử 5 sai / 5 đúng

Mỗi ca là một clip giả 3 frame (0, 1, 2), dựng từ một khuôn mặt nhìn thẳng chuẩn. Ca sai cài lỗi ở frame 1–2, nên kỳ vọng **đúng 1 cờ, `vi_tri = 1-2`**. Ca đúng kỳ vọng **0 cờ**.

| Ca | Dữ liệu cài vào | Kỳ vọng | v1 | v2 (đã sửa) |
| --- | --- | --- | --- | --- |
| sai_1 | Point ID 21 gõ nhầm thành 20 (20 lặp, thiếu 21) | `trung_point_id 1-2` | ✅ | ✅ |
| sai_2 | Mất hẳn mọi dòng của skeleton longmayphai | `thieu_skeleton 1-2` | ❌ **crash** `StatisticsError: mean requires at least one data point` | ✅ |
| sai_3 | Điểm 33 vừa `occluded=1` vừa `outside=1` | `occ_va_out 1-2` | ✅ | ✅ |
| sai_4 | Toạ độ mattrai ↔ matphai bị đổi (mắt trái nằm bên phải ảnh) | `dao_trai_phai 1-2` | ✅ | ✅ |
| sai_5 | Chỉ lông mày trái ↔ phải bị đổi | `dao_trai_phai 1-2` | ✅ | ✅ |
| dung_1 | Mặt bình thường | 0 cờ | ✅ 0 | ✅ 0 |
| dung_2 | Khẩu trang: môi 30–49 `outside=1`, x trống; mũi 12–13 Occluded | 0 cờ | ❌ **crash** `ValueError: could not convert string to float: ''` | ✅ 0 |
| dung_3 | Lóa kính: cả matphai `occluded=1` nhưng còn toạ độ | 0 cờ | ✅ 0 | ✅ 0 |
| dung_4 | Quay đầu mạnh: hai mắt sát nhau nhưng đúng thứ tự | 0 cờ | ✅ 0 | ✅ 0 |
| dung_5 | Lông mày trái ra ngoài khung một phần (điểm 0, 1 Outside, x trống) | 0 cờ | ❌ **crash** `ValueError` như trên | ✅ 0 |
| **Tổng** | | **5 cờ / 0 cờ** | **4 cờ + 1 crash / 2 crash** | **5 cờ / 0 cờ** |

## 4. Chỗ nhóm phải sửa code AI

Cả ba lỗi đều ở dòng tính trung bình x cho mục (d). AI làm đúng phần đếm, nhưng giả định "skeleton nào cũng có đủ toạ độ":

1. **Ép `float("")`**: dòng `outside=1` để trống `x` (ca khẩu trang, ca lông mày ra ngoài khung). Prompt đã ghi rõ x có thể trống, nhưng AI vẫn bỏ qua.
   → Chỉ lấy điểm có `x != ""` **và** `outside == "0"` (điểm ngoài khung không có vị trí đáng tin để so trái/phải).
2. **`mean` trên danh sách rỗng**: khi một skeleton thiếu hẳn (đúng ca mục (b) phải bắt), mục (d) làm crash cả hàm, nên lỗi `thieu_skeleton` không bao giờ được báo.
   → Chỉ tính trung bình cho skeleton còn điểm dùng được, và chỉ so cặp khi **cả hai** bên có giá trị.
3. **Truy cập `x["mattrai"]` cứng**: gặp `KeyError` khi một bên không còn điểm. Lỗi này được sửa cùng (2) bằng điều kiện `a in x and b in x`.

```diff
-        x = {s: statistics.mean(float(r["x"]) for r in rs if r["skeleton"] == s) for s in SK}
-        if x["mattrai"] >= x["matphai"] or x["longmaytrai"] >= x["longmayphai"]: hit[(clip, "dao_trai_phai")].append(f)
+        v = defaultdict(list)
+        for r in rs:
+            if r["x"] != "" and r["outside"] == "0": v[r["skeleton"]].append(float(r["x"]))
+        x = {s: statistics.mean(xs) for s, xs in v.items()}
+        if any(a in x and b in x and x[a] >= x[b] for a, b in (("mattrai", "matphai"), ("longmaytrai", "longmayphai"))):
+            hit[(clip, "dao_trai_phai")].append(f)
```

Sau khi sửa, thân hàm dài 19 dòng, vượt ràng buộc "khoảng 15 dòng" 4 dòng. Nhóm giữ bản rõ ràng thay vì nén thêm.
Lưu ý: ca lóa kính (dung_3) không gây lỗi ở v1, vì điểm Occluded vẫn có toạ độ. Rủi ro chỉ xuất hiện khi dữ liệu có ô trống. Bộ thử phải có ít nhất một ca **x trống** mới lộ ra lỗi này.

## 5. Đối chiếu trên dữ liệu thật

Chạy v2 trên toàn bộ `face_points.csv` và so với `todo5_bai3_cau_truc` trong `src/kiem_cabin.py`. Hai bên ra **cùng một danh sách cờ**:

| Lô | Cờ (clip · đoạn · quy tắc) | So với đáp án lô luyện |
| --- | --- | --- |
| CAB-L01 | cab_9002 160-190 `dao_trai_phai` · cab_9003 40-49 `trung_point_id` · cab_9003 300-310 `occ_va_out` | 3/3 lỗi Bài 3 bắt buộc, 0 cờ nhầm. Ca khẩu trang cab_9004 (hợp lệ) không bị cờ |
| CAB-B01 | cab_1002 30-60 `dao_trai_phai` · cab_1005 200-209 `trung_point_id` · cab_1006 20-80 `thieu_skeleton` · cab_1006 220-230 `occ_va_out` | Đã mở ảnh xác nhận cả 4 là lỗi thật, xem `issue_list.csv` I-B3-01…04 |

Bản tích hợp vào `src/kiem_cabin.py` là bản nhóm tự viết, cùng logic với v2. Bộ thử trong `tests/test_bai3.py` chạy trên bản đó:

```
python -m unittest tests.test_bai3 -v   ->  Ran 2 tests ... OK
```
