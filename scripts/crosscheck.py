"""Soát chéo: một phiên AI độc lập (model khác, phiên mới, không tool) chỉ đọc đặc tả 1-task.md
và 5 tin nhắn chọn ngẫu nhiên, tự giải 8 trường, KHÔNG thấy ground truth. So với ground truth.
Usage: python3 scripts/crosscheck.py
"""
import csv, io, json, pathlib, random, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import llm
ROOT = pathlib.Path(__file__).resolve().parent.parent
F = ["intent", "from", "to", "date", "time", "seats", "seat_type", "missing"]
rows = list(csv.DictReader(open(ROOT / "ngay-21/2-dataset.csv", encoding="utf-8")))
pick = sorted(random.Random(21).sample([r["id"] for r in rows], 5))
gt = {r["id"]: r for r in rows}
spec = (ROOT / "ngay-21/1-task.md").read_text(encoding="utf-8")
msg = (f"Đặc tả:\n\n{spec}\n\nTự giải từng tin nhắn sau đúng theo đặc tả. Trả về một khối CSV header "
       "id,intent,from,to,date,time,seats,seat_type,missing,note (note: chỗ bạn thấy đặc tả còn mơ hồ, nếu có).\n\n"
       + "\n".join(f"{i} | {gt[i]['input']}" for i in pick))
raw = llm.ask("Bạn là người soát dataset độc lập, cẩn thận.", msg, "claude-opus-5-5")
m = re.search(r"(id,intent.*?)(```|$)", raw, re.S)
got = {r["id"].strip(): r for r in csv.DictReader(io.StringIO(m.group(1)))}
res = []
for i in pick:
    o = got.get(i, {})
    diff = {f: [gt[i][f], (o.get(f) or "").strip()] for f in F if gt[i][f].strip() != (o.get(f) or "").strip()}
    res.append({"id": i, "khop": f"{8-len(diff)}/8", "lech": diff, "note": (o.get("note") or "").strip()})
out = {"model": "claude-opus-5-5", "seed": 21, "ids": pick, "ket_qua": res, "raw": raw}
(ROOT / "ngay-21/bang-chung/soat-cheo-ai-doc-lap.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=2))
