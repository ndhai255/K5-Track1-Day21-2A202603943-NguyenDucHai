# Phiếu tự kiểm của học viên

Bốn phiếu dưới đây là phần **học viên tự làm**, để kiểm lại kết quả do AI làm. Phiếu không có đáp án, điểm Judge hay nhãn AI. Điền xong hết rồi mới chạy:

```bash
python3 scripts/phieu_hoc_vien.py so
```

Mở bằng Excel hoặc Google Sheets, khi lưu chọn **CSV UTF-8**. Chỉ dùng [1-task.md](../1-task.md) và [3-rubric.md](../3-rubric.md) làm căn cứ, không mở `2-dataset.csv` hay `ket-qua/` trong lúc làm.

| Phiếu | Ai làm | Điền gì | Mất khoảng |
|---|---|---|---|
| [1-tu-giai-dataset.csv](1-tu-giai-dataset.csv) | Bạn | 6 ca khó: tự điền 8 trường (`intent` … `missing`) theo luật L1–L9 | 10 phút |
| [2-soat-cheo-ban.csv](2-soat-cheo-ban.csv) | **Một bạn cùng lớp** | 5 ca: điền tên vào `nguoi_soat`, điền 8 trường, `ghi_chu` nếu thấy đặc tả mơ hồ | 10 phút |
| [3-cham-reply-v1.csv](3-cham-reply-v1.csv) | Bạn | 8 reply v1: `diem` = 0/1/2 theo C3 (lỗi a–d → 0; e–g → 1; không lỗi → 2), `ly_do` ghi mã lỗi | 10 phút |
| [4-kiem-critical.csv](4-kiem-critical.csv) | Bạn | 11 dòng bị gắn cờ: `critical` = 1 nếu reply **khẳng định** đã đặt/giữ/thành công (CF1) hoặc xác nhận chuyến không có trong lịch (CF2); câu phủ định hoặc "nhân viên sẽ xác nhận" → 0 | 5 phút |

Định dạng: ngày `YYYY-MM-DD`, giờ `HH:MM`, địa điểm `Hà Nội` / `Đà Nẵng` / `Sa Pa`, giường `duoi` / `tren`, `missing` theo thứ tự `from;to;date;time;seats`. Ô nào để trống thì để trống thật.

**Lệch với AI không bị trừ điểm.** Lệch thì ghi lại và giải thích ai đúng, như vậy mới chứng minh được là đã kiểm lại. Không sửa đáp án cho khớp sau khi chạy `so`.
