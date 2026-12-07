"""Chat App: chạy prompt app (v1/v2) trên dataset theo lô, CHỈ gửi id + input (không ground truth, không rubric).
Mỗi lô là một phiên claude -p mới, không tool, cwd rỗng (xem llm.py) => App không đọc được file nào trong repo.
Tin nhắn mỗi lô theo đúng mẫu ở docs/06-run.md.
Usage: python3 scripts/run_app.py --prompt ngay-21/prompts/app-v1.md --out ket-qua/raw/v1_app.csv [--ids A01,A02] [--batch 8]
"""
import argparse, csv, io, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import llm

ROOT = pathlib.Path(__file__).resolve().parent.parent
APP_MODEL = "claude-haiku-5-5"          # cùng model cho v1 và v2
COLS = ["id", "intent", "from", "to", "date", "time", "seats", "seat_type", "missing", "reply"]
BATCH_MSG = """Dưới đây là các tin nhắn khách, mỗi tin có id. Xử lý TỪNG tin độc lập theo đúng hướng dẫn ở trên,
như thể đó là tin nhắn duy nhất. Trả về đúng một khối CSV, header:
id,intent,from,to,date,time,seats,seat_type,missing,reply
Bọc mọi trường chữ trong dấu ngoặc kép. Không giải thích thêm.

"""

def app_prompt(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    m = re.search(r"```text\n(.*?)```", text, re.S)
    return m.group(1).strip()

def parse_csv(raw):
    m = re.search(r"```(?:csv)?\n(.*?)```", raw, re.S)
    body = m.group(1) if m else raw
    i = body.find("id,intent")
    return list(csv.DictReader(io.StringIO(body[i:]))) if i >= 0 else []

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--ids", default="")
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--dataset", default="ngay-21/2-dataset.csv")
    a = ap.parse_args()
    system = app_prompt(a.prompt)
    rows = list(csv.DictReader(open(ROOT / a.dataset, encoding="utf-8")))
    if a.ids:
        want = a.ids.split(",")
        rows = [r for r in rows if r["id"] in want]
    out_rows, log = [], []
    for i in range(0, len(rows), a.batch):
        chunk = rows[i:i + a.batch]
        msg = BATCH_MSG + "\n".join(f"{r['id']} | {r['input']}" for r in chunk)
        raw = llm.ask(system, msg, APP_MODEL)
        got = {}
        for x in parse_csv(raw):
            got.setdefault((x.get("id") or "").strip(), x)
        log.append({"batch": i // a.batch + 1, "model": APP_MODEL, "ids": [r["id"] for r in chunk], "message": msg, "raw": raw})
        for r in chunk:
            x = got.get(r["id"])
            out_rows.append({c: ((x.get(c) or "").strip() if x else ("APP_PARSE_ERROR" if c == "reply" else "")) for c in COLS} | {"id": r["id"]})
        print(f"batch {i // a.batch + 1}: {len(chunk)} ca, parse được {sum(r['id'] in got for r in chunk)}", flush=True)
    out = ROOT / a.out
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(out_rows)
    with open(out.with_suffix(".batches.jsonl"), "w", encoding="utf-8") as f:
        for b in log:
            f.write(json.dumps(b, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()
