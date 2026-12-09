"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict
import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Bắt dạng Ho_Ten và chữ GPS kèm toạ độ số."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|(?:GPS|gps)[^\d\n-]*-?\d{1,2}\.\d{2,}\s*,\s*-?\d{1,3}\.\d{2,}")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    cac_muc = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"].strip()
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật ({r['person_id']}) thiếu consent_id")
            continue
        phieu = L["phieu"].get(cid)
        if not phieu:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"mã phiếu {cid} không có trong phieu_dong_y.csv")
            continue
        if phieu["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} thuộc {phieu['person_id']}, manifest ghi {r['person_id']}")
        ly_do = []
        thieu_muc = [m for m in cac_muc if phieu.get(m) != "1"]
        if thieu_muc:
            ly_do.append("thiếu mục " + ",".join(thieu_muc))
        if phieu.get("nguoi_tick") != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={phieu.get('nguoi_tick')}")
        if phieu.get("trang_thai") == "da_rut":
            ly_do.append("trang_thai=da_rut")
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} ({r['person_id']}): " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_cua_nguoi = defaultdict(set)
    dem_ma_tran = Counter()
    for r in L["manifest"]:
        tep = r["file"]
        sp = L["chia_tap"].get(tep, "")
        if sp:
            tap_cua_nguoi[r["person_id"]].add(sp)
            if r["source"] != "real" and sp == "test":
                flag("hoso", tep, "split", "synth_trong_test", "cao", "Ô 3",
                     f"dữ liệu {r['source']} nằm trong tập test")
        if r["source"] == "real":
            nguoi = L["nguoi"].get(r["person_id"], {})
            phu_kien = nguoi.get("phu_kien", "")
            if phu_kien and r["light"]:
                dem_ma_tran[(phu_kien, r["light"])] += 1

    for pid, taps in sorted(tap_cua_nguoi.items()):
        if "train" in taps and "test" in taps:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} xuất hiện ở cả {', '.join(sorted(taps))}")

    mt = L["muc_tieu"]
    nguong = mt["muc_tieu_moi_o"]
    for pk in mt["hang"]:
        for lg in mt["cot"]:
            so_clip = dem_ma_tran[(pk, lg)]
            if so_clip < nguong:
                flag("hoso", "ma_tran", f"{pk}|{lg}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {lg}: {so_clip} clip thật < mục tiêu {nguong}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    # sự kiện -> (cột nhãn frame, giá trị khớp)
    KHOP = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for clip, fr in L["frames"].items():
        nhan = {int(r["frame"]): r for r in fr}
        tat_ca = L["events"].get(clip, [])
        # đoạn đảo (end < start) và quá ngắn đã có cờ riêng ở dms_bang_su_kien -> không đối chiếu frame
        evs = [e for e in tat_ca if int(e["end"]) >= int(e["start"])]
        # sự kiện chồng lên sự kiện cùng loại sẽ có cờ chong_lan (c2) -> cách sửa là xoá bản trùng,
        # không đối chiếu frame nữa để một lỗi không sinh hai cờ.
        chong = {e["row"] for e in evs for x in evs
                 if x is not e and x["event"] == e["event"]
                 and int(x["start"]) <= int(e["end"]) and int(e["start"]) <= int(x["end"])}
        evs_du_dai = [e for e in evs if e["row"] not in chong
                      and int(e["end"]) - int(e["start"]) + 1 >= SO_FRAME_TOI_THIEU.get(e["event"], 1)]

        # c1) nhãn frame ngoài tập giá trị (kể cả để trống)
        for cot, hop_le in GIA_TRI.items():
            sai = [int(r["frame"]) for r in fr if r[cot] not in hop_le]
            for a, b in gop_frame(sai):
                gt = sorted({nhan[f][cot] or "(trống)" for f in range(a, b + 1) if f in nhan})
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"{cot}={','.join(gt)} ngoài {hop_le} ({b-a+1} frame)")

        # a) sự kiện -> frame
        for e in evs_du_dai:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if ten not in KHOP:
                continue
            cot, gt = KHOP[ten]
            trong = [nhan[f] for f in range(s, t + 1) if f in nhan]
            if ten == "eyes_closed":
                mo = [int(r["frame"]) for r in trong if r["eye"] == "open"]
                for a, b in gop_frame(mo):
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: eyes_closed {s}-{t} nhưng eye=open ở {a}-{b} ({b-a+1} frame)")
            else:
                khop = sum(r[cot] == gt for r in trong)
                if trong and khop * 2 < len(trong):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"dòng {e['row']}: {ten} {s}-{t} chỉ {khop}/{len(trong)} frame {cot}={gt}")

        # b) frame -> sự kiện
        for ten, (cot, gt) in KHOP.items():
            # sự kiện gõ đảo vẫn là sự kiện có thật -> chuẩn hoá khoảng trước khi tính phủ
            doan_ev = [tuple(sorted((int(e["start"]), int(e["end"])))) for e in tat_ca if e["event"] == ten]
            for a, b in runs([r[cot] == gt for r in fr]):
                fa, fb = int(fr[a]["frame"]), int(fr[b]["frame"])
                dai = fb - fa + 1
                if dai < SO_FRAME_TOI_THIEU[ten]:
                    continue
                phu = max((max(0, min(fb, t) - max(fa, s) + 1) for s, t in doan_ev), default=0)
                if phu * 2 < dai:
                    flag("dms", clip, f"{fa}-{fb}", "frame_thieu_su_kien", "cao", "DMS",
                         f"{cot}={gt} liên tục {dai} frame, sự kiện {ten} chỉ phủ {phu} frame")

        # c2) hai sự kiện cùng loại chồng nhau
        theo_loai = defaultdict(list)
        for e in evs:
            theo_loai[e["event"]].append(e)
        for ten, ds in theo_loai.items():
            ds.sort(key=lambda e: int(e["start"]))
            for i, e1 in enumerate(ds):
                for e2 in ds[i + 1:]:
                    if int(e2["start"]) > int(e1["end"]):
                        break
                    s, t = min(int(e1["start"]), int(e2["start"])), max(int(e1["end"]), int(e2["end"]))
                    flag("dms", clip, f"{s}-{t}", "chong_lan", "cao", "DMS",
                         f"dòng {e1['row']} ({e1['start']}-{e1['end']}) và dòng {e2['row']} "
                         f"({e2['start']}-{e2['end']}) cùng {ten} chồng nhau")

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    TI_LE, TOI_THIEU = 0.45, 5
    for clip, fr in L["frames"].items():
        ear = {m: [] for m in ("mattrai", "matphai")}
        for r in fr:
            d = diem_dung_duoc(L, clip, int(r["frame"]))
            for m in ear:
                ear[m].append(ear_mat(d, m))
        thap = [False] * len(fr)
        mat_thap = [set() for _ in fr]
        muc_mo = {}
        for m, ds in ear.items():
            mo = [v for v, r in zip(ds, fr) if r["eye"] == "open" and v is not None]
            if not mo:
                continue
            muc_mo[m] = statistics.median(mo)
            for i, (v, r) in enumerate(zip(ds, fr)):
                if r["eye"] == "open" and v is not None and v < TI_LE * muc_mo[m]:
                    thap[i] = True; mat_thap[i].add(m)
        for a, b in runs(thap):
            if b - a + 1 < TOI_THIEU:
                continue
            fa, fb = int(fr[a]["frame"]), int(fr[b]["frame"])
            mats = sorted(set().union(*mat_thap[a:b + 1]))
            gt = [v for m in mats for v in ear[m][a:b + 1] if v is not None]
            flag("dms", clip, f"{fa}-{fb}", "ear_vs_nhan", "cao", "DMS × Bài 3",
                 f"eye=open {b-a+1} frame nhưng EAR {','.join(mats)} ~{statistics.median(gt):.2f} "
                 f"< 45% mức mở clip ({', '.join(f'{m} {v:.2f}' for m, v in muc_mo.items())})")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    bat = defaultdict(lambda: defaultdict(list))       # (quy_tac, clip) -> {frame: [chi tiết]}
    for (clip, frame), rows in sorted(L["diem"].items()):
        theo_group = defaultdict(list)
        for r in rows:
            theo_group[r["group"]].append(r)
        for g, rs in theo_group.items():
            dem = Counter(int(r["point_id"]) for r in rs)
            # (1) Point ID lặp trong cùng group
            lap = sorted(p for p, n in dem.items() if n > 1)
            if lap:
                bat[("trung_point_id", clip)][frame].append(f"{g}: lặp {lap}")
            # (2) skeleton thiếu hẳn: không có dòng nào của mọi điểm trong skeleton
            for sk, ps in SKELETON.items():
                if not any(p in dem for p in ps):
                    bat[("thieu_skeleton", clip)][frame].append(f"{g}: {sk}")
            # (3) vừa Occluded vừa Outside
            oo = sorted(int(r["point_id"]) for r in rs if r["occluded"] == "1" and r["outside"] == "1")
            if oo:
                bat[("occ_va_out", clip)][frame].append(f"{g}: điểm {oo}")
            # (4) trái/phải THEO ẢNH (chỉ điểm có toạ độ, không Outside)
            xs = defaultdict(list)
            for r in rs:
                if r["x"] != "" and r["outside"] == "0":
                    xs[r["skeleton"]].append(float(r["x"]))
            tb = {sk: statistics.mean(v) for sk, v in xs.items() if v}
            dao = [f"{a}>={b}" for a, b in (("mattrai", "matphai"), ("longmaytrai", "longmayphai"))
                   if a in tb and b in tb and tb[a] >= tb[b]]
            if dao:
                bat[("dao_trai_phai", clip)][frame].append(f"{g}: x " + ", ".join(dao))
    for (qt, clip), fr in sorted(bat.items()):
        for s, t in gop_frame(fr):
            mau = fr[s][0]
            flag("dms", clip, f"{s}-{t}", qt, "cao", "Bài 3", f"{t - s + 1} frame; f{s} {mau}")

def _pose_visible(r):
    return r is not None and r.get("x", "") != "" and r.get("occluded") == "0" and r.get("outside") == "0"

def _pose_co_toa_do(r):
    return r is not None and r.get("x", "") != "" and r.get("outside") == "0"

def _ve_mat_na(ann, w, h):
    im = Image.new("L", (w, h), 0)
    dr = ImageDraw.Draw(im)
    for poly in ann.get("segmentation", []):
        if len(poly) >= 6:
            pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly), 2)]
            dr.polygon(pts, fill=1)
    return np.array(im, dtype=bool)

def _tam_trong_hop(box_con, box_cha):
    cx = box_con[0] + box_con[2] / 2.0
    cy = box_con[1] + box_con[3] / 2.0
    return box_cha[0] <= cx <= box_cha[0] + box_cha[2] and box_cha[1] <= cy <= box_cha[1] + box_cha[3]

def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Gợi ý: vẽ polygon ra ảnh nhị phân bằng PIL.ImageDraw.polygon rồi so pixel (numpy).
    """
    ten = L["ten_lop"]
    kich_thuoc = {im["id"]: (int(im["width"]), int(im["height"])) for im in L["coco"].get("images", [])}
    for img, anns in sorted(L["anh"].items()):
        w, h = kich_thuoc.get(img, (1280, 800))
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        diags = [b for b in belts if b.get("attributes", {}).get("part") == "diagonal"]
        ghe_co_cheo = {b.get("attributes", {}).get("seat") for b in diags if b.get("attributes", {}).get("seat")}

        # 1) person belt=fastened thiếu mặt nạ diagonal
        for p in persons:
            at = p.get("attributes", {})
            seat = at.get("seat")
            if at.get("belt") != "fastened" or not seat:
                continue
            pts = L["pose"].get(p["id"], {})
            if pts and not (_pose_visible(pts.get(6)) or _pose_visible(pts.get(7))):
                # Hai vai đều không Visible -> thuộc quy tắc belt_khong_can_cu
                continue
            co_cheo_theo_ghe = seat in ghe_co_cheo
            co_cheo_trong_box = any(_tam_trong_hop(b["bbox"], p["bbox"]) for b in diags)
            if not co_cheo_theo_ghe and not co_cheo_trong_box:
                flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                     f"ghế {seat} belt=fastened nhưng thiếu mặt nạ diagonal")

        # Rasterize mặt nạ dây an toàn
        masks = {b["id"]: _ve_mat_na(b, w, h) for b in belts}

        # 2) Cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo
        for b in diags:
            mask = masks[b["id"]]
            for p in persons:
                pts = L["pose"].get(p["id"], {})
                co_tay_phu = []
                for k in (10, 11):
                    r = pts.get(k)
                    if not _pose_visible(r):
                        continue
                    ix, iy = int(round(float(r["x"]))), int(round(float(r["y"])))
                    if 0 <= ix < w and 0 <= iy < h and mask[iy, ix]:
                        co_tay_phu.append(k)
                if co_tay_phu:
                    flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ #{b['id']} phủ cổ tay Visible {co_tay_phu} của person #{p['id']}")

        # 3) Hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn
        for i in range(len(belts)):
            for j in range(i + 1, len(belts)):
                b1, b2 = belts[i], belts[j]
                m1, m2 = masks[b1["id"]], masks[b2["id"]]
                a1, a2 = int(m1.sum()), int(m2.sum())
                nho = min(a1, a2)
                if nho <= 0:
                    continue
                giao = int((m1 & m2).sum())
                if giao / nho > 0.30:
                    flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"mặt nạ #{b1['id']} và #{b2['id']} trùng {giao / nho:.0%} diện tích mặt nạ nhỏ hơn")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in sorted(L["anh"].items()):
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            pts = L["pose"].get(p["id"], {})
            if not pts:
                flag("oms", img, f"ann={p['id']}", "thieu_pose", "cao", "Bài 4",
                     f"person #{p['id']} không có skeleton pose nào")
                continue

            # 1) Điểm vừa occluded=1 vừa outside=1
            occ_out = sorted(k for k, r in pts.items() if r.get("occluded") == "1" and r.get("outside") == "1")
            if occ_out:
                flag("oms", img, f"ann={p['id']}", "pose_occ_out", "cao", "Bài 4",
                     f"pose #{p['id']} có điểm vừa occluded vừa outside: {occ_out}")

            # 2) Dưới 6 điểm Visible mà scope != UNCERTAIN_SCOPE (khi còn mốc đầu 1–5)
            so_vis = sum(1 for r in pts.values() if _pose_visible(r))
            co_moc_dau = any(_pose_co_toa_do(pts.get(k)) for k in MOC_DAU)
            co_scope = any(r.get("scope", "").strip() == "UNCERTAIN_SCOPE" for r in pts.values())
            if co_moc_dau and so_vis < NGUONG_POSE_VISIBLE and not co_scope:
                flag("oms", img, f"ann={p['id']}", "pose_thieu_scope", "cao", "Bài 4",
                     f"pose #{p['id']} chỉ {so_vis}/17 điểm Visible (còn mốc đầu) nhưng thiếu UNCERTAIN_SCOPE")

            # 3) Đảo L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay (10, 11).
            dao = []
            for r_id, l_id, ten_cap in ((6, 7, "vai"), (12, 13, "hong")):
                rr, rl = pts.get(r_id), pts.get(l_id)
                if _pose_co_toa_do(rr) and _pose_co_toa_do(rl):
                    if float(rl["x"]) > float(rr["x"]):
                        dao.append(f"{ten_cap} x({l_id})={float(rl['x']):.1f}>x({r_id})={float(rr['x']):.1f}")
            if dao:
                flag("oms", img, f"ann={p['id']}", "pose_dao_lr", "cao", "Bài 4",
                     f"pose #{p['id']} đảo L/R theo ảnh: " + "; ".join(dao))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ten_thuong = re.compile(
        r"(?<![A-Za-z0-9])(?:nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly)"
        r"\.[a-z]+(?:\.[a-z]+)+")
    gps_co_ban = re.compile(r"(?:GPS|gps)[^\d\n-]*-?\d{1,2}\.\d{2,}\s*,\s*-?\d{1,3}\.\d{2,}")
    toa_do = re.compile(r"(?<![0-9.])(-?\d{1,2}\.\d{3,})\s*,\s*(-?\d{1,3}\.\d{3,})(?![0-9.])")
    bien_so = re.compile(r"\b\d{2}[A-Z]{1,2}-\d{3,5}(?:\.\d{2})?\b")
    for r in L["manifest"]:
        van_ban = f"{r['file']} {r['ghi_chu']}"
        if ten_thuong.search(van_ban):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_ten_nang_cao", "cao", "Ô 2 (+)",
                 f"tên dạng chữ thường trong {r['file']}")
        if toa_do.search(van_ban) and not gps_co_ban.search(van_ban):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2 (+)",
                 f"toạ độ không nhãn GPS: {r['ghi_chu']}")
        m_bs = bien_so.search(van_ban)
        if m_bs:
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2 (+)",
                 f"lộ biển số {m_bs.group(0)} trong ghi_chu")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    # MAR ngáp ~0,6–1,1; nói ~0,15; ngậm ~0,05 (đo trên lô luyện) -> 0,5 tách rõ "miệng há to".
    MAR_CAO, TOI_THIEU = 0.5, 10
    for clip, fr in L["frames"].items():
        cao, mars = [], []
        for r in fr:
            v = mar(diem_dung_duoc(L, clip, int(r["frame"])))
            mars.append(v)
            cao.append(v is not None and v >= MAR_CAO and r["mouth"] not in ("yawn", "occluded"))
        for a, b in runs(cao):
            if b - a + 1 < TOI_THIEU:
                continue
            fa, fb = int(fr[a]["frame"]), int(fr[b]["frame"])
            nhan = Counter(r["mouth"] for r in fr[a:b + 1])
            flag("dms", clip, f"{fa}-{fb}", "mar_vs_nhan", "tb", "DMS × Bài 3 (+)",
                 f"MAR ~{statistics.median(mars[a:b + 1]):.2f} >= {MAR_CAO} trong {b-a+1} frame "
                 f"nhưng mouth={dict(nhan)}")

    # Số sự kiện theo kịch bản: chỉ xét clip có dữ liệu DMS trong lô.
    # Chỉ cờ khi kịch bản lệch CẢ events.csv LẪN số đoạn nhãn frame đủ dài: nếu một trong hai khớp,
    # chênh lệch là lỗi gán sự kiện (đã có cờ TODO-3 / su_kien_qua_ngan), không phải clip lệch kịch bản.
    KHOP = {"eyes_closed": ("eye", "closed"), "yawn": ("mouth", "yawn"), "phone": ("gaze", "phone")}
    for r in L["manifest"]:
        clip = os.path.splitext(r["file"])[0]
        kb = L["kich_ban"].get(r["scenario"])
        if clip not in L["frames"] or not kb:
            continue
        ky_vong = Counter()
        for muc in kb["su_kien_ky_vong"].split(";"):
            if "=" in muc:
                ten, n = muc.split("=")
                ky_vong[ten.strip()] = int(n)
        thuc_te = Counter(e["event"] for e in L["events"].get(clip, []))
        fr = L["frames"][clip]
        theo_frame = Counter()
        for ten, (cot, gt) in KHOP.items():
            n = sum(b - a + 1 >= SO_FRAME_TOI_THIEU[ten] for a, b in runs([x[cot] == gt for x in fr]))
            if n:
                theo_frame[ten] = n
        if ky_vong != thuc_te and ky_vong != theo_frame:
            flag("dms", clip, "", "lech_kich_ban", "tb", "Ô 1 × DMS (+)",
                 f"{r['scenario']} kỳ vọng {dict(ky_vong) or 'không sự kiện'}, "
                 f"events.csv có {dict(thuc_te) or 'không sự kiện'}, "
                 f"nhãn frame có {dict(theo_frame) or 'không đoạn nào'}")

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    vung = L["vung_ghe"]
    for img, anns in sorted(L["anh"].items()):
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        child_seats = [a for a in anns if ten[a["category_id"]] == "child_seat"]

        for p in persons:
            at = p.get("attributes", {})
            seat = at.get("seat")
            pts = L["pose"].get(p["id"], {})

            # 1) seat theo trung điểm hông (12–13) đọc từ so_do_ghe.json
            p12, p13 = pts.get(12), pts.get(13)
            if seat and _pose_co_toa_do(p12) and _pose_co_toa_do(p13):
                mx = (float(p12["x"]) + float(p13["x"])) / 2.0
                my = (float(p12["y"]) + float(p13["y"])) / 2.0
                ghe_hong = next(
                    (g for g, (x1, y1, x2, y2) in vung.items() if x1 <= mx <= x2 and y1 <= my <= y2),
                    None,
                )
                if ghe_hong and ghe_hong != seat:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "OMS (+)",
                         f"trung điểm hông ({mx:.0f},{my:.0f}) ở {ghe_hong} nhưng gán seat={seat}")

            # 2) belt=fastened mà hai vai (6, 7) đều không Visible
            if at.get("belt") == "fastened" and pts:
                if not _pose_visible(pts.get(6)) and not _pose_visible(pts.get(7)):
                    flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "OMS (+)",
                         f"person #{p['id']} ({seat}) belt=fastened nhưng cả hai vai (6, 7) không Visible")

        # 3) person nằm trong box child_seat nhưng khác seat; 4) child_seat không có trẻ
        for cs in child_seats:
            cs_seat = cs.get("attributes", {}).get("seat")
            co_tre = False
            for p in persons:
                p_at = p.get("attributes", {})
                p_seat = p_at.get("seat")
                trong_cs = _tam_trong_hop(p["bbox"], cs["bbox"])
                if trong_cs and cs_seat and p_seat and p_seat != cs_seat:
                    flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "OMS (+)",
                         f"person #{p['id']} (seat={p_seat}) nằm trong child_seat #{cs['id']} (seat={cs_seat})")
                if p_at.get("age") == "child" and ((cs_seat and p_seat == cs_seat) or trong_cs):
                    co_tre = True
            if not co_tre:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "OMS (+)",
                     f"child_seat #{cs['id']} ({cs_seat}) không có nhãn person child — cần mở ảnh kiểm tra")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    for clip, frs in L["frames"].items():
        ngoai, nhay, doc = defaultdict(list), defaultdict(list), defaultdict(list)
        chuan = {}                                      # frame -> {point: toạ độ chuẩn hoá theo hộp mặt}
        for fr in frs:
            f = int(fr["frame"])
            x1, y1, x2, y2 = (float(fr[k]) for k in ("face_x1", "face_y1", "face_x2", "face_y2"))
            w = x2 - x1
            d = diem_dung_duoc(L, clip, f)
            # (a) điểm Visible/Occluded có toạ độ nằm ngoài hộp mặt
            ra = sorted(p for p, (x, y) in d.items() if not (x1 <= x <= x2 and y1 <= y <= y2))
            if ra:
                ngoai[f].append(f"điểm {ra}")
            if w > 0:   # trừ chuyển động của cả khuôn mặt, đơn vị = bề rộng mặt
                chuan[f] = {p: ((x - x1) / w, (y - y1) / w) for p, (x, y) in d.items()}
            # (c) thứ tự dọc: mắt (14–29) < mũi (10–13) < miệng (30–49) theo y ảnh
            def ty(ps):
                v = [d[p][1] for p in ps if p in d]
                return statistics.mean(v) if v else None
            mat, mui, mieng = ty(range(14, 30)), ty(range(10, 14)), ty(range(30, 50))
            if None not in (mat, mui, mieng) and not (mat < mui < mieng):
                doc[f].append(f"y mắt={mat:.0f} mũi={mui:.0f} miệng={mieng:.0f}")
        # (b) skeleton nhảy: >= nửa số điểm của skeleton dịch > 10% bề rộng mặt so với frame trước
        #     rồi quay lại ở frame sau (gai 1 frame). Đổi trạng thái kéo dài (đảo trái/phải) hay một
        #     điểm lạc (diem_ngoai_hop) không tính là nhảy skeleton.
        for f in sorted(chuan):
            a, b, c = chuan.get(f - 1), chuan[f], chuan.get(f + 1)
            if a is None or c is None:
                continue
            lech = []
            for sk, ps in SKELETON.items():
                ps = [p for p in ps if p in a and p in b and p in c]
                ra = [p for p in ps if math.dist(a[p], b[p]) > 0.10 and math.dist(a[p], c[p]) <= 0.10]
                if ps and 2 * len(ra) >= len(ps):
                    lech.append(sk)
            if lech:
                nhay[f].append(f"{lech} nhảy >10% bề rộng mặt rồi quay lại")
        for qt, muc, fr in (("diem_ngoai_hop", "tb", ngoai), ("nhay_diem", "tb", nhay), ("thu_tu_doc", "thap", doc)):
            for s, t in gop_frame(fr):
                flag("dms", clip, f"{s}-{t}", qt, muc, "Bài 3", f"{t - s + 1} frame; f{s} {fr[s][0]}")

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
