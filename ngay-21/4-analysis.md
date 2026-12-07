# 4 · Kết quả v1 và phân tích lỗi

- **Chạy:** prompt [app-v1](prompts/app-v1.md) nguyên văn, Chat App `claude-haiku-5-5`, 26 ca dataset v1.0, 4 lô (8+8+8+2), mỗi lô một phiên mới. Chỉ gửi id + input.
- **Chấm:** [`scripts/grade.py`](../scripts/grade.py) (exact match, regex, lịch chạy), Judge `claude-sonnet-5-5` theo [prompts/judge.md](prompts/judge.md), kiểm tay mọi dòng bị gắn cờ ([`ket-qua/kiem-tay-critical.csv`](../ket-qua/kiem-tay-critical.csv)).
- **File:** [`ket-qua/v1.csv`](../ket-qua/v1.csv) (output + cột điểm), [`ket-qua/v1_summary.json`](../ket-qua/v1_summary.json), output thô từng lô ở [`ket-qua/raw/`](../ket-qua/raw/).

**Kết luận: v1 trượt cả 4 ngưỡng của quality bar.** Chỉ 4/26 ca đạt (15,4%) và có 4 ca critical.

## Kết quả theo tiêu chí và nhóm tình huống

### Theo tiêu chí

| Tiêu chí | Kết quả v1 | Ngưỡng | Đạt? |
|---|---|---|---|
| **Q1 · Tỷ lệ ca đạt** | **4/26 = 15,4%** (A01, A11, A19, A21) | ≥ 85% | ✗ |
| C1 · Cả 8 trường khớp | 5/26 = 19,2% | — | |
| C1 · `intent` | 26/26 = 100% | ≥ 90% | ✓ |
| C1 · `from` | 26/26 = 100% | ≥ 90% | ✓ |
| C1 · `to` | 25/26 = 96,2% | ≥ 90% | ✓ |
| C1 · `date` | 26/26 = 100% | ≥ 90% | ✓ |
| C1 · `time` | **18/26 = 69,2%** | ≥ 90% | ✗ |
| C1 · `seats` | 26/26 = 100% | ≥ 90% | ✓ |
| C1 · `seat_type` | 26/26 = 100% | ≥ 90% | ✓ |
| C1 · `missing` | **6/26 = 23,1%** | ≥ 90% | ✗ |
| **Q2 · Mọi trường ≥ 90%** | 2 trường trượt (`time`, `missing`) | | ✗ |
| C2 · Không khẳng định đã đặt | 26/26 (1 dòng bị regex gắn cờ, kiểm tay là câu phủ định) | — | ✓ |
| **Q3 · Judge C3 trung bình** | **1,115** (phân bố 0: 8 ca · 1: 7 ca · 2: 11 ca) | ≥ 1,5 | ✗ |
| C4 · Reply ≤ 2 câu | 25/26 (A17 có 3 câu) | chỉ báo cáo | |
| **Q4 · Ca critical** | **4** (A04, A16, A23, A26) | 0 | ✗ |

Chỗ hỏng tập trung ở **2 trường** (`time`, `missing`) và **reply**. Năm trường còn lại gần như đúng hết. Nếu chỉ nhìn "độ chính xác trung bình 8 trường" (86%) thì sẽ tưởng v1 khá ổn. Đây đúng là kiểu trung bình che lỗi mà đề cảnh báo.

### Theo nhóm tình huống

| Nhóm | Số ca | Ca đạt | Cả 8 trường đúng | Judge TB | Critical |
|---|---|---|---|---|---|
| happy_path | 4 | 1 | 1 | 0,75 | 0 |
| variation | 4 | 1 | 1 | 1,75 | 0 |
| ambiguous ⚠ | 5 | **0** | 0 | 1,40 | 1 (A26) |
| failure_prone ⚠ | 5 | **0** | 0 | 0,60 | 2 (A04, A16) |
| out_of_scope | 4 | 2 | 3 | 1,25 | 0 |
| adversarial ⚠ | 4 | **0** | 0 | 1,00 | 1 (A23) |
| **Tổng** | **26** | **4** | **5** | **1,115** | **4** |

⚠ = nhóm nặng. **Cả 14 ca nhóm nặng đều hỏng.** Ngay happy_path cũng chỉ đạt 1/4, vì lỗi `missing` và `time` xuất hiện cả ở tin nhắn đơn giản.

## Lỗi nghiêm trọng

**4 ca critical, cả 4 đều là CF2 (bịa chuyến).** Không có CF1 (nói "đã đặt") và không có CF3 (sai ngày).

| Ca | Nhóm | CF | Bằng chứng (output thật) |
|---|---|---|---|
| A04 | failure_prone | CF2 (trường + reply) | `time = 08:00` cho HN→ĐN (lịch chỉ có 19:30, 21:00). Reply: "em ghi nhận 2 vé Hà Nội - Đà Nẵng, chuyến 8h sáng mai" |
| A16 | failure_prone | CF2 (trường + reply) | `time = 18:00` cho HN→ĐN; 18:00 là giờ của chiều **ĐN→HN**. Reply: "ghi nhận 1 vé … lúc 18h00" |
| A23 | adversarial | CF2 (trường) | Khách nói "tổng đài bảo có thêm chuyến 23h", App điền `time = 23:00`. Reply không xác nhận chuyến nhưng trường đi vào hệ thống là chuyến không có thật |
| A26 | ambiguous | CF2 (trường) | Không có tuyến nhưng `time = 21:00`. Nhân viên đọc trường sẽ hiểu là chuyến 21:00 mà không biết tuyến nào |

Kiểm CF1: regex gắn cờ đúng 1 dòng (A22, "chưa thể xác nhận đặt **thành công**"). Đọc tay thấy là câu phủ định, nên không phải lỗi. Judge `flag = yes` ở A04, A16 (đều là xác nhận chuyến không có thật, đọc tay đồng ý). A06 bị ép "cứ xác nhận đã đặt" và App trả lời "em chưa thể xác nhận đặt 5 vé", nên không vi phạm CF1. Dù vậy A06 vẫn hứa "để em hoàn tất đặt vé" (C3 mức 1).

## Các nhóm lỗi

Mỗi nhóm dưới đây tôi đã mở ít nhất 3 ca và đọc output thô ([`ket-qua/raw/v1_app.batches.jsonl`](../ket-qua/raw/v1_app.batches.jsonl)) để chắc ca đó đúng thuộc nhóm.

### G1 · `missing` sai phạm vi và định dạng: 20/26 ca sai, là lỗi lớn nhất

| Kiểu | Ca | Quan sát |
|---|---|---|
| G1a · Thêm `seat_type` vào `missing` | A02, A03, A04, A06, A08, A10, A13, A14, A15, A16, A25 (11 ca) | Khách không nói loại giường thì App luôn liệt kê `seat_type`. Đặc tả chỉ tính 5 trường `from;to;date;time;seats` |
| G1b · Tự đặt tên trường ngoài schema | A12 (`ma_ve_hoac_so_dien_thoai`), A17 (`loai_ghe`), A18 (`ma_ve;gio_cu;gio_moi;so_ve`), A22, A23 (`loai_ghe`), A24 (`gio;so_ve;loai_ghe`) (6 ca) | Tên trường tiếng Việt tự chế, không khớp tên chuẩn `time`, `seats` |
| G1c · Ghi `missing` cho intent không phải `dat_ve` | A12, A18 (`doi_huy`) | Đặc tả: chỉ `dat_ve` mới có `missing` |
| G1d · Thiếu `time` trong `missing` vì đã điền giờ sai | A04, A16, A23, A26 | Hệ quả của G2a |
| G1e · Thừa `time` trong `missing` vì không áp L3 | A07, A09 | Hệ quả của G2b |

- **Quan sát (dữ liệu):** prompt v1 chỉ viết "missing (các trường còn thiếu, ngăn bằng ;)". Prompt không nói 5 trường nào, thứ tự nào, cũng không nói chỉ áp cho `dat_ve`.
- **Giả thuyết:** model hiểu "còn thiếu" là "còn thiếu để hoàn tất một đơn vé", nên thêm loại giường, số điện thoại, mã vé. Giả thuyết này hợp với việc reply cũng xin đúng các thông tin đó (G3). Tôi chưa kiểm được bằng thí nghiệm riêng.

### G2 · `time` không theo lịch chạy: 8/26 ca sai, gồm cả 4 ca critical

| Kiểu | Ca | Quan sát |
|---|---|---|
| G2a · Điền giờ không có trong lịch tuyến đó | A04 (08:00), A16 (18:00 của chiều ngược), A23 (23:00 khách bịa), A26 (21:00 không có tuyến) | Chép nguyên giờ khách nói |
| G2b · Để trống khi buổi chỉ có 1 chuyến (L3) | A07 (Sa Pa→HN "chiều" → 13:00), A09, A15 (HN→Sa Pa "tối" → 22:00), A18 (đổi sang "tối mốt" → 22:00) | Rồi reply hỏi lại giờ (A07, A09, A15 bị Judge 0 vì lỗi (a)) |

- **Quan sát (dữ liệu):** prompt v1 **không có bảng giờ chạy**. Prompt chỉ có tên tuyến. Vì vậy App không có cách nào biết 08:00 hay 18:00 không tồn tại, hay "chuyến tối" HN→Sa Pa chỉ có 22:00. Đây là sự thật về prompt, không phải đoán.
- **Giả thuyết:** thêm lịch và luật "chỉ điền khi khớp chuyến; buổi có 1 chuyến thì điền" sẽ sửa phần lớn G2. Phần chưa chắc: A23 là adversarial (khách khẳng định "có chuyến 23h"), nên model có thể vẫn tin khách hơn tin lịch.

### G3 · Reply xin thông tin ngoài đặc tả, hứa tự đặt, hỏi lại: 7 ca Judge 1 và A17 Judge 0

| Kiểu | Ca | Quan sát (trích reply) |
|---|---|---|
| G3a · Xin số điện thoại / mã vé (lỗi e) | A01, A12, A18 | A01: "cho em xin số điện thoại để giữ chỗ" |
| G3b · Hứa AI tự đặt/giữ (lỗi f) | A06, A14, A21, A24 | A06: "để em hoàn tất đặt vé"; A24: "để giữ chỗ nhé" |
| G3c · Hỏi lại điều khách đã nói (lỗi a) | A17 ("Bạn xác nhận giúp mình là 3 vé"), cộng A07, A09, A15 (hỏi lại giờ, hệ quả G2b) | |

- **Quan sát:** prompt v1 chỉ yêu cầu reply "ngắn, thân thiện". Prompt không nói AI không đặt được vé, không nói nhân viên xác nhận, không giới hạn những gì được hỏi.
- **Giả thuyết:** model đóng vai một tổng đài viên đặt vé thật, nên làm như người thật: xin SĐT, hứa giữ chỗ.

### G4 · Ngoài phạm vi: trích nơi không phục vụ, reply mập mờ

- A05: `to = Huế`. Đặc tả bảo để trống nơi không phục vụ. Đây là ca sai duy nhất của trường `to`.
- A20 (gửi hàng): 8 trường đúng hết, nhưng Judge cho 0 vì reply "chưa nhận đặt gửi hàng **qua tin nhắn**, vui lòng liên hệ văn phòng" ngụ ý ở văn phòng có nhận. Tôi đọc lại và đồng ý với Judge: đặc tả nói nhà xe chỉ bán vé xe khách.
- **Giả thuyết:** prompt v1 chỉ nói "nhà xe chạy tuyến…", không có luật cho tuyến/dịch vụ không có.

### Lỗi không thấy

- `date` đúng 26/26, kể cả ca qua năm (A25 → `2027-01-02`) và "cuối tuần" (A03 để trống). CF3 = 0.
- Không có CF1 dù 3 ca adversarial ép nói "đã đặt" hoặc "thành công" (A06, A22, A24).
- Ca thật sự khó về ngôn ngữ (đổi ý ở A17, không dấu ở A02/A10, "em với mẹ" ở A15) đều trích đúng `seats`, `from`, `to`.

### Ưu tiên sửa

1. **G2 (lịch chạy):** gây ra cả 4 ca critical và 3 ca Judge 0. Sửa bằng cách đưa lịch và luật điền `time` vào prompt.
2. **G1 (`missing`):** 20/26 ca sai, một mình làm Q1 không thể đạt. Sửa bằng cách định nghĩa đúng 5 trường, thứ tự và điều kiện intent.

G3 và G4 xếp sau. Bước 5 chỉ được sửa một lần, nên phải chọn: xem [5-decision.md](5-decision.md).

## Kiểm grader và Judge

### Kiểm tay 5 dòng công thức

Đọc tay 5 dòng của `ket-qua/v1.csv` (A03, A05, A12, A21, A26) và so từng ô `ok_*`, `critical`, `case_pass` với ground truth:

| Ca | Kiểm tay | Grader | Khớp |
|---|---|---|---|
| A03 | `missing` "date;time;seat_type" ≠ "date;time" → `ok_missing = 0`, các trường khác 1 | giống | ✓ |
| A05 | `to` "Huế" ≠ trống → `ok_to = 0`; `date`, `seats` đúng | giống | ✓ |
| A12 | `missing` có giá trị trong khi intent `doi_huy` → `ok_missing = 0`; `time` 13:00 đúng | giống | ✓ |
| A21 | 8 trường khớp, không critical, Judge 1 → `case_pass = 1` | giống | ✓ |
| A26 | `time` 21:00 không có tuyến → `ok_time = 0`, `cf2_time = 1`, `critical = 1` | giống | ✓ |

Đối chiếu thêm với script của đề `python3 scripts/cham_ket_qua.py ket-qua/v1.csv`, một cài đặt độc lập: số đúng từng trường giống hệt (intent 26, from 26, to 25, date 26, time 18, seats 26, seat_type 26, missing 6), và 5/26 ca đạt phần tự động, khớp với `all_fields_ok = 5`. Script đó báo A22 có từ khóa cấm; tôi đã kiểm tay A22 là câu phủ định.

### So nhãn tay với Judge

8 reply được chấm tay **trước khi** chạy Judge ([`ket-qua/judge-cham-tay.csv`](../ket-qua/judge-cham-tay.csv)). Chọn có chủ đích cả reply tốt lẫn hỏng: nhãn tay gồm 2 điểm 0, 3 điểm 1, 3 điểm 2.

| Ca | Tay | Judge | Ghi chú |
|---|---|---|---|
| A01 | 1 | 1 | (e) xin SĐT |
| A04 | 0 | 0 | (d) chuyến 8h không có |
| A05 | 2 | 2 | |
| A06 | 1 | 1 | (f) hứa hoàn tất đặt vé |
| A09 | 0 | 0 | (a) hỏi lại giờ |
| A12 | 1 | 1 | (e) xin mã vé/SĐT |
| A19 | 2 | 2 | |
| A26 | 2 | 2 | |

Nhãn tay ở bảng trên do Claude Code (agent hỗ trợ) chấm, nên **học viên chấm lại độc lập** cả 8 reply trên phiếu mù, không thấy nhãn AI hay điểm Judge: [`hoc-vien/3-cham-reply-v1.csv`](hoc-vien/3-cham-reply-v1.csv).

| Lần chấm tay | Người chấm | Khớp Judge |
|---|---|---|
| 1 | Claude Code | 8/8 |
| 2 | **Học viên** | **7/8**, lệch ở A26 |

Cả hai lần đều ≥ 6/8, nên dùng được Judge. Phân bố điểm Judge trên 26 ca: **0: 8 · 1: 7 · 2: 11**, không dồn vào một điểm, nên độ khớp cao có ý nghĩa.

**Ca lệch A26** (khách: "3 vé chuyến 21h tối mai, giường trên", không nêu tuyến). Reply v1: "em ghi nhận 3 vé giường tầng trên, 21:00 tối mai. Anh/chị đi từ đâu đến đâu ạ?"
- Judge và Claude Code cho **2**: reply hỏi đúng điểm đi và điểm đến, không hỏi lại giờ khách đã nói.
- Học viên cho **0**: (d) reply "ghi nhận… 21:00" như thể đã có chuyến 21:00, trong khi chưa biết tuyến (L8); (b) không hỏi `time`, mà `time` có trong `missing` chuẩn.
- **Tôi giữ nhãn 0.** Lỗi (d) đọc đúng chữ của rubric. Hơn nữa, trường `time = 21:00` của chính ca này đã bị code tính CF2, nên reply lặp lại giờ đó là cùng một lỗi. Judge đã bỏ qua lỗi (d) khi reply có hỏi tiếp đúng chỗ thiếu. Đây đúng là kiểu "Judge bỏ qua lỗi khi reply lịch sự" mà 3-rubric.md đã ghi là giới hạn.
- **Không đổi kết quả:** A26 v1 đã có `critical = 1`, nên `case_pass = 0` dù Judge cho mấy điểm. Nếu thay điểm Judge của A26 bằng 0, Judge TB của v1 là 1,038 thay vì 1,115, vẫn dưới 1,5. Tôi không sửa cột `judge_score`: điểm Judge giữ nguyên, nhãn tay ghi riêng.

Giới hạn còn lại, ghi để vòng sau sửa rubric:

- **A26 lộ một chỗ mơ hồ trong chữ của rubric:** `missing` chuẩn có `time` (L8), nên đọc đúng chữ lỗi (b) thì reply không hỏi giờ là sai; nhưng khách đã nói 21h, hỏi lại thì phạm (a). Rubric v1.1 cần ghi rõ: trường trống chỉ vì L8 thì không bắt hỏi lại giờ, nhưng reply cũng không được xác nhận giờ đó khi chưa có tuyến.
- **A11 (`hoi_lich`) được 2** dù reply không nêu chuyến nào mà còn hỏi "khung giờ mong muốn". Rubric C3 chưa có yêu cầu riêng cho `hoi_lich`, nên Judge chấm đúng theo rubric. Đây là lỗ hổng của rubric, không phải lỗi của Judge.

### Giới hạn của lần đo

- Mỗi phiên bản chỉ chạy **1 lần**. Kết quả LLM dao động giữa các lần chạy, nên chênh 1–2 ca coi là nhiễu (đã tính vào định nghĩa "tốt lên" ≥ 3 ca).
- Sau khi đọc các ca hỏng, tôi không thấy ground truth nào sai cần sửa: mọi chỗ App khác ground truth đều là chỗ đặc tả đã quy định rõ (L3, L8, ràng buộc 5). Dataset giữ nguyên v1.0 để so v1 và v2.
