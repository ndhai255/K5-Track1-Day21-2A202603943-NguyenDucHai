<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/python-3.9%2B-2e548a?style=flat-square">
  <img alt="Buổi" src="https://img.shields.io/badge/bu%E1%BB%95i-120%20ph%C3%BAt-1a3355?style=flat-square">
  <img alt="Hình thức" src="https://img.shields.io/badge/c%C3%A1%20nh%C3%A2n-kh%C3%B4ng%20c%E1%BA%A7n%20API%20key-2f8f5b?style=flat-square">
  <img alt="Track" src="https://img.shields.io/badge/AI20K-Track%201%20%C2%B7%20Day%2021-667085?style=flat-square">
</p>

<h3 align="center">Lab ngày 21 · AI Evaluation Playbook<br><em>Làm sao biết tính năng AI chạy ổn khi gặp nhiều khách hàng?</em></h3>

---

> **Ví dụ hư cấu.** Nhà xe, lịch chuyến và mọi câu khách hỏi trong [`du-lieu/`](du-lieu/) là giả lập. Không đưa dữ liệu thật của khách hoặc thông tin cá nhân của người khác vào repo Public.

Bạn dựng một bộ evaluation nhỏ, chạy phiên bản v1, phân tích lỗi, sửa prompt và chạy lại để ra quyết định **Ship, Iterate hoặc Revert** dựa trên bằng chứng.

**Hình thức:** làm cá nhân, 120 phút, nộp link repo trên LMS trước 23:59 cùng ngày học. Mở ba cuộc chat riêng: **Trợ lý**, **App** và **Giám khảo**. Chat App không được xem ground truth; dùng cùng model cho App v1 và v2.

**Dành cho ai:** không cần API key hay biết code. Bạn cần một công cụ chat AI và Google Sheets hoặc Excel. Python 3.9+ (không cài thêm thư viện) chỉ để chạy script tự kiểm. [Xem các chặng và điểm tự kiểm](CHECKPOINTS.md).

**Sau buổi học bạn làm được:**
- định nghĩa task AI bằng input, output có giá trị hợp lệ và ca biên, thay vì "câu trả lời hay";
- dựng dataset có ground truth đã tự soát, phủ nhiều nhóm ca;
- viết rubric quan sát được, tách lỗi nghiêm trọng, chốt quality bar và luật quyết định **trước** khi chạy;
- phân tích lỗi theo tiêu chí, nhóm ca và mã ca, rồi ra quyết định ship theo luật đã viết.

## Trước buổi học

1. Tạo repo của bạn theo [hướng dẫn nộp bài](SUBMISSION.md), clone về máy rồi chạy:

```bash
python3 check_setup.py
```

Khi thấy `Sẵn sàng`, máy đã chạy được các script tự kiểm.

Trên Windows, chạy trong PowerShell và bật UTF-8 để script in được tiếng Việt; nếu máy dùng lệnh `python`, thay `py` bằng `python`.

```powershell
$env:PYTHONUTF8 = "1"
py check_setup.py
```

2. Đọc [đề bài và cách làm](docs/01-overview.md). Muốn chắc chắn xong trong giờ, chọn [bài A: trợ lý đặt vé](docs/02-example.md).

## Lịch buổi học (120 phút)

```mermaid
flowchart LR
    M["0:00 Mở đầu<br/>làm mẫu 2 ca"] --> B1["0:10 Bước 1<br/>task"]
    B1 --> B2["0:20 Bước 2<br/>dataset"]
    B2 --> B3["0:45 Bước 3<br/>rubric, commit"]
    B3 --> B4["1:05 Bước 4<br/>chạy v1, phân tích"]
    B4 --> B5["1:30 Bước 5<br/>v2, quyết định"]
    B5 --> B6["1:50 Bước 6<br/>AI log, nộp"]
```

| Giờ | Phần | Bạn làm ra |
|---|---|---|
| 0:00–0:10 | Mở đầu: coach làm mẫu 2 ca bài A | |
| 0:10–0:20 | [Bước 1 · Chọn bài toán, định nghĩa task](docs/03-task.md) | [`ngay-21/1-task.md`](ngay-21/1-task.md) |
| 0:20–0:45 | [Bước 2 · Dataset và tự soát](docs/04-dataset.md) | [`ngay-21/2-dataset.csv`](ngay-21/2-dataset.csv), [`2-dataset-review.md`](ngay-21/2-dataset-review.md) |
| 0:45–1:05 | [Bước 3 · Vibe check, rubric, graders, quality bar](docs/05-rubric.md) | [`ngay-21/3-rubric.md`](ngay-21/3-rubric.md), [`prompts/judge.md`](ngay-21/prompts/judge.md) |
| 1:05–1:30 | [Bước 4 · Chạy v1 và phân tích lỗi](docs/06-run.md) | `ket-qua/v1.csv`, [`ngay-21/4-analysis.md`](ngay-21/4-analysis.md) |
| 1:30–1:50 | [Bước 5 · Sửa prompt, đo lại, quyết định](docs/07-improve.md) | [`prompts/app-v2.md`](ngay-21/prompts/app-v2.md), `ket-qua/v2.csv`, [`5-decision.md`](ngay-21/5-decision.md) |
| 1:50–2:00 | [Bước 6 · AI log và nộp](docs/08-submission.md) | [`ngay-21/AI_SUPPORT_LOG.md`](ngay-21/AI_SUPPORT_LOG.md), README |

Bản 90 phút và cách chia giờ chi tiết: [docs/08-submission.md](docs/08-submission.md#gợi-ý-chia-thời-gian). File [`du-lieu/bus-sample.csv`](du-lieu/bus-sample.csv) chỉ là ví dụ 6 ca; dataset nộp cần ít nhất 20 ca thuộc ít nhất 5 nhóm.

## Thứ tự cần giữ

1. Chốt task, dataset, rubric, ngưỡng chất lượng và luật quyết định. **Commit `ngay-21/3-rubric.md` trước khi tạo hoặc commit `ket-qua/v1.csv`.**
2. Chạy v1: chỉ đưa input cho Chat App, không đưa đáp án. Chấm và phân tích theo tiêu chí, nhóm ca và mã ca; đếm lỗi nghiêm trọng riêng.
3. Đổi prompt một lần, chạy lại **toàn bộ** dataset với cùng model và cách chấm; ghi cả ca cải thiện lẫn regression. Thêm ít nhất 2 ca mới vào dataset sau khi so sánh, ghi rõ phiên bản dataset.
4. Ghi rõ AI giúp gì và bạn đã kiểm thế nào. Không chấm việc v2 cao hay thấp, mà chấm quy trình và bằng chứng.

## Cấu trúc repo

| Thư mục, file | Dùng để |
|---|---|
| [`ngay-21/`](ngay-21/) | Bài làm của bạn: 5 file theo bước, AI log, ba prompt |
| [`du-lieu/`](du-lieu/) | Dữ liệu mẫu bài A (chỉ đọc) |
| [`ket-qua/`](ket-qua/) | Kết quả chạy `v1.csv`, `v2.csv`; header gợi ý ở [`ket-qua/README.md`](ket-qua/README.md) |
| [`scripts/`](scripts/) | Script tự kiểm: `kiem_dataset.py`, `cham_ket_qua.py`, `kiem_nop_bai.py` |
| [`docs/`](docs/) | Hướng dẫn từng bước |
| [RUBRIC.md](RUBRIC.md) · [SUBMISSION.md](SUBMISSION.md) · [CHECKPOINTS.md](CHECKPOINTS.md) | Thang 100 điểm · cách nộp · điểm tự kiểm từng chặng |

## Thông tin học viên

- Họ và tên: Nguyễn Đức Hải
- Mã học viên: 2A202603943
- Bài đã chọn: **A**, Trợ lý đặt vé Nhà xe Đồng Hành (đặc tả ở [docs/02-example.md](docs/02-example.md), luật chốt thêm L1–L9 ở [ngay-21/1-task.md](ngay-21/1-task.md))
- Công cụ và model dùng cho Chat App v1 và v2: **`claude-haiku-5-5`** cho cả v1 và v2, gọi qua Claude Code CLI (`claude -p`). Mỗi lô 8 ca là một phiên mới, không tool, không đọc được repo. Giám khảo: `claude-sonnet-5-5` (phiên riêng). Chat Trợ lý: Claude Code (Claude Opus 5.5). Chi tiết ở [AI_SUPPORT_LOG](ngay-21/AI_SUPPORT_LOG.md).

## Ba dòng trả lời sếp

- Kết quả v1: **4/26 ca đạt (15%)**, có **4 lỗi nghiêm trọng**: App điền giờ chuyến không có thật (8h sáng, 23h…) vì prompt không có lịch chạy, và trường `missing` sai ở 20/26 ca. Trượt cả 4 ngưỡng.
- Kết quả v2: **14/26 ca đạt (54%)**: `time` và `missing` đúng 100%, hết lỗi bịa chuyến. Nhưng lỗi nghiêm trọng **tăng lên 7**: reply báo khách "Đã ghi nhận đặt 2 vé…" như vé đã đặt xong. Ngoài ra ca ngoài phạm vi bị xóa hết trường (3 ca thụt lùi).
- Quyết định: **Revert v2, chưa ship bản nào.** Luật viết trước khi chạy: lỗi nghiêm trọng tăng thì Revert dù tỷ lệ đạt tăng. Báo khách "đã đặt" sai còn đắt hơn điền sai giờ. Vòng sau giữ phần sửa lịch/`missing` của v2, thêm luật reply "AI không đặt vé, nhân viên xác nhận", đo lại trên dataset v1.1 (29 ca).

## Bài làm

| Bước | File | Ghi chú |
|---|---|---|
| 1 · Task | [ngay-21/1-task.md](ngay-21/1-task.md) | 8 trường, luật L1–L9, 10 ca biên |
| 2 · Dataset | [ngay-21/2-dataset.csv](ngay-21/2-dataset.csv), [2-dataset-review.md](ngay-21/2-dataset-review.md) | v1.0: 26 ca, 6 nhóm (so v1/v2) · v1.1: 29 ca. Bản AI đề xuất và soát chéo ở [`ngay-21/bang-chung/`](ngay-21/bang-chung/) |
| 3 · Rubric | [ngay-21/3-rubric.md](ngay-21/3-rubric.md), [prompts/judge.md](ngay-21/prompts/judge.md) | Commit trước `ket-qua/v1.csv` |
| 4 · v1 | [ket-qua/v1.csv](ket-qua/v1.csv), [ngay-21/4-analysis.md](ngay-21/4-analysis.md) | Judge khớp nhãn tay 8/8 |
| 5 · v2 | [prompts/app-v2.md](ngay-21/prompts/app-v2.md), [ket-qua/v2.csv](ket-qua/v2.csv), [ngay-21/5-decision.md](ngay-21/5-decision.md) | Revert |
| 6 · AI log | [ngay-21/AI_SUPPORT_LOG.md](ngay-21/AI_SUPPORT_LOG.md) | |

Cột của `ket-qua/v*.csv` theo header gợi ý ở [ket-qua/README.md](ket-qua/README.md) (`ok_*`, `critical`, `judge_score`, `case_pass`), cộng thêm vài cột giải thích: `c1`, `category`, `kw_flag`, `judge_flag`, `cf_reply_manual`, `cf2_time`, `cf3_date`, `n_cau`, `judge_reason`. Output thô từng lô của App và Judge nằm ở [`ket-qua/raw/`](ket-qua/raw/).

Tái lập (cần Claude Code CLI):

```bash
python3 scripts/run_app.py   --prompt ngay-21/prompts/app-v1.md --out ket-qua/raw/v1_app.csv
python3 scripts/run_judge.py --app ket-qua/raw/v1_app.csv --out ket-qua/raw/v1_judge.csv
python3 scripts/grade.py     --app ket-qua/raw/v1_app.csv --judge ket-qua/raw/v1_judge.csv \
                             --manual ket-qua/kiem-tay-critical.csv --out ket-qua/v1.csv
python3 scripts/cham_ket_qua.py ket-qua/v1.csv     # đối chiếu bằng script của đề
```

v1 và v2 chạy trên 26 ca của dataset v1.0. Dataset hiện là v1.1 (29 ca), nên `cham_ket_qua.py` sẽ báo "thiếu 3 ca" (A27–A29). Đây là chủ ý: các ca này dành cho lần chạy sau.
