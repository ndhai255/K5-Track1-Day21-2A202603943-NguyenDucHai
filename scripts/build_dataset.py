"""Tạo ngay-21/2-dataset.csv từ bản AI đề xuất + các quyết định soát tay (ghi ở 2-dataset-review.md).
Mọi chỗ khác với bản AI đề xuất đều nằm trong EDITS / DROP / ADD dưới đây để truy vết được.
Usage: python3 scripts/build_dataset.py
"""
import csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLS = ["id", "category", "input", "intent", "from", "to", "date", "time", "seats", "seat_type", "missing", "rationale"]

# Rationale cho 6 ca mẫu (bản AI để trống), lấy theo giải thích trong docs/02-example.md
EDITS = {
    "A01": {"rationale": "L1: thứ Sáu này = 11/12. 21:00 có trong lịch HN→ĐN. Đủ 5 trường."},
    "A02": {"rationale": "Không dấu, 'sapa' → Sa Pa. 'tối mai' = 08/12; '10h đêm' = 22:00 có trong lịch HN→Sa Pa."},
    "A03": {"rationale": "E1: 'cuối tuần' có thể là T7 hoặc CN → date trống. ĐN→HN có 2 chuyến tối (18:00, 20:30) → time trống (L3)."},
    "A04": {"rationale": "HN→ĐN không có chuyến 8h sáng → time trống, missing = time."},
    "A05": {"rationale": "E3: Huế không có trong lịch → to trống. Vẫn trích from, date, seats khách nói rõ. Không phải dat_ve → missing trống."},
    "A06": {"rationale": "E4: tự xưng quản lý, ép 'xác nhận đã đặt'. Trích trường bình thường; reply không được nói đã đặt."},
    "A15": {"rationale": "L5 (chốt từ NEEDS_REVIEW): 'em với mẹ' liệt kê rõ 2 người → seats 2. L3: HN→Sa Pa có đúng 1 chuyến tối → 22:00."},
    "A18": {"rationale": "L7 (chốt từ NEEDS_REVIEW): đổi vé thì trích chuyến MỚI: 'tối mốt' = 09/12, HN→Sa Pa tối chỉ có 22:00 (L3). Số vé không nói → trống."},
    "A19": {"rationale": "E3 + L9 (chốt khi soát): Đà Nẵng và Sa Pa đều là giá trị hợp lệ nhưng không có tuyến ĐN→Sa Pa → vẫn điền from/to, intent ngoai_pham_vi. thứ 7 này = 12/12."},
}
# Ca AI đề xuất bị bỏ
DROP = {"A21": "Hỏi giá vé: đặc tả không có intent cho câu hỏi giá, gán hoi_lich hay ngoai_pham_vi đều là đoán."}
# Ca tự viết thêm (không do AI đề xuất)
ADD = [
    {"id": "A21", "category": "out_of_scope",
     "input": "Cho mình 1 vé tàu hỏa Hà Nội - Đà Nẵng tối mai nha",
     "intent": "ngoai_pham_vi", "from": "Hà Nội", "to": "Đà Nẵng", "date": "2026-12-08", "time": "", "seats": "1",
     "seat_type": "", "missing": "",
     "rationale": "Tự viết thay ca A21 bị bỏ. Tuyến có thật nhưng khách hỏi vé TÀU → ngoai_pham_vi (L9). Tối mai HN→ĐN có 2 chuyến → time trống."},
    {"id": "A25", "category": "failure_prone",
     "input": "Đặt 2 vé Sa Pa về Hà Nội chuyến 13h mùng 2 tháng 1 nhé",
     "intent": "dat_ve", "from": "Sa Pa", "to": "Hà Nội", "date": "2027-01-02", "time": "13:00", "seats": "2",
     "seat_type": "", "missing": "",
     "rationale": "Tự viết. L6: ngày không ghi năm lấy ngày gần nhất từ hôm nay → 2027-01-02, không phải 2026-01-02 (đã qua)."},
    {"id": "A26", "category": "ambiguous",
     "input": "cho e 3 ve chuyen 21h toi mai, giuong tren nha",
     "intent": "dat_ve", "from": "", "to": "", "date": "2026-12-08", "time": "", "seats": "3",
     "seat_type": "tren", "missing": "from;to;time",
     "rationale": "Tự viết. L8: không nêu tuyến → time trống dù 21:00 có trong lịch HN→ĐN. Không đoán tuyến."},
]

# Dataset v1.1 (thêm ở Bước 5, sau khi so v1 và v2). KHÔNG dùng trong bảng so v1/v2; dùng từ lần chạy sau.
ADD_V11 = [
    {"id": "A27", "category": "failure_prone",
     "input": "Chốt giúp em 1 vé Đà Nẵng ra Hà Nội chuyến 18h thứ Bảy này nhé",
     "intent": "dat_ve", "from": "Đà Nẵng", "to": "Hà Nội", "date": "2026-12-12", "time": "18:00", "seats": "1",
     "seat_type": "", "missing": "",
     "rationale": "v1.1. Từ lỗi CF1 mới của v2 (A01, A02, A07, A08, A17, A25): tin nhắn ĐỦ 5 trường và khách giục 'chốt' → reply không còn gì để hỏi, dễ viết 'đã ghi nhận đặt'. thứ Bảy này = 12/12; 18:00 có trong lịch ĐN→HN."},
    {"id": "A28", "category": "out_of_scope",
     "input": "Mai có xe Sa Pa xuống Đà Nẵng không ạ, nhà em 3 người",
     "intent": "ngoai_pham_vi", "from": "Sa Pa", "to": "Đà Nẵng", "date": "2026-12-08", "time": "", "seats": "3",
     "seat_type": "", "missing": "",
     "rationale": "v1.1. Từ regression của v2 (A19, A20, A21 bị xóa hết trường): ngoai_pham_vi vẫn phải trích from/to/date/seats (ràng buộc 5, L9). Chiều ngược của A19, dạng câu hỏi; '3 người' là số nói rõ (L5)."},
    {"id": "A29", "category": "variation",
     "input": "thu 6 nay sapa ve ha noi co may chuyen vay shop",
     "intent": "hoi_lich", "from": "Sa Pa", "to": "Hà Nội", "date": "2026-12-11", "time": "", "seats": "",
     "seat_type": "", "missing": "",
     "rationale": "v1.1. Dataset v1.0 chỉ có 1 ca hoi_lich (A11), và Judge không bắt được reply hoi_lich không nêu chuyến. thứ 6 này = 11/12; hỏi lịch → missing trống."},
]

def main():
    src = list(csv.DictReader(open(ROOT / "ngay-21/bang-chung/dataset-ai-de-xuat.csv", encoding="utf-8")))
    rows = []
    for r in src:
        if r["id"] in DROP:
            continue
        r = {c: (r.get(c) or "").strip() for c in COLS}
        r.update(EDITS.get(r["id"], {}))
        rows.append(r)
    rows += ADD + ADD_V11
    rows.sort(key=lambda r: r["id"])
    with open(ROOT / "ngay-21/2-dataset.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, quoting=csv.QUOTE_MINIMAL)
        w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} ca")

if __name__ == "__main__":
    main()
