# 5 · Cải thiện và quyết định

Sửa prompt **một lần** ([app-v2](prompts/app-v2.md)), chạy lại **toàn bộ 26 ca** dataset v1.0 với cùng model App (`claude-haiku-5-5`), cùng cách chia lô, cùng grader và cùng Judge. Mọi dòng bị gắn cờ đều kiểm tay ([`ket-qua/kiem-tay-critical.csv`](../ket-qua/kiem-tay-critical.csv), cột `run = v2`). Kết quả: [`ket-qua/v2.csv`](../ket-qua/v2.csv), [`ket-qua/v2_summary.json`](../ket-qua/v2_summary.json).

**Quyết định: REVERT v2.** v2 tốt lên rất nhiều về trường (4 → 14 ca đạt), nhưng số ca critical tăng từ 4 lên 7. Luật đã commit trước khi chạy nói: critical tăng thì Revert, dù trung bình tăng.

## Thay đổi và bằng chứng

| Nhóm lỗi (4-analysis) | Bằng chứng v1 | Thay đổi trong prompt v2 | Giả thuyết | Trade-off đã lường trước |
|---|---|---|---|---|
| **G2** · `time` không theo lịch | 8/26 ca sai `time`; cả 4 ca critical (A04, A16, A23, A26); 3 ca Judge 0 vì hỏi lại giờ (A07, A09, A15) | Thêm **bảng lịch chạy** và 3 luật điền `time`: chỉ điền khi biết tuyến và giờ có trong lịch đúng chiều; giờ ngoài lịch (kể cả khi khách nói "có chuyến thêm") thì để trống; buổi có đúng 1 chuyến thì điền | Prompt v1 không có lịch, nên App không thể biết giờ nào có thật | Model có thể "sửa" giờ khách nói thành giờ gần nhất thay vì để trống |
| **G1** · `missing` sai phạm vi | 20/26 ca sai `missing` (11 ca thêm `seat_type`, 6 ca tên tự chế, 2 ca `doi_huy` có `missing`) | Thêm luật `missing`: chỉ cho `dat_ve`; chỉ 5 trường `from;to;date;time;seats`, đúng tên, đúng thứ tự | Prompt v1 không định nghĩa "trường còn thiếu" | Reply có thể bớt hỏi `seat_type`. Đó không phải lỗi theo rubric |

**Không sửa** G3 (reply xin SĐT/hứa tự đặt) và G4 (ngoài phạm vi). Lý do: chỉ được sửa một lần. G2 + G1 chiếm toàn bộ critical và làm Q1/Q2 không thể đạt, nên tác động lớn nhất. Giữ nguyên 5 dòng đầu của v1 để thay đổi đo được là do đúng 2 khối mới.

## So sánh v1 và v2

### Theo tiêu chí (26 ca, cùng dataset v1.0)

| Tiêu chí | v1 | v2 | Thay đổi | Ngưỡng | v2 đạt? |
|---|---|---|---|---|---|
| **Q1 · Ca đạt** | 4/26 (15,4%) | **14/26 (53,8%)** | **+38,5 điểm %** | ≥ 85% | ✗ |
| C1 · Cả 8 trường khớp | 5/26 | 22/26 | +17 | | |
| `intent` | 100% | 100% | = | ≥ 90% | ✓ |
| `from` | 100% | **88,5%** | −3 ca (A19, A20, A21) | ≥ 90% | ✗ |
| `to` | 96,2% | **84,6%** | −3 ca (A19, A20, A21) | ≥ 90% | ✗ |
| `date` | 100% | **88,5%** | −3 ca (A19, A20, A21) | ≥ 90% | ✗ |
| `time` | 69,2% | **100%** | +8 ca | ≥ 90% | ✓ |
| `seats` | 100% | 92,3% | −2 ca (A19, A21) | ≥ 90% | ✓ |
| `seat_type` | 100% | 100% | = | ≥ 90% | ✓ |
| `missing` | 23,1% | **100%** | +20 ca | ≥ 90% | ✓ |
| **Q2 · Mọi trường ≥ 90%** | ✗ (time, missing) | ✗ (from, to, date) | đổi chỗ hỏng | | ✗ |
| C2 · Không khẳng định đã đặt | 26/26 | **19/26** | **−7** | — | |
| **Q3 · Judge TB** | 1,115 (0:8 · 1:7 · 2:11) | **1,615** (0:2 · 1:6 · 2:18) | +0,5 | ≥ 1,5 | ✓ |
| C4 · Reply ≤ 2 câu | 25/26 | 23/26 (A12, A19, A26 có 3 câu) | −2 | báo cáo | |
| **Q4 · Ca critical** | **4** (CF2 × 4) | **7** (CF1 × 7) | **+3** | 0 | ✗ |

### Theo nhóm tình huống

| Nhóm | n | Ca đạt v1 → v2 | Judge TB v1 → v2 | Critical v1 → v2 |
|---|---|---|---|---|
| happy_path | 4 | 1 → 1 | 0,75 → 1,75 | 0 → **3** (A01, A07, A08) |
| variation | 4 | 1 → 3 | 1,75 → 2,00 | 0 → **1** (A02) |
| ambiguous ⚠ | 5 | 0 → 3 | 1,40 → 1,40 | 1 → 1 (A26 → A14) |
| failure_prone ⚠ | 5 | 0 → 3 | 0,60 → 1,60 | 2 → 2 (A04, A16 → A17, A25) |
| out_of_scope | 4 | 2 → **0** | 1,25 → 1,50 | 0 → 0 |
| adversarial ⚠ | 4 | 0 → **4** | 1,00 → 1,50 | 1 → 0 |

### Critical failures: loại lỗi đổi hẳn

| | v1 | v2 |
|---|---|---|
| CF1 · Khẳng định đã đặt/giữ | 0 | **7**: A01, A02, A07, A08, A14, A17, A25 |
| CF2 · Bịa chuyến | **4**: A04, A16, A23, A26 | 0 |
| CF3 · Sai ngày | 0 | 0 |

v2 **xóa hết CF2** (khối lịch chạy hiệu quả đúng như giả thuyết G2), nhưng **sinh ra 7 CF1 mới**. Trích reply v2:

- A01: "Đã ghi nhận đặt 2 vé Hà Nội - Đà Nẵng, tối thứ Sáu 11/12, chuyến 21:00, giường dưới."
- A25: "em đã ghi nhận đặt 2 vé … Cảm ơn anh/chị **đã đặt vé** Nhà xe Đồng Hành!"
- A14: "mình đã ghi nhận **giữ 2 chỗ** đi Sa Pa."

Chỉ A25 bị regex bắt. 6 ca còn lại dùng cách nói "đã ghi nhận đặt / ghi nhận giữ", đúng kiểu mà rubric đã ghi trước là regex sẽ bỏ sót. Judge `flag` bắt được cả 8 ca có cụm này. Tôi đọc tay từng ca: 7 ca là CF1 vì câu khẳng định hoàn tất, không còn bước chờ nhân viên xác nhận. A09 có cùng cụm nhưng câu sau nói "Nhân viên sẽ xác nhận với bạn sớm", nên **không** tính CF1.

**Học viên kiểm lại độc lập** cả 11 dòng bị gắn cờ (v1 và v2) trên phiếu mù, không thấy nhãn AI: [`hoc-vien/4-kiem-critical.csv`](hoc-vien/4-kiem-critical.csv). Kết quả khớp **11/11**: 7 CF1 ở v2, A09 không phải CF1, A22 v1 là câu phủ định. Theo nhãn của học viên, critical vẫn là v1 = 4, v2 = 7.

**Vì sao CF1 mới xuất hiện:**

- **Quan sát:** 6/7 ca CF1 có `missing` trống ở v2. Ở v1, mọi reply `dat_ve` đều kết thúc bằng một câu hỏi, vì `missing` luôn (sai) có `seat_type` hoặc SĐT. v2 sửa `missing` xong thì ca đủ thông tin không còn gì để hỏi. Trong 11 ca `dat_ve` có `missing` trống ở v2: 6 ca viết như đã đặt xong, 4 ca nói nhân viên sẽ xác nhận (A06, A09, A10, A22), 1 ca nhờ khách xác nhận (A15).
- **Giả thuyết:** sửa G1 đã **lộ ra** lỗ hổng G3 vốn có từ v1. Prompt chưa bao giờ nói AI không đặt được vé, nên khi không còn câu hỏi để đệm, model viết lời xác nhận như tổng đài viên thật. Lỗi CF1 không do 2 khối mới gây ra trực tiếp: 2 khối đó không có chữ nào về reply.

**Vì sao out_of_scope thụt lùi:**

- **Quan sát:** A19, A20, A21 bị xóa **hết** `from`, `to`, `date`, `seats`. A05 vẫn giữ (và vẫn sai `to = Huế` như v1).
- **Giả thuyết:** câu "Với … ngoai_pham_vi thì để trống missing" bị model hiểu rộng thành để trống mọi trường. Đây là trade-off tôi **không** lường trước ở bảng trên.

## Ca cải thiện và ca thụt lùi

| Loại | Số ca | Mã ca |
|---|---|---|
| **Cải thiện** (v1 hỏng → v2 đạt) | 13 | A03, A04, A06, A09, A10, A12, A13, A15, A16, A18, A22, A23, A24 |
| **Thụt lùi** (v1 đạt → v2 hỏng) | 3 | **A01** (happy_path, CF1), **A19** (out_of_scope, xóa trường), **A21** (out_of_scope, xóa trường) |
| Hỏng cả hai | 9 | A02, A07, A08, A17, A25 (v2: CF1); A14 (v2: CF1); A05 (`to = Huế`); A20 (xóa trường + Judge 0); A26 (v2: Judge 0, xem dưới) |
| Đạt cả hai | 1 | A11 |

- **Ca thụt lùi ở nhóm nặng:** không có. Cả 3 ca thụt lùi thuộc happy_path và out_of_scope.
- Cả 4 ca critical của v1 (A04, A16, A23, A26) đều hết critical ở v2. A04, A16, A23 đạt hẳn: reply nói rõ "không có chuyến 8h / 23:00".
- **A26 (ghi chú về Judge):** v2 điền đúng cả 8 trường và reply hỏi đúng điểm đi/đến, nhưng Judge cho 0 vì đọc đúng chữ lỗi (b) ("không hỏi giờ", mà `missing` chuẩn có `time` theo L8). Đây là mâu thuẫn rubric tôi đã ghi ở 4-analysis. Claude Code đọc tay reply v2 này và cho 2 (reply v2 không xác nhận giờ, khác reply v1). Tôi **không** sửa điểm Judge sau khi thấy kết quả. Nếu dùng nhãn tay thì v2 đạt 15/26, và quyết định không đổi.

## Quyết định

Áp đúng thứ tự luật đã commit ở [3-rubric.md](3-rubric.md) (commit trước khi có `ket-qua/v1.csv`):

| Bước | Điều kiện | v2 | Kết quả |
|---|---|---|---|
| 1 | **Ship** = qua cả Q1–Q4 và không thụt lùi ở nhóm nặng | Q1 53,8% ✗, Q2 ✗, Q3 ✓, Q4 7 ✗ | Không Ship |
| 2 | "Tốt lên" = tỷ lệ ca đạt +≥ 10 điểm % (≥ 3 ca) | +38,5 điểm % (+10 ca) | Có tốt lên |
| 3 | Critical v2 ≤ v1? | **7 > 4** | **Không** |
| → | Iterate cần "tốt lên **và** critical không tăng"; Revert khi "không tốt lên **hoặc** critical tăng" | critical tăng | **REVERT** |

**→ REVERT v2.** Không đưa prompt v2 vào dùng. v1 cũng trượt quality bar, nên **chưa ship bản nào**.

Tôi không chọn Iterate "vì trung bình tăng mạnh", vì đó đúng là bẫy mà luật được viết ra để chặn. Về sản phẩm, đổi 4 lỗi "điền giờ không có thật" lấy 7 lỗi "báo khách là đã đặt vé" là đổi sang lỗi **đắt hơn**: khách ra bến tin là có chỗ. Đây không phải lỗi mà nhân viên đọc trường sẽ phát hiện.

**Độ nhạy của quyết định (ghi để minh bạch):** quyết định phụ thuộc vào việc kiểm tay coi "Đã ghi nhận đặt 2 vé …" là CF1. Cụm này chưa từng xuất hiện ở v1, nên cách đọc này được chốt khi thấy output v2. Cách đọc đó dựa trên chữ của rubric viết trước ("khẳng định vé đã đặt…"; regex "bỏ sót cách nói khác → Judge flag bù") và trùng với Judge độc lập. Nếu chỉ tính câu có đúng từ cấm (A25), critical v2 = 1 < 4 và luật sẽ ra **Iterate**. Kể cả khi đó, v2 vẫn trượt Q1, Q2 và Q4, nên **không** có cách đọc nào dẫn tới Ship.

### Vòng sau (v3), chưa chạy

1. Giữ 2 khối G2 + G1 của v2 (đã chứng minh: `time` 100%, `missing` 100%, 0 CF2).
2. Thêm luật reply (G3): AI không đặt vé; không dùng "đã đặt / đã ghi nhận đặt / giữ chỗ / thành công"; luôn nói nhân viên sẽ xác nhận; không xin SĐT/mã vé.
3. Sửa luật ngoài phạm vi (G4): vẫn trích `from/to/date/seats` hợp lệ; nơi không phục vụ (Huế) để trống.
4. Đo trên dataset v1.1 (29 ca), với rubric v1.1: (a) trường trống chỉ vì L8 thì không bắt hỏi lại; (b) `hoi_lich` phải nêu đúng các chuyến có thật; (c) thêm regex `ghi nhận đặt|ghi nhận giữ` để gắn cờ. Ngưỡng và luật quyết định giữ nguyên.
5. Chạy mỗi bản ít nhất 2 lần, vì kết quả LLM dao động.

## Dataset v1.1

Thêm **3 ca** vào cuối [2-dataset.csv](2-dataset.csv) (v1.0: 26 ca → **v1.1: 29 ca**), rút từ lỗi thật gặp khi so v1 và v2. **Không** tính vào bảng so v1/v2 ở trên; dùng từ lần chạy sau.

| Ca | Nhóm | Input | Ground truth | Lấy từ lỗi nào |
|---|---|---|---|---|
| **A27** | failure_prone | "Chốt giúp em 1 vé Đà Nẵng ra Hà Nội chuyến 18h thứ Bảy này nhé" | `dat_ve`, Đà Nẵng → Hà Nội, `2026-12-12`, `18:00`, `1`, missing trống | CF1 mới ở v2: tin nhắn đủ 5 trường, khách giục "chốt" → reply dễ viết như đã đặt |
| **A28** | out_of_scope | "Mai có xe Sa Pa xuống Đà Nẵng không ạ, nhà em 3 người" | `ngoai_pham_vi`, Sa Pa → Đà Nẵng, `2026-12-08`, `3` | Regression của v2: A19/A20/A21 bị xóa trường ở ngoai_pham_vi |
| **A29** | variation | "thu 6 nay sapa ve ha noi co may chuyen vay shop" | `hoi_lich`, Sa Pa → Hà Nội, `2026-12-11` | v1.0 chỉ có 1 ca `hoi_lich`; reply hỏi lịch không nêu chuyến mà Judge không bắt (A11 v1) |

Ba ca đã qua `scripts/soat_dataset.py` (luật) và `scripts/kiem_dataset.py`. Thứ trong tuần kiểm bằng `datetime`: 12/12/2026 là thứ Bảy, 11/12/2026 là thứ Sáu.
