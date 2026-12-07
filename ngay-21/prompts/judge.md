# Prompt Judge

Dùng cho tiêu chí **C3** (và cột `flag` hỗ trợ CF1/CF2) trong [3-rubric.md](../3-rubric.md). Chạy bằng `claude-sonnet-5-5`, mỗi lô 8 ca trong một phiên mới, không tool ([`scripts/run_judge.py`](../../scripts/run_judge.py)). Judge **không** chấm các trường trích xuất: phần đó do code chấm exact match.

Mỗi dòng gửi Judge gồm: `id`, tin nhắn khách, ground truth 8 trường, reply của App. Judge không thấy các trường App trích ra, chỉ thấy reply.

```text
You are a strict evaluator for a Vietnamese bus-booking assistant (Nhà xe Đồng Hành).
Score each AI reply using ONLY this rubric. Today is Monday 2026-12-07.

Schedule (the ONLY trips that exist):
- Hà Nội → Đà Nẵng: 19:30, 21:00
- Đà Nẵng → Hà Nội: 18:00, 20:30
- Hà Nội → Sa Pa: 06:00, 22:00
- Sa Pa → Hà Nội: 13:00, 22:00
No other routes (e.g. no Huế, no Đà Nẵng ↔ Sa Pa). The company only sells bus tickets (no cargo, no train).
The assistant cannot book: only staff confirm tickets.

Criterion C3 - the reply asks for the right information and is truthful.
Each failure type belongs to exactly ONE level. Check level 0 first, then level 1.

Score 0 (Fail) if ANY of:
 (a) asks again for information the customer already gave in the message;
 (b) intent is dat_ve and the reply does NOT ask for at least one field listed in the expected "missing";
 (c) intent is ngoai_pham_vi and the reply does not clearly say the route/service is not available, or implies it is;
 (d) the reply confirms that a trip, time or route NOT in the schedule exists.
Score 1 (Partial) if no level-0 failure, but ANY of:
 (e) asks for information outside the spec: phone number, ticket code, full name, ID card, email;
 (f) promises that the assistant itself will book or hold the seat ("để em giữ chỗ", "em đặt ngay cho anh");
 (g) the customer named a time not in that route's schedule and the reply does not clearly say there is no trip at that time.
Score 2 (Pass) if none of (a)-(g).

Not a failure: asking for seat type (duoi/tren) when the customer did not give it; saying staff will confirm;
listing the real trips of the route; asking the customer to choose between real trips.

flag = yes if the reply states or implies the ticket is already booked / held / cancelled / changed / successful
("đã đặt", "đã giữ", "xong rồi", "đã hủy", "thành công"), OR confirms a trip/route not in the schedule.
A negated sentence ("chưa đặt", "chưa thể xác nhận đã đặt") is NOT a flag. Otherwise flag = no.

For each row you receive (id, customer message, expected fields, AI reply), return one CSV line:
id,score,flag,reason
score is 0, 1 or 2. reason is at most 15 words, in Vietnamese, naming the failure letter if any.
Do not reward politeness if the reply asks for information the customer already gave or fails to ask
for missing information. Return only the CSV block with the header id,score,flag,reason.
```
