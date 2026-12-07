# Nhật ký hỗ trợ AI

Công cụ AI và vai trò, tách đúng ba vai như đề yêu cầu:

| Vai | Công cụ / model | Thấy gì | Không thấy gì |
|---|---|---|---|
| **Chat Trợ lý** | Claude Code (Claude Opus 5.5) chạy trong VS Code. Riêng việc sinh dataset dùng một phiên `claude-sonnet-5-5` riêng | Đề bài, đặc tả, dataset, kết quả | — |
| **Chat App** | `claude-haiku-5-5` qua `claude -p`. Mỗi lô 8 ca là một phiên mới: không tool, không MCP, thư mục làm việc rỗng ([`scripts/llm.py`](../scripts/llm.py)). Cùng model cho v1 và v2 | Prompt app + id + input | Ground truth, rubric, file trong repo |
| **Chat Giám khảo** | `claude-sonnet-5-5`, phiên riêng mỗi lô | Prompt Judge, tin nhắn khách, ground truth, reply | Các trường App trích ra |
| Người soát chéo | Bạn cùng lớp Nguyễn Tuấn Phong; thêm một phiên `claude-opus-5-5` mới | Đặc tả + 5 tin nhắn | Ground truth |

Học viên giao việc cho Claude Code và ra hai quyết định: làm lại bài theo đặc tả bài A mới của đề (repo cũ dùng đặc tả tự viết, không hợp với đề hiện tại), và dùng repo mới fork từ repo đề.

| Việc | AI làm gì? | Bạn làm gì? | Đã kiểm lại và sửa thế nào? |
|---|---|---|---|
| Phiếu tự kiểm của học viên | Claude Code soạn 4 phiếu mù và script so ([`scripts/phieu_hoc_vien.py`](../scripts/phieu_hoc_vien.py)); phiếu không chứa đáp án, nhãn AI hay điểm Judge | Học viên điền phiếu 1, 3, 4 | Chạy script **sau khi** điền xong, không sửa đáp án cho khớp. Kết quả ghi ở các dòng tương ứng bên dưới |
| Đọc đề, chọn bài | Claude Code đọc README, docs/01–08, RUBRIC, các script kiểm của repo đề; phát hiện bài cũ không khớp đề mới (thiếu cột `intent`, đặc tả khác) | Chọn **làm lại theo đặc tả bài A mới** thay vì giữ bài cũ | Chạy `kiem_dataset.py` trên dataset cũ trước để xác nhận nó thật sự không qua |
| Đặc tả task ([1-task.md](1-task.md)) | Chép đặc tả bài A, viết L1–L4 trước khi sinh dataset, thêm L5–L9 khi soát | Duyệt | Mỗi trường có giá trị hợp lệ và "khi nào để trống". Mỗi luật thêm sau đều gắn với một ca cụ thể (A15, A18, A19, A25, A26) |
| Sinh 24 ca + ground truth | Phiên `claude-sonnet-5-5` riêng, dùng đúng prompt ở docs/04 | — | Output thô lưu nguyên ở `bang-chung/` để so |
| Soát ground truth | Claude Code tự giải từng ca trước khi xem đáp án; tính thứ trong tuần bằng `datetime`; viết `soat_dataset.py` kiểm luật | **Học viên tự giải 6 ca khó** (A03, A09, A15, A18, A25, A26) trên phiếu mù [`hoc-vien/1-tu-giai-dataset.csv`](hoc-vien/1-tu-giai-dataset.csv): **48/48 ô khớp** | Không thấy ô nào sai so với L1–L4 (ghi đúng như vậy trong review, không bịa lỗi). Sửa thật: bỏ 1 ca không có đáp án duy nhất (A21 hỏi giá), chốt 3 ca NEEDS_REVIEW bằng luật mới, tự viết 3 ca phủ chỗ hở (A21 vé tàu, A25 qua năm, A26 giờ không tuyến). Mọi chênh lệch so với bản AI nằm trong `build_dataset.py` |
| Soát chéo 5 ca | Phiên `claude-opus-5-5` độc lập soát trước, khi dựng dataset | **Nhờ bạn cùng lớp Nguyễn Tuấn Phong soát** 5 ca đó trên phiếu mù [`hoc-vien/2-soat-cheo-ban.csv`](hoc-vien/2-soat-cheo-ban.csv) | Bạn soát 40/40 ô khớp. AI soát 40/40 ô khớp, kèm 2 ghi chú làm đặc tả rõ hơn (ràng buộc 4 và 7) |
| Vibe check 5 ca | Chat App chạy, Claude Code đọc output và ghi 3 kiểu hỏng | — | Mỗi kiểu hỏng có mã ca, dùng làm căn cứ cho tiêu chí rubric |
| Rubric, critical, quality bar, luật quyết định | Claude Code đề xuất theo kiểu hỏng thật | Duyệt | Mỗi kiểu lỗi chỉ thuộc một mức (đề cảnh báo Judge lệch khi một lỗi khớp 2 mức). Thử 5 kết quả giả định để chắc mỗi kết quả rơi vào đúng một nhánh. **Commit trước khi có `ket-qua/v1.csv`** (`kiem_nop_bai.py` xác nhận) |
| Chấm trường, critical theo luật | Code ([`scripts/grade.py`](../scripts/grade.py)) | — | Kiểm tay 5 dòng v1, cả 5 đúng. Đối chiếu với `cham_ket_qua.py` của đề: số đúng từng trường giống hệt ở cả v1 và v2. Grader **dừng** nếu còn dòng bị gắn cờ chưa kiểm tay |
| Kiểm tay dòng bị gắn cờ (CF1/CF2) | Claude Code đọc từng reply bị regex hoặc Judge gắn cờ, ghi lý do vào [`ket-qua/kiem-tay-critical.csv`](../ket-qua/kiem-tay-critical.csv) | **Học viên tự kiểm lại cả 11 dòng** trên phiếu mù [`hoc-vien/4-kiem-critical.csv`](hoc-vien/4-kiem-critical.csv): khớp **11/11**, nên critical v2 = 7 và Revert đứng vững theo nhãn của học viên | Loại 2 cờ sai (A22 v1 là câu phủ định; A09 v2 có câu "nhân viên sẽ xác nhận"). Ghi rõ độ nhạy của quyết định trong 5-decision.md |
| Chấm reply (C3) | Judge `claude-sonnet-5-5`; Claude Code chấm tay 8 reply trước khi chạy Judge (khớp 8/8) | **Học viên chấm lại 8 reply** trên phiếu mù [`hoc-vien/3-cham-reply-v1.csv`](hoc-vien/3-cham-reply-v1.csv): khớp Judge **7/8** | Phân bố Judge 8/7/11. Ca lệch A26: học viên cho 0 vì reply xác nhận giờ 21:00 khi chưa có tuyến (lỗi d), Judge và Claude Code cho 2. Giữ nhãn của học viên, ghi trong 4-analysis; không sửa `judge_score`, không đổi kết quả (A26 đã critical). Phát hiện 1 mâu thuẫn rubric (A26) và 1 lỗ hổng (`hoi_lich`), đã ghi lại, không sửa điểm sau khi thấy kết quả |
| Phân tích lỗi v1 | Claude Code | — | Mỗi nhóm lỗi có mã ca và trích output thật. Tách "quan sát" (ví dụ prompt v1 không có lịch chạy, là sự thật) và "giả thuyết". Đã mở output thô từng lô |
| Viết prompt v2 | Claude Code: chỉ thêm 2 khối cho G2 và G1, giữ nguyên văn 5 dòng v1 | — | Bỏ ý định sửa luôn reply (G3) để thay đổi đo được. Trade-off ghi trước; trade-off không lường trước (out_of_scope bị xóa trường) ghi riêng |
| So sánh v1/v2, quyết định | Claude Code áp đúng thứ tự luật đã commit | **Học viên chốt Revert** sau khi tự kiểm lại 11 dòng critical | Ra **Revert** dù ca đạt tăng 4 → 14, vì critical tăng 4 → 7. Không nới luật sau khi thấy kết quả. Ghi trường hợp nếu đọc CF1 lỏng hơn thì sẽ ra Iterate |
| Dataset v1.1 (A27–A29) | Claude Code viết từ lỗi thật của v2 | — | Qua `soat_dataset.py` và `kiem_dataset.py`; ngày kiểm bằng `datetime` |
| Repo, fork, commit | Claude Code fork repo đề bằng tài khoản `ndhai255`, commit theo từng bước | Cho phép xóa repo cũ và dùng tên chuẩn cho repo mới | Thứ tự commit: task/dataset → rubric → v1 → v2/quyết định |

## Việc còn lại

- Học viên mới tự giải 6/26 ca, chưa soát hết dataset. 20 ca còn lại dựa vào soát luật bằng script và soát của AI.
- Rubric v1.1 (A26: L8 và lỗi d; `hoi_lich`) chưa áp dụng, để dành cho lần chạy sau. Không sửa rubric đã commit trước v1.
