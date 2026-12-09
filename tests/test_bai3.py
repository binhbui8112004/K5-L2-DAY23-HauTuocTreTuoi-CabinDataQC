"""Bộ thử 5 ca SAI / 5 ca ĐÚNG cho TODO-5 (Bài 3) — dữ liệu giả danh hoá, không có ảnh mặt.

Mỗi ca là một clip giả gồm 3 frame (0, 1, 2); ca sai cài lỗi ở frame 1–2 nên phải ra đúng
1 cờ với vi_tri "1-2". Ca đúng phải ra 0 cờ. Dùng chung cho ket-qua/prompt_ai.md.
Chạy: python -m unittest tests.test_bai3 -v
"""
import sys
import unittest
from collections import defaultdict
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc
from cabin_chuan import SKELETON

# Toạ độ một khuôn mặt nhìn thẳng (pixel, trái ảnh = x nhỏ).
_DAU = {"longmaytrai": (540, 290, 15, 0), "longmayphai": (680, 290, 15, 0), "songmui": (640, 320, 0, 22),
        "mattrai": (560, 335, 7, 0), "matphai": (670, 335, 7, 0), "moingoai": (600, 430, 8, 0),
        "moitrong": (615, 435, 8, 0)}


def mat_chuan(clip, frame):
    rows = []
    for sk, ps in SKELETON.items():
        x0, y0, dx, dy = _DAU[sk]
        for i, p in enumerate(ps):
            rows.append(dict(clip=clip, frame=str(frame), group="F1", skeleton=sk, point_id=str(p),
                             x=f"{x0 + dx * i:.1f}", y=f"{y0 + dy * i:.1f}", occluded="0", outside="0"))
    return rows


def _dat(rows, ps, **kw):
    for r in rows:
        if int(r["point_id"]) in ps:
            r.update(kw)


def _doi_x(rows, a, b):
    """Đổi toạ độ x giữa hai skeleton (giữ nhãn) -> đảo trái/phải theo ảnh."""
    xa = [r["x"] for r in rows if r["skeleton"] == a]
    xb = [r["x"] for r in rows if r["skeleton"] == b]
    for r in rows:
        if r["skeleton"] == a: r["x"] = xb.pop(0)
        elif r["skeleton"] == b: r["x"] = xa.pop(0)


def ca_sai_1(rows):  # Point ID 21 bị gõ thành 20
    _dat(rows, {21}, point_id="20")
    return rows

def ca_sai_2(rows):  # mất hẳn skeleton longmayphai (không còn dòng nào)
    return [r for r in rows if r["skeleton"] != "longmayphai"]

def ca_sai_3(rows):  # điểm 33 vừa Occluded vừa Outside
    _dat(rows, {33}, occluded="1", outside="1")
    return rows

def ca_sai_4(rows):  # mattrai nằm bên phải ảnh (đảo mắt)
    _doi_x(rows, "mattrai", "matphai")
    return rows

def ca_sai_5(rows):  # chỉ lông mày bị đảo
    _doi_x(rows, "longmaytrai", "longmayphai")
    return rows

def ca_dung_1(rows):  # mặt bình thường
    return rows

def ca_dung_2(rows):  # khẩu trang: môi Outside (x trống, occluded=0), mũi dưới Occluded
    _dat(rows, set(range(30, 50)), x="", y="", outside="1")
    _dat(rows, {12, 13}, occluded="1")
    return rows

def ca_dung_3(rows):  # lóa kính: cả mắt phải Occluded nhưng vẫn có toạ độ
    _dat(rows, set(range(22, 30)), occluded="1")
    return rows

def ca_dung_4(rows):  # quay đầu mạnh: hai mắt sát nhau nhưng vẫn đúng thứ tự
    for r in rows:
        if r["skeleton"] in ("mattrai", "longmaytrai"):
            r["x"] = f"{float(r['x']) + 90:.1f}"
    return rows

def ca_dung_5(rows):  # lông mày trái ra ngoài khung một phần (điểm 0, 1 Outside, x trống)
    _dat(rows, {0, 1}, x="", y="", outside="1")
    return rows


CA_SAI = {"ca_sai_1": (ca_sai_1, "trung_point_id"), "ca_sai_2": (ca_sai_2, "thieu_skeleton"),
          "ca_sai_3": (ca_sai_3, "occ_va_out"), "ca_sai_4": (ca_sai_4, "dao_trai_phai"),
          "ca_sai_5": (ca_sai_5, "dao_trai_phai")}
CA_DUNG = {"ca_dung_1": ca_dung_1, "ca_dung_2": ca_dung_2, "ca_dung_3": ca_dung_3,
           "ca_dung_4": ca_dung_4, "ca_dung_5": ca_dung_5}


def tao_dong(ten, loi):
    """3 frame; ca sai: frame 0 đúng, frame 1–2 có lỗi."""
    rows = mat_chuan(ten, 0)
    for f in (1, 2):
        rows += loi(mat_chuan(ten, f))
    return rows


def tat_ca_dong():
    rows = []
    for ten, (fn, _) in CA_SAI.items():
        rows += tao_dong(ten, fn)
    for ten, fn in CA_DUNG.items():
        rows += tao_dong(ten, fn)
    return rows


def chay_todo5(rows):
    diem = defaultdict(list)
    for r in rows:
        diem[(r["clip"], int(r["frame"]))].append(r)
    with patch.object(qc, "FLAGS", []):
        qc.todo5_bai3_cau_truc({"diem": diem})
        return list(qc.FLAGS)


class Bai3Test(unittest.TestCase):
    def test_5_ca_sai_ra_du_5_co(self):
        flags = chay_todo5(tat_ca_dong())
        for ten, (_, qt) in CA_SAI.items():
            got = [(f["quy_tac"], f["vi_tri"]) for f in flags if f["doi_tuong"] == ten]
            self.assertEqual(got, [(qt, "1-2")], ten)

    def test_5_ca_dung_ra_0_co(self):
        flags = chay_todo5(tat_ca_dong())
        for ten in CA_DUNG:
            self.assertEqual([f for f in flags if f["doi_tuong"] == ten], [], ten)


if __name__ == "__main__":
    unittest.main()
