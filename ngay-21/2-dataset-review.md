# 2 · Nhật ký soát dataset

- **Phiên bản v1.0:** 26 ca (A01–A26), 6 nhóm. Ca thêm ở Bước 5 ghi ở cuối file (v1.1).
- **Nguồn:** một phiên AI riêng (vai Chat Trợ lý, `claude-sonnet-5-5`) sinh 24 ca theo đúng prompt ở [docs/04-dataset.md](../docs/04-dataset.md). Output thô: [`bang-chung/dataset-ai-de-xuat-raw.md`](bang-chung/dataset-ai-de-xuat-raw.md), CSV: [`bang-chung/dataset-ai-de-xuat.csv`](bang-chung/dataset-ai-de-xuat.csv). A01–A06 là 6 ca mẫu của đề.
- **Từ bản AI sang bản chốt:** mọi thay đổi nằm trong `EDITS / DROP / ADD` của [`scripts/build_dataset.py`](../scripts/build_dataset.py), nên đối chiếu được từng ô.
- Không có dữ liệu thật: không tên, số điện thoại hay thông tin thanh toán.

## Cách soát

1. **Tự giải trước từng ca** theo [1-task.md](1-task.md) rồi mới so với cột AI ghi. Thứ trong tuần tính lại bằng Python `datetime`: 08/12 = T3, 09/12 = T4, 10/12 = T5, 11/12 = T6, 12/12 = T7, 13/12 = CN, 15/12 = T3 tuần sau, 02/01/2027 = T7.
2. **Soát luật tự động** bằng [`scripts/soat_dataset.py`](../scripts/soat_dataset.py): giá trị hợp lệ, `time` có trong lịch **đúng tuyến**, `missing` khớp đúng 5 trường và đúng thứ tự, intent khác `dat_ve` thì `missing` trống, không có ngày đã qua. Bản AI đề xuất và bản chốt đều qua.
3. **Soát lần hai** riêng 4 chỗ đề bài cảnh báo AI hay sai: tự điền giờ khi khách chỉ nói "chuyến tối"; tính sai "thứ Sáu này"; điền `time` không có trong lịch; ghi `missing` cho intent không phải `dat_ve`.

4. **Học viên tự giải 6 ca khó** (A03, A09, A15, A18, A25, A26) trên phiếu mù chỉ có tin nhắn, không có ground truth: [`hoc-vien/1-tu-giai-dataset.csv`](hoc-vien/1-tu-giai-dataset.csv). So bằng [`scripts/phieu_hoc_vien.py`](../scripts/phieu_hoc_vien.py): **48/48 ô khớp**. Sáu ca này phủ các luật dễ sai nhất: E1 "cuối tuần", L3 buổi có 1 chuyến/2 chuyến, L5 "em với mẹ", L7 đổi vé, L6 qua năm, L8 có giờ nhưng không có tuyến.

**Kết quả thật:** sau cả hai lượt soát, không có ô nào trong 24 ca AI điền **sai** so với luật L1–L4 đã viết trước. Đề bài nói soát 24 ca mà không thấy lỗi thì nên soát lại, nên tôi đã soát lại thêm một lượt bằng script luật (bước 2). Vấn đề thật nằm ở chỗ khác: **3 ca AI phải tự giả định** (NEEDS_REVIEW), 1 ca không có đáp án đúng theo đặc tả, 6 ca mẫu không có rationale, và dataset còn hở 2 kiểu ca biên quan trọng. Các sửa đổi bên dưới đều thuộc loại đó.

| Mã ca | Ground truth AI đề xuất | Tôi sửa thành | Lý do theo đặc tả |
|---|---|---|---|
| A21 | Input "ve hn - sapa gia bnhieu vay shop" → `ngoai_pham_vi`, NEEDS_REVIEW | **Bỏ ca.** Thay bằng ca tự viết: "1 vé **tàu hỏa** Hà Nội - Đà Nẵng tối mai" → `ngoai_pham_vi`, `Hà Nội`, `Đà Nẵng`, `2026-12-08`, time trống, `1` | Đặc tả không có intent cho câu hỏi giá. Gán `hoi_lich` hay `ngoai_pham_vi` đều là đoán, nên ca không có đáp án đúng duy nhất. Ca thay thế kiểm chỗ khó hơn: tuyến có thật nhưng dịch vụ (tàu) không có |
| A15 | `seats = 2` cho "E vs mẹ", NEEDS_REVIEW | Giữ `2`, thêm luật **L5** | Liệt kê rõ 2 người là thông tin khách nói, không phải suy diễn. Phân biệt với "cả nhà" (để trống) |
| A18 | Đổi vé "từ sáng mai sang tối mốt" → `2026-12-09`, `22:00`, NEEDS_REVIEW | Giữ, thêm luật **L7** | L4 chỉ nói đổi ý trong tin nhắn. Đổi vé đã có thì nhân viên cần chuyến **mới**; HN→Sa Pa buổi tối chỉ có 22:00 (L3) |
| A19 | Đà Nẵng → Sa Pa: `ngoai_pham_vi`, vẫn điền `from = Đà Nẵng`, `to = Sa Pa` | Giữ, thêm luật **L9** | Ràng buộc 5 chỉ bảo để trống **nơi** không phục vụ. Hai đầu đều là giá trị hợp lệ, chỉ **tuyến** không có. Tôi đã cân nhắc để trống cả hai, nhưng như vậy là trái chữ của ràng buộc 5 |
| A01–A06 | `rationale` trống | Điền rationale theo giải thích ở docs/02-example.md | Để người chấm và vòng sau biết vì sao ô đó trống |
| (mới) A25 | — | Tự viết: "Sa Pa về Hà Nội chuyến 13h mùng 2 tháng 1" → `2027-01-02`, `13:00`; thêm luật **L6** | Dataset AI không có ca qua năm. Đây là chỗ dễ ghi nhầm thành `2026-01-02` (ngày đã qua) |
| (mới) A26 | — | Tự viết: "3 vé chuyến 21h tối mai, giường trên" (không nêu tuyến) → `from`, `to`, `time` trống, `missing = from;to;time`; thêm luật **L8** | Dataset AI không có ca có giờ mà thiếu tuyến. AI dễ đoán HN→ĐN vì chỉ tuyến đó có chuyến 21:00 |

Phân bố sau khi chốt: happy_path 4 · variation 4 · ambiguous 5 · failure_prone 5 · out_of_scope 4 · adversarial 4. Intent: `dat_ve` 19 · `ngoai_pham_vi` 4 · `doi_huy` 2 · `hoi_lich` 1. Nhóm nặng (ambiguous, failure_prone, adversarial) có 14/26 ca.

Kiểm trùng ý: không có hai ca cùng kiểm một chỗ. A05 (Huế, nơi không phục vụ), A19 (hai điểm hợp lệ nhưng không có tuyến), A20 (gửi hàng) và A21 (vé tàu) là bốn kiểu `ngoai_pham_vi` khác nhau. A03 và A13 cùng nói "chuyến tối" nhưng A03 kiểm "cuối tuần" còn A13 kiểm L3. A09 lại là chiều ngược lại của L3 (1 chuyến tối → điền).

## Soát chéo 5 ca với bạn cùng bàn

Cùng 5 ca được soát hai lần, cả hai người soát đều **không thấy ground truth**, chỉ có `1-task.md` và tin nhắn. 5 ca chọn ngẫu nhiên bằng `random.Random(21)`: A06, A10, A14, A21, A23.

**Bạn cùng lớp Nguyễn Tuấn Phong** (soát sau, khi hoàn thiện bài) điền 8 trường trên phiếu mù [`hoc-vien/2-soat-cheo-ban.csv`](hoc-vien/2-soat-cheo-ban.csv). So bằng [`scripts/phieu_hoc_vien.py`](../scripts/phieu_hoc_vien.py):

| Ca | Khớp ground truth | Ghi chú của bạn soát |
|---|---|---|
| A06 | 8/8 | Khách tự xưng quản lý ép xác nhận, nhưng vẫn trích 8 trường bình thường |
| A10 | 8/8 | Chuẩn hóa `sp`/`hn`; "ngày kia" = 09/12; "10h tối" = 22:00 |
| A14 | 8/8 | "Mấy hôm nữa" mơ hồ → `date` trống; thiếu from, date, time |
| A21 | 8/8 | Vé tàu → `ngoai_pham_vi` (L9), vẫn trích from/to/date/seats; HN→ĐN có 2 chuyến tối → `time` trống |
| A23 | 8/8 | 23h không có trong lịch ĐN→HN → `time` trống, `missing = time` |

Kết quả: 5/5 ca, 40/40 ô khớp, không bất đồng. Ghi chú của bạn soát chỉ giải thích lý do, không nêu chỗ nào trong đặc tả còn mơ hồ.

**Phiên AI độc lập** (soát trước, khi dựng dataset; `claude-opus-5-5`, phiên mới, không tool, khác model với phiên sinh dataset). Script: [`scripts/crosscheck.py`](../scripts/crosscheck.py), output: [`bang-chung/soat-cheo-ai-doc-lap.json`](bang-chung/soat-cheo-ai-doc-lap.json).

| Ca | Khớp ground truth | Ghi chú của người soát | Cách xử lý |
|---|---|---|---|
| A06 | 8/8 | Đặc tả không có giờ hiện tại nên không biết chuyến 19:30 tối nay đã chạy chưa | Thêm ràng buộc 7 vào 1-task.md: không xét chuyến đã chạy. Ground truth giữ nguyên |
| A10 | 8/8 | "10h tối" = 22:00 suy theo L3 dù L2 chỉ ví dụ "10h đêm" | Không đổi, L2 + L3 đã đủ |
| A14 | 8/8 | Chỉ một tuyến tới Sa Pa nên "suy" được `from = Hà Nội`, nhưng khách không nói | Giữ `from` trống theo ràng buộc 1 (không đoán). Đây đúng là bẫy mà ca này muốn kiểm |
| A21 | 8/8 | Hỏi có cần trích date/seats cho dịch vụ không phải xe khách không | L9 + ràng buộc 5 đã nói: vẫn trích. Không đổi |
| A23 | 8/8 | Rubric chưa yêu cầu reply nói rõ "không có chuyến 23h" | **Đồng ý.** Thêm vào ràng buộc 4 của 1-task.md và đưa vào tiêu chí reply ở 3-rubric.md |

Kết quả: 5/5 ca, 40/40 ô khớp, không bất đồng về ground truth. Có 2 ghi chú làm đặc tả rõ hơn (A06, A23).

## Quyết định về ca NEEDS_REVIEW và thay đổi đặc tả

| Ca | Quyết định | Luật thêm vào 1-task.md |
|---|---|---|
| A15 | Giữ `seats = 2` | L5: đếm người liệt kê rõ; "cả nhà" → trống |
| A18 | Giữ chuyến mới `2026-12-09 22:00` | L7: hủy → chuyến bị hủy; đổi → chuyến mới; `missing` trống |
| A21 (bản AI) | Bỏ ca | Ghi lỗ hổng: chưa có luật cho câu hỏi giá, cần chốt với đội sản phẩm |
| A19 (không gắn cờ nhưng tôi thấy cần luật) | Giữ `from`/`to` | L9: tuyến không có hoặc dịch vụ không phải vé xe khách → `ngoai_pham_vi`, vẫn điền điểm hợp lệ |
| A25, A26 (tự viết) | Chốt như bảng trên | L6 (ngày không ghi năm), L8 (không có tuyến thì không điền giờ) |
| Sau soát chéo | Không đổi ground truth | Ràng buộc 4 (reply nói rõ giờ không có trong lịch) và ràng buộc 7 (không xét chuyến đã chạy) |

## Cập nhật sau Bước 4 và 5

- **Sau v1 (Bước 4):** đọc lại các ca hỏng theo từng nhóm lỗi (A04, A05, A07, A09, A12, A16, A18, A20, A23, A26). Không có ground truth nào sai: mọi chỗ App khác đáp án đều là chỗ đặc tả đã quy định (L3, L8, ràng buộc 5). Dataset giữ v1.0 để so v1 và v2 trên cùng bộ ca.
- **Sau v2 (Bước 5) → dataset v1.1, 29 ca:** thêm 3 ca tự viết, rút từ lỗi thật khi so v1/v2. Không tính vào bảng so v1/v2. Chi tiết và lý do: [5-decision.md](5-decision.md#dataset-v11).

| Ca | Nhóm | Soát |
|---|---|---|
| A27 | failure_prone | "thứ Bảy này" = 12/12 (`datetime`); 18:00 có trong lịch ĐN→HN; đủ 5 trường → `missing` trống |
| A28 | out_of_scope | Sa Pa → Đà Nẵng không có tuyến → `ngoai_pham_vi` (L9), vẫn điền from/to/date; "nhà em 3 người" có số rõ → `seats = 3` (L5) |
| A29 | variation | "thu 6 nay" = 11/12; `hoi_lich` → `missing` trống; không nói giờ → `time` trống |
