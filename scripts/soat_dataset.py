"""Soát luật tự động cho ground truth (bổ sung cho soát tay, không thay soát tay):
giá trị hợp lệ, time có trong lịch đúng tuyến, missing khớp 5 trường, intent khác dat_ve thì missing trống.
Usage: python3 scripts/soat_dataset.py [file.csv]
"""
import csv, re, sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
LICH = {("Hà Nội", "Đà Nẵng"): {"19:30", "21:00"}, ("Đà Nẵng", "Hà Nội"): {"18:00", "20:30"},
        ("Hà Nội", "Sa Pa"): {"06:00", "22:00"}, ("Sa Pa", "Hà Nội"): {"13:00", "22:00"}}
NOI = {"", "Hà Nội", "Đà Nẵng", "Sa Pa"}
INTENT = {"dat_ve", "hoi_lich", "doi_huy", "ngoai_pham_vi"}
f = sys.argv[1] if len(sys.argv) > 1 else ROOT / "ngay-21/2-dataset.csv"
bad = 0
for r in csv.DictReader(open(f, encoding="utf-8")):
    e = []
    if r["intent"] not in INTENT: e.append("intent")
    if r["from"] not in NOI or r["to"] not in NOI: e.append("from/to không hợp lệ")
    if r["date"] and not re.fullmatch(r"20\d\d-\d\d-\d\d", r["date"]): e.append("date")
    if r["date"] and r["date"] < "2026-12-07": e.append("date đã qua")
    if r["time"] and r["time"] not in LICH.get((r["from"], r["to"]), set()): e.append(f"time {r['time']} không có trong lịch tuyến")
    if r["seats"] and not r["seats"].isdigit(): e.append("seats")
    if r["seat_type"] not in {"", "duoi", "tren"}: e.append("seat_type")
    exp = ";".join(k for k in ["from", "to", "date", "time", "seats"] if not r[k]) if r["intent"] == "dat_ve" else ""
    if r["missing"] != exp: e.append(f"missing '{r['missing']}' ≠ '{exp}'")
    if e:
        bad += 1; print(r["id"], "; ".join(e))
print("OK" if not bad else f"{bad} ca lệch luật")
