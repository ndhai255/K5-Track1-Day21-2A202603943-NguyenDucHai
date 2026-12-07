"""Phiếu tự kiểm của học viên (chấm mù) và so với kết quả AI.

  python3 scripts/phieu_hoc_vien.py tao   # tạo 4 phiếu trống trong ngay-21/hoc-vien/ (không ghi đè phiếu đã có)
  python3 scripts/phieu_hoc_vien.py so    # so phiếu đã điền với ground truth / nhãn AI / Judge

Phiếu không chứa đáp án, điểm Judge hay nhãn AI: điền xong mới chạy `so`.
"""
import csv
import sys

from _chung import DATASET, GOC, TRUONG, doc_csv

THU_MUC = GOC / "ngay-21" / "hoc-vien"
KET_QUA = GOC / "ket-qua"

TU_GIAI = ["A03", "A09", "A15", "A18", "A25", "A26"]      # ca khó, không trùng soát chéo
SOAT_CHEO = ["A06", "A10", "A14", "A21", "A23"]           # cùng 5 ca phiên AI đã soát


def ghi(ten, cot, dong):
    p = THU_MUC / ten
    if p.exists():
        print(f"  - giữ nguyên {p.relative_to(GOC)} (đã có)")
        return
    with open(p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cot)
        w.writeheader()
        w.writerows(dong)
    print(f"  + {p.relative_to(GOC)}")


def theo_id(duong_dan):
    return {r["id"]: r for r in doc_csv(duong_dan)[1]}


def tao():
    THU_MUC.mkdir(exist_ok=True)
    ds = theo_id(DATASET)
    app = {"v1": theo_id(KET_QUA / "raw" / "v1_app.csv"), "v2": theo_id(KET_QUA / "raw" / "v2_app.csv")}

    cot_giai = ["id", "input", *TRUONG, "ghi_chu"]
    ghi("1-tu-giai-dataset.csv", cot_giai,
        [{"id": i, "input": ds[i]["input"]} for i in TU_GIAI])
    ghi("2-soat-cheo-ban.csv", ["nguoi_soat", *cot_giai],
        [{"id": i, "input": ds[i]["input"]} for i in SOAT_CHEO])

    nhan = doc_csv(KET_QUA / "judge-cham-tay.csv")[1]
    ghi("3-cham-reply-v1.csv", ["id", "input", "missing_chuan", "reply", "diem", "ly_do"],
        [{"id": r["id"], "input": ds[r["id"]]["input"], "missing_chuan": ds[r["id"]]["missing"],
          "reply": app["v1"][r["id"]]["reply"]} for r in nhan])

    crit = doc_csv(KET_QUA / "kiem-tay-critical.csv")[1]
    ghi("4-kiem-critical.csv", ["id", "run", "input", "from", "to", "time", "reply", "critical", "ly_do"],
        [{"id": r["id"], "run": r["run"], "input": ds[r["id"]]["input"],
          **{k: app[r["run"]][r["id"]][k] for k in ("from", "to", "time", "reply")}} for r in crit])


def chuan(x):
    return " ".join((x or "").split()).lower()


def doc_phieu(ten):
    p = THU_MUC / ten
    if not p.exists():
        print(f"  (chưa có {ten})")
        return []
    dong = doc_csv(p)[1]
    return dong


def so_truong(ten, ds, nhan):
    dong = doc_phieu(ten)
    o_khop = o_tong = 0
    for r in dong:
        if not any(chuan(r.get(t)) for t in TRUONG):
            print(f"  {r['id']}: chưa điền"); continue
        lech = [f"{t}: bạn '{r.get(t, '')}' / GT '{ds[r['id']][t]}'"
                for t in TRUONG if chuan(r.get(t)) != chuan(ds[r["id"]][t])]
        o_khop += len(TRUONG) - len(lech); o_tong += len(TRUONG)
        print(f"  {r['id']}: {len(TRUONG) - len(lech)}/{len(TRUONG)}" + ("" if not lech else "  ← " + "; ".join(lech)))
    if o_tong:
        print(f"  {nhan}: {o_khop}/{o_tong} ô khớp ground truth")


def so():
    ds = theo_id(DATASET)

    print("1 · Tự giải dataset (so ground truth)")
    so_truong("1-tu-giai-dataset.csv", ds, "Tổng")

    print("\n2 · Soát chéo với bạn (so ground truth)")
    ten = {chuan(r.get("nguoi_soat")) for r in doc_phieu("2-soat-cheo-ban.csv")} - {""}
    if ten:
        print(f"  Người soát: {', '.join(sorted(ten))}")
    so_truong("2-soat-cheo-ban.csv", ds, "Tổng")

    print("\n3 · Chấm reply C3 (so nhãn AI và Judge v1)")
    ai = theo_id(KET_QUA / "judge-cham-tay.csv")
    judge = theo_id(KET_QUA / "v1.csv")
    k_ai = k_j = n = 0
    for r in doc_phieu("3-cham-reply-v1.csv"):
        d = (r.get("diem") or "").strip()
        if d not in {"0", "1", "2"}:
            print(f"  {r['id']}: chưa điền (0/1/2)"); continue
        a, j = ai[r["id"]]["hand_score"], judge[r["id"]]["judge_score"]
        n += 1; k_ai += d == a; k_j += d == j
        ghi_chu = "" if d == a == j else f"  ← AI {a}, Judge {j}"
        print(f"  {r['id']}: bạn {d}{ghi_chu}")
    if n:
        print(f"  Bạn khớp nhãn AI {k_ai}/{n}, khớp Judge {k_j}/{n} (ngưỡng dùng Judge: ≥ 6/8)")

    print("\n4 · Kiểm critical (so nhãn AI)")
    ai = {(r["id"], r["run"]): r for r in doc_csv(KET_QUA / "kiem-tay-critical.csv")[1]}
    k = n = 0
    doi_v2 = 0
    for r in doc_phieu("4-kiem-critical.csv"):
        d = (r.get("critical") or "").strip()
        if d not in {"0", "1"}:
            print(f"  {r['id']} {r['run']}: chưa điền (0/1)"); continue
        a = ai[(r["id"], r["run"])]["critical_reply"]
        n += 1; k += d == a
        if r["run"] == "v2":
            doi_v2 += int(d) - int(a)
        print(f"  {r['id']} {r['run']}: bạn {d}" + ("" if d == a else f"  ← AI {a}"))
    if n:
        print(f"  Bạn khớp nhãn AI {k}/{n}")
        crit_v2 = 7 + doi_v2
        print(f"  Theo nhãn của bạn: critical v1 = 4 (A23, A26 do code bắt không đổi), v2 = {crit_v2}"
              f" → {'Revert vẫn đúng (critical tăng)' if crit_v2 > 4 else 'critical không tăng → luật ra Iterate, phải sửa 5-decision.md'}")


if __name__ == "__main__":
    lenh = sys.argv[1] if len(sys.argv) > 1 else ""
    if lenh == "tao":
        tao()
    elif lenh == "so":
        so()
    else:
        print(__doc__)
