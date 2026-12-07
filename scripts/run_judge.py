"""Chat Giám khảo: chấm reply theo C3 (prompt ở ngay-21/prompts/judge.md), phiên riêng, model khác App.
Judge chỉ nhận: id, tin nhắn khách, ground truth 8 trường, reply. Không thấy các trường App trích ra.
Usage: python3 scripts/run_judge.py --app ket-qua/raw/v1_app.csv --out ket-qua/raw/v1_judge.csv [--batch 8]
"""
import argparse, csv, io, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import llm

ROOT = pathlib.Path(__file__).resolve().parent.parent
JUDGE_MODEL = "claude-sonnet-5-5"
F = ["intent", "from", "to", "date", "time", "seats", "seat_type", "missing"]

def judge_prompt():
    t = (ROOT / "ngay-21/prompts/judge.md").read_text(encoding="utf-8")
    return re.search(r"```text\n(.*?)```", t, re.S).group(1).strip()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--dataset", default="ngay-21/2-dataset.csv")
    a = ap.parse_args()
    system = judge_prompt()
    gt = {r["id"]: r for r in csv.DictReader(open(ROOT / a.dataset, encoding="utf-8"))}
    app = list(csv.DictReader(open(ROOT / a.app, encoding="utf-8")))
    res, log = [], []
    for i in range(0, len(app), a.batch):
        chunk = app[i:i + a.batch]
        lines = [json.dumps({"id": x["id"], "customer_message": gt[x["id"]]["input"],
                             "expected": {f: gt[x["id"]][f] for f in F}, "ai_reply": x["reply"]},
                            ensure_ascii=False) for x in chunk]
        raw = llm.ask(system, "Score these rows:\n\n" + "\n".join(lines), JUDGE_MODEL)
        log.append({"batch": i // a.batch + 1, "model": JUDGE_MODEL, "ids": [x["id"] for x in chunk], "raw": raw})
        m = re.search(r"id,score,flag,reason.*", raw, re.S)
        got = {r["id"].strip(): r for r in csv.DictReader(io.StringIO(m.group(0).split("```")[0]))} if m else {}
        for x in chunk:
            r = got.get(x["id"])
            res.append({"id": x["id"], "judge_score": (r["score"] or "").strip() if r else "",
                        "judge_flag": (r["flag"] or "").strip().lower() if r else "",
                        "judge_reason": (r.get("reason") or "").strip() if r else "JUDGE_PARSE_ERROR"})
        print(f"judge batch {i // a.batch + 1}: parse được {sum(x['id'] in got for x in chunk)}/{len(chunk)}", flush=True)
    out = ROOT / a.out
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "judge_score", "judge_flag", "judge_reason"]); w.writeheader(); w.writerows(res)
    with open(out.with_suffix(".batches.jsonl"), "w", encoding="utf-8") as f:
        for b in log:
            f.write(json.dumps(b, ensure_ascii=False) + "\n")

if __name__ == "__main__":
    main()
