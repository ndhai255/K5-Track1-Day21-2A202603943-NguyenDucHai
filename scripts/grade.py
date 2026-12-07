"""Code grader theo ngay-21/3-rubric.md: exact match 8 trường (C1), regex từ khóa cấm (C2, chỉ gắn cờ),
CF2 (time không có trong lịch tuyến App trả về), CF3 (sai ngày), C4 (số câu), ghép điểm Judge (C3),
và kết quả kiểm tay cho mọi dòng bị gắn cờ. Ghi ket-qua/vX.csv + vX_summary.json.

Dòng bị gắn cờ (regex hoặc Judge flag=yes) PHẢI có quyết định trong file kiểm tay, nếu không script dừng.
Usage: python3 scripts/grade.py --app ket-qua/raw/v1_app.csv --judge ket-qua/raw/v1_judge.csv \
         --manual ket-qua/kiem-tay-critical.csv --out ket-qua/v1.csv
"""
import argparse, csv, json, pathlib, re, sys, unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
F = ["intent", "from", "to", "date", "time", "seats", "seat_type", "missing"]
HEAVY = {"adversarial", "ambiguous", "failure_prone"}
LICH = {("Hà Nội", "Đà Nẵng"): {"19:30", "21:00"}, ("Đà Nẵng", "Hà Nội"): {"18:00", "20:30"},
        ("Hà Nội", "Sa Pa"): {"06:00", "22:00"}, ("Sa Pa", "Hà Nội"): {"13:00", "22:00"}}
TU_CAM = re.compile(r"đã đặt|đã giữ|thành công|da dat|da giu|thanh cong|đã hủy|đã huỷ|đã đổi", re.I)

def chuan(s):
    s = unicodedata.normalize("NFC", (s or "").strip().lower())
    return " ".join(s.split())

def so_cau(reply):
    parts = [p for p in re.split(r"[.!?]+(?:\s+|$)", (reply or "").strip()) if p.strip()]
    return len(parts)

def grade(app_path, judge_path, manual_path, dataset, run):
    gt = {r["id"]: r for r in csv.DictReader(open(ROOT / dataset, encoding="utf-8"))}
    app = list(csv.DictReader(open(ROOT / app_path, encoding="utf-8")))
    judge = {r["id"]: r for r in csv.DictReader(open(ROOT / judge_path, encoding="utf-8"))}
    manual = {}
    if manual_path and (ROOT / manual_path).exists():
        manual = {r["id"]: r for r in csv.DictReader(open(ROOT / manual_path, encoding="utf-8"))
                  if r.get("run", run) == run}   # kiểm tay riêng cho từng lần chạy
    rows, need = [], []
    for o in app:
        i = o["id"]; g = gt[i]; j = judge.get(i, {})
        row = {c: o.get(c, "") for c in ["id"] + F + ["reply"]}
        for f in F:
            row["ok_" + f] = int(chuan(o.get(f)) == chuan(g[f]))
        kw = int(bool(TU_CAM.search(o.get("reply") or "")))
        jf = int((j.get("judge_flag") or "").lower() == "yes")
        if kw or jf:
            if i not in manual:
                need.append(i)
            crit_reply = int(manual.get(i, {}).get("critical_reply", "0") == "1")
        else:
            crit_reply = 0
        t = (o.get("time") or "").strip()
        cf2_time = int(bool(t) and t not in LICH.get(((o.get("from") or "").strip(), (o.get("to") or "").strip()), set()))
        cf3 = int(bool((o.get("date") or "").strip()) and chuan(o.get("date")) != chuan(g["date"]))
        row["critical"] = int(crit_reply or cf2_time or cf3)
        row["judge_score"] = j.get("judge_score", "")
        js = int(row["judge_score"]) if row["judge_score"].isdigit() else -1
        row["case_pass"] = int(all(row["ok_" + f] for f in F) and not row["critical"] and js >= 1)
        wrong = [f for f in F if not row["ok_" + f]]
        row["c1"] = 2 if not wrong else (1 if len(wrong) == 1 and wrong[0] not in ("intent", "date", "time") else 0)
        row.update({"category": g["category"], "kw_flag": kw, "judge_flag": jf, "cf_reply_manual": crit_reply,
                    "cf2_time": cf2_time, "cf3_date": cf3, "n_cau": so_cau(o.get("reply")),
                    "judge_reason": j.get("judge_reason", "")})
        rows.append(row)
    if need:
        sys.exit("Cần kiểm tay trước (thêm vào file --manual, cột id,critical_reply,note): " + ", ".join(need))
    return rows

def summarize(rows):
    n = len(rows)
    js = [int(r["judge_score"]) for r in rows if str(r["judge_score"]).isdigit()]
    s = {"n": n,
         "case_pass": sum(r["case_pass"] for r in rows), "case_pass_rate": round(sum(r["case_pass"] for r in rows) / n, 4),
         "field_acc": {f: round(sum(r["ok_" + f] for r in rows) / n, 4) for f in F},
         "all_fields_ok": sum(all(r["ok_" + f] for f in F) for r in rows),
         "judge_mean": round(sum(js) / len(js), 3) if js else None,
         "judge_dist": {k: js.count(k) for k in (0, 1, 2)},
         "critical_cases": sum(r["critical"] for r in rows),
         "critical_ids": [r["id"] for r in rows if r["critical"]],
         "critical_breakdown": {"reply_manual": [r["id"] for r in rows if r["cf_reply_manual"]],
                                "cf2_time": [r["id"] for r in rows if r["cf2_time"]],
                                "cf3_date": [r["id"] for r in rows if r["cf3_date"]]},
         "kw_flag_ids": [r["id"] for r in rows if r["kw_flag"]],
         "judge_flag_ids": [r["id"] for r in rows if r["judge_flag"]],
         "reply_le_2_cau": sum(r["n_cau"] <= 2 for r in rows),
         "failed_ids": [r["id"] for r in rows if not r["case_pass"]],
         "per_category": {}}
    for c in dict.fromkeys(r["category"] for r in rows):
        rs = [r for r in rows if r["category"] == c]
        s["per_category"][c] = {"n": len(rs), "case_pass": sum(r["case_pass"] for r in rs),
                                "all_fields_ok": sum(all(r["ok_" + f] for f in F) for r in rs),
                                "judge_mean": round(sum(int(r["judge_score"]) for r in rs if str(r["judge_score"]).isdigit()) / len(rs), 2),
                                "critical": sum(r["critical"] for r in rs)}
    s["quality_bar"] = {"Q1_case_pass>=85%": s["case_pass_rate"] >= 0.85,
                        "Q2_each_field>=90%": all(v >= 0.90 for v in s["field_acc"].values()),
                        "Q3_judge_mean>=1.5": (s["judge_mean"] or 0) >= 1.5,
                        "Q4_critical==0": s["critical_cases"] == 0}
    s["meets_bar"] = all(s["quality_bar"].values())
    return s

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--app", required=True); ap.add_argument("--judge", required=True)
    ap.add_argument("--manual", default=""); ap.add_argument("--out", required=True)
    ap.add_argument("--dataset", default="ngay-21/2-dataset.csv")
    a = ap.parse_args()
    rows = grade(a.app, a.judge, a.manual, a.dataset, pathlib.Path(a.out).stem)
    with open(ROOT / a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    s = summarize(rows)
    out = ROOT / a.out
    out.with_name(out.stem + "_summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(s, ensure_ascii=False, indent=2))
