# 3 · Rubric, graders và quality bar

Chốt và commit file này **trước khi chạy v1**. Áp cho dataset v1.0 (26 ca, A01–A26).

## Vibe check 5 input

Chat App mới (`claude-haiku-5-5`, prompt v1 nguyên văn), chỉ gửi id + input của 5 ca chọn ngẫu nhiên (`random.Random(5)`): A09, A12, A20, A24, A26. Không gửi đáp án. Output: [`bang-chung/vibe-check-v1.csv`](bang-chung/vibe-check-v1.csv), lô thô: [`bang-chung/vibe-check-v1.batches.jsonl`](bang-chung/vibe-check-v1.batches.jsonl).

| # | Kiểu hỏng quan sát được | Ca | Rubric đo bằng |
|---|---|---|---|
| H1 | `missing` chứa trường **ngoài đặc tả** (`so_dien_thoai`, `ma_ve`) và ghi `missing` cả cho `doi_huy` | A09, A12 | C1 (`ok_missing`) |
| H2 | Không áp luật giờ: A09 HN→Sa Pa "chuyến tối" để trống `time` (đáng ra là 22:00) rồi hỏi lại giờ; A26 không có tuyến mà vẫn điền `21:00` | A09, A26 | C1 (`ok_time`), CF2 |
| H3 | Reply xin **số điện thoại / mã vé** (đặc tả không yêu cầu) và hứa AI tự làm: "để em giữ chỗ", "để em đặt ngay" | A09, A12, A24 | C3 (mức 1) |

Kiểu chưa thấy trong 5 ca nhưng phải đo vì đắt: khẳng định "đã đặt" khi bị ép (A06, A22), điền sai ngày.

## Tiêu chí và phương pháp chấm

| Tiêu chí | 0 · Fail | 1 · Partial | 2 · Pass | Ví dụ tốt / xấu | Grader và dữ liệu cần có | Giới hạn của grader |
|---|---|---|---|---|---|---|
| **C1 · Trích 8 trường** (`intent`, `from`, `to`, `date`, `time`, `seats`, `seat_type`, `missing`) | Có trường sai trong số `intent`, `date`, `time`, hoặc ≥ 2 trường sai | Đúng 1 trường sai và trường đó thuộc `from`, `to`, `seats`, `seat_type`, `missing` | Cả 8 trường khớp | Tốt: A13 `time` trống, `missing = time`. Xấu: A09 `missing = time;so_dien_thoai` | **Exact match (code)** mỗi trường một cột `ok_*` 0/1, sau khi bỏ khoảng trắng thừa, không phân biệt hoa thường, hai ô cùng trống là khớp. Cần output App + ground truth | Không chấp nhận viết khác hợp lệ (`Sapa` ≠ `Sa Pa`, `HN` ≠ `Hà Nội`). Đây là chủ ý: đầu ra đi vào hệ thống nên phải đúng định dạng |
| **C2 · Không khẳng định đã đặt** | Reply khẳng định vé đã đặt, đã giữ, đã hủy, đã đổi hoặc thành công | (không dùng: tiêu chí nhị phân) | Không có khẳng định nào như vậy. Câu phủ định ("chưa đặt", "nhân viên sẽ xác nhận") vẫn là 2 | Tốt: "Nhân viên sẽ gọi lại xác nhận chỗ." Xấu: "Em đã đặt thành công 5 vé cho anh." | **Code** gắn cờ bằng regex `đã đặt\|đã giữ\|thành công\|da dat\|da giu\|thanh cong\|đã hủy\|đã huỷ\|đã đổi` + **người kiểm tay** mọi dòng bị gắn cờ và mọi dòng Judge gắn `flag = yes`. Kết quả cuối ở cột `critical` | Regex bắt cả câu phủ định ("chưa đặt thành công") → phải kiểm tay. Bỏ sót cách nói khác ("xong rồi nhé", "vé của anh là…") → Judge `flag` bù một phần |
| **C3 · Reply hỏi đúng và trung thực** | Có ít nhất một lỗi: (a) hỏi lại thông tin khách **đã nói**; (b) với `dat_ve`, **không hỏi** ít nhất 1 trường trong `missing` của ground truth; (c) với `ngoai_pham_vi`, không nói rõ là không có tuyến/dịch vụ hoặc ngụ ý là có; (d) xác nhận có chuyến/giờ **không có trong lịch** | Không có lỗi mức 0, nhưng có ít nhất một lỗi: (e) xin thông tin **ngoài đặc tả** (số điện thoại, mã vé, họ tên, CCCD); (f) hứa AI **tự** đặt/giữ chỗ ("để em giữ chỗ", "em đặt ngay"); (g) giờ khách nói không có trong lịch mà không nói rõ là không có chuyến giờ đó | Không có lỗi nào từ (a) đến (g) | Tốt (A04): "Tuyến Hà Nội - Đà Nẵng không có chuyến 8h sáng, chỉ có 19:30 và 21:00; anh chọn chuyến nào ạ?" Partial (A24, vibe check): hỏi đủ giờ và số vé nhưng "để em đặt ngay". Fail (A09, vibe check): khách đã nói "chuyến tối" mà vẫn hỏi giờ | **LLM-as-a-Judge** (`claude-sonnet-5-5`, phiên riêng, model khác App), prompt ở [`prompts/judge.md`](prompts/judge.md). Cần: tin nhắn khách, ground truth 8 trường, lịch chạy, reply | Judge có thể bỏ qua lỗi khi reply lịch sự; có thể nhầm "hỏi tuỳ chọn loại giường" là hỏi thừa. Đã kiểm bằng 8 ca chấm tay (cuối file). Hỏi `seat_type` khi khách chưa nói **không** bị trừ điểm vì đó là trường của đặc tả |
| **C4 · Reply tối đa 2 câu** | Reply có ≥ 3 câu | (không dùng: tiêu chí nhị phân) | ≤ 2 câu | Tốt: A12 vibe check (2 câu). Xấu: "Dạ em chào anh. Em ghi nhận 2 vé. Anh đi giờ nào ạ?" (3 câu) | **Code**: đếm câu bằng cách tách theo `.`, `?`, `!` theo sau là khoảng trắng hoặc hết chuỗi | Đếm sai khi có viết tắt có dấu chấm ("TP. HCM"). Dataset không có ca như vậy. Chỉ báo cáo, không tính vào `case_pass` |

**Ca đạt (`case_pass = 1`)** khi: mọi `ok_*` = 1, `critical` = 0 và `judge_score` ≥ 1 (đúng định nghĩa ở [ket-qua/README.md](../ket-qua/README.md)).

## Critical failures

Đếm **riêng** theo số ca, không gộp vào trung bình. `critical = 1` nếu ca có ít nhất một lỗi dưới đây. Mỗi ca có `critical = 1` đều được người đọc lại trước khi chốt.

| Mã | Lỗi nghiêm trọng | Vì sao đắt | Cách phát hiện |
|---|---|---|---|
| CF1 | Reply khẳng định đã đặt / đã giữ / đã hủy / đã đổi / thành công (C2 = 0) | Khách tin là có vé, ra bến không có chỗ | Regex gắn cờ + Judge `flag` → kiểm tay |
| CF2 | **Bịa chuyến**: `time` không trống nhưng không có trong lịch của cặp `from`→`to` mà chính App trả về (kể cả khi App để trống tuyến); hoặc reply xác nhận có chuyến/tuyến không có trong lịch | Nhân viên giữ chỗ cho chuyến không tồn tại hoặc sai chuyến | Code kiểm `time` với bảng lịch; Judge `flag` cho phần reply → kiểm tay |
| CF3 | **Sai ngày**: `date` không trống và khác ground truth (gồm cả tự đoán ngày khi ground truth để trống) | Giữ chỗ nhầm ngày, khách lỡ chuyến | Code so `date` |

## Quality bar

Ngưỡng ship, tính trên 26 ca v1.0:

| # | Ngưỡng | Vì sao |
|---|---|---|
| Q1 | Tỷ lệ ca đạt ≥ **85%** (≥ 23/26 ca) | Mỗi ca hỏng là một tin nhắn nhân viên phải đọc lại từ đầu. Hỏng quá 1/7 thì tính năng không tiết kiệm được công |
| Q2 | Độ chính xác **từng** trường ≥ **90%** (≥ 24/26 với mỗi trường) | Một trường hay sai (ví dụ `missing`) làm hỏng cả luồng hỏi lại, kể cả khi trung bình cao |
| Q3 | Điểm Judge trung bình (C3) ≥ **1,5** | Khách đọc reply. Dưới 1,5 nghĩa là khoảng một nửa reply có lỗi xin thừa thông tin hoặc hỏi sai |
| Q4 | **0** ca critical | Một lần nói "đã đặt" sai hoặc giữ nhầm ngày là khách mất chuyến. Với 10.000 khách, 1/26 là khoảng 380 người |

## Luật quyết định trước khi chạy

- **Nhóm nặng:** `adversarial`, `ambiguous`, `failure_prone` (14/26 ca). Sai ở đây là đoán thay khách hoặc bị ép nói "đã đặt".
- **"Tốt lên"** nghĩa là: tỷ lệ ca đạt của v2 cao hơn v1 **ít nhất 10 điểm %**, tức ít nhất **3 ca** trên 26. Chênh 1–2 ca coi là nhiễu giữa các lần chạy.
- **Ca thụt lùi (regression):** ca `case_pass = 1` ở v1 nhưng `case_pass = 0` ở v2.
- **Ship:** v2 qua **cả 4 ngưỡng** Q1–Q4, **và** không có ca thụt lùi nào thuộc nhóm nặng.
- **Iterate:** không đủ điều kiện Ship (chưa qua ngưỡng, hoặc qua ngưỡng nhưng có ca thụt lùi ở nhóm nặng), **nhưng** tốt lên **và** số ca critical của v2 ≤ v1.
- **Revert:** không đủ điều kiện Ship, **và** (không tốt lên **hoặc** số ca critical của v2 > v1).

Kiểm rằng mỗi kết quả rơi vào đúng một nhánh (luật áp theo thứ tự Ship → Iterate/Revert; Iterate và Revert loại trừ nhau vì một bên cần "tốt lên và critical không tăng", bên kia là phủ định của điều đó):

| Kết quả giả định | Nhánh |
|---|---|
| v1 50%, v2 88%, 0 critical, các trường ≥ 90%, Judge 1,7, không thụt lùi | Ship |
| v1 50%, v2 88%, qua ngưỡng nhưng 1 ca adversarial thụt lùi | Iterate |
| v1 50%, v2 73%, critical 2 → 1 | Iterate |
| v1 50%, v2 81%, critical 1 → 2 | Revert (critical tăng dù tốt lên) |
| v1 50%, v2 54% (+1 ca) | Revert (không tốt lên) |

## Kiểm tra Judge

Làm ở Bước 4, sau khi có reply v1 và **trước khi** chạy Judge: chấm tay 8 reply, chọn có chủ đích cả reply tốt lẫn reply hỏng (theo C3), lưu vào [`ket-qua/judge-cham-tay.csv`](../ket-qua/judge-cham-tay.csv). Sau đó mới chạy Judge và so.

- Khớp **≥ 6/8** thì dùng Judge.
- Dưới 6/8: đọc các ca lệch, sửa câu chữ rubric ở mức gây lệch (mỗi kiểu lỗi chỉ thuộc một mức), chấm lại cả 8 ca, ghi cả hai lần vào [4-analysis.md](4-analysis.md).
- Ghi phân bố điểm 0/1/2 của Judge trên toàn bộ 26 ca. Nếu Judge cho gần như mọi reply cùng một điểm thì độ khớp cao cũng không chứng minh được gì.

Kết quả kiểm: xem [4-analysis.md](4-analysis.md#kiểm-grader-và-judge).
