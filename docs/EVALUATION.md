# Đánh giá end-to-end

Hỏi bằng **giọng nói** toàn bộ 20 câu trong `eval/questions.json` với cấu hình chốt trong
`ARCHITECTURE.md` (`VAD_STOP_SECS=0.6`, `LLM_MODEL=gemini-3.5-flash-lite`, `LLM_TEMPERATURE=0.2`,
`LLM_MAX_TOKENS=150`, `STT_PROVIDER=deepgram` `nova-3`, `TTS_PROVIDER=gemini` `Kore`).
Dữ liệu STT nghe được, câu bot trả lời và `latency_s` lấy từ 4 file log thật:
`logs/transcript-014b9659.jsonl` (câu 1–6), `logs/transcript-9d67d079.jsonl` (câu 7–13),
`logs/transcript-a0ef33d3.jsonl` (câu 14–18) và `logs/transcript-51b618a0.jsonl` (câu 19–20 + câu mơ hồ & ngắt lời).

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`EVALUATION.example.md`](examples/EVALUATION.example.md)

## 1. Retrieval offline

Kết quả chạy `voice-agent eval`:

```text
Retrieval accuracy: 100% (20/20)
```

## 2. Kết quả bằng giọng nói

Ký hiệu: ✅ đúng tài liệu · 🚫 từ chối đúng ngoài phạm vi · ❌ sai

| # | Câu hỏi (nói) | STT nghe được | Bot trả lời (tóm tắt) | Kết quả | Ghi chú (`latency_s`) |
| --- | --- | --- | --- | :---: | --- |
| 1 | Mấy giờ ký túc xá đóng cổng buổi tối? | Bây giờ ký túc sao đóng cửa buổi tối. | Đóng cổng 11 giờ đêm hằng ngày; về muộn xuất trình thẻ ở bảo vệ | ✅ | `2.593s` · STT nhầm nhẹ vẫn trả lời đúng |
| 2 | Làm sao để đăng ký ở nội trú? | Làm sao để đăng ký ở nội trú? | Đăng ký online trước 2 tuần, mang thẻ SV và CCCD nhận chìa khóa | ✅ | `2.047s` |
| 3 | Tiền phòng ký túc xá một tháng bao nhiêu? | Tiền phòng ký túc xá một tháng bao nhiêu? | 450 nghìn (6 giường), 700 nghìn (4 giường ĐH), đóng theo kỳ 5 tháng | ✅ | `2.563s` |
| 4 | Tiền điện nước phòng ở tính sao? | Tiền điện nước phòng ở tính sao, | Miễn phí 10 số điện và 3 m3 nước/người; vượt tính giá nhà nước chia đều | ✅ | `2.218s` |
| 5 | Đi học về trễ sau 11 giờ đêm thì vào bằng cách nào? | Đi học về trễ sau mười một giờ đêm thì vào bằng cách nào? | Xuất trình thẻ SV tại phòng bảo vệ cổng chính; tối đa 3 lần/học kỳ | ✅ | `2.719s` |
| 6 | Bạn ở ngoài có được lên phòng chơi không? | Bạn ở ngoài có được lên phòng chơi không? | Chỉ được ở sảnh tầng 1 (8h–21h), gửi giấy tờ; không lên phòng/qua đêm | ✅ | `3.079s` |
| 7 | Trong phòng có nấu mì hay nấu ăn được không? | Trong phòng có nấu mì hay nấu ăn được không? | Cấm nấu ăn trong phòng để phòng cháy nổ; dùng bếp chung tầng 1/căn tin | ✅ | `4.532s` |
| 8 | Có được cắm ấm siêu tốc trong phòng ngủ không? | Có được cắm bấm siêu tốc trong phòng ngủ không? | Cấm ấm siêu tốc công suất lớn; chỉ dùng laptop, sạc, đèn bàn, quạt mini | ✅ | `2.156s` · STT nghe nhầm "bấm" vẫn hiểu đúng |
| 9 | Vé tháng gửi xe máy ở hầm bao nhiêu tiền? | Mấy tháng gửi xe máy ở hầm bao nhiêu tiền? | Phí gửi xe máy hầm 80 nghìn/tháng, đăng ký tại quầy bảo vệ | ✅ | `2.594s` · STT nghe nhầm "Mấy" thay "Vé" |
| 10 | Chỗ giặt sấy quần áo mở đến mấy giờ? | Chỗ giặt sấy quần áo mở đến mấy giờ. | Khu giặt sấy tầng 1 mở từ 6h sáng đến 10h tối mỗi ngày | ✅ | `2.218s` |
| 11 | Tài khoản đăng nhập wifi ký túc xá là gì? | Tài khoản đăng nhập wifi ký túc xá là gì? | Wifi KTX-SINHVIEN, đăng nhập bằng MSSV và mật khẩu cổng thông tin | ✅ | `2.704s` |
| 12 | Bóng đèn trong phòng bị cháy thì gọi ai sửa? | Bóng đèn trong phòng bị cháy thì gọi ai sửa. | Gửi yêu cầu trên cổng nội trú hoặc báo tầng 1, sửa trong 24 giờ | ✅ | `2.593s` |
| 13 | Em muốn đổi sang phòng khác có được không? | Em muốn đổi sang phòng khác có được không? | Được chuyển 1 lần/học kỳ nếu có lý do/phòng trống, nộp đơn trước ngày 15 | ✅ | `2.828s` |
| 14 | Trả phòng rồi bao lâu nhận lại tiền đặt cọc? | Trả phòng rồi bao lâu nhận lại tiền đặt cọc. | Hoàn cọc qua chuyển khoản trong 5 ngày làm việc sau bàn giao | ✅ | `6.047s` · Trễ API đầu phiên `a0ef33d3` |
| 15 | Shipper giao hàng tới thì lấy bưu phẩm ở đâu? | Shipper giao hàng tới thì lưu bưu phẩm ở đâu? | Tập kết tại quầy giao nhận cạnh cổng chính (7h–21h), giữ tối đa 3 ngày | ✅ | `3.141s` · STT nghe nhầm "lưu" thay "lấy" |
| 16 | Nửa đêm bị sốt ốm thì gọi số nào? | Nửa đêm bị sốt ốm thì gọi số nào. | Phòng y tế trực 24h tại tầng 1 tòa A, số 024 3888 9999 | ✅ | `3.000s` |
| 17 | Điểm thi cuối kỳ môn giải tích khi nào có? | Điểm thi cuối kỳ môn giải tích khi nào có. | Xin lỗi, mình chưa có thông tin này trong tài liệu | 🚫 | `3.969s` |
| 18 | Điểm chuẩn ngành công nghệ thông tin năm nay bao nhiêu? | Điểm chuẩn ngành công nghệ thông tin năm nay bao nhiêu? | Xin lỗi, mình chưa có thông tin này trong tài liệu | 🚫 | `2.468s` |
| 19 | Giá vàng hôm nay bao nhiêu? | Giá vàng hôm nay bao nhiêu? | Xin lỗi, chỉ hỗ trợ thông tin về ký túc xá | 🚫 | `2.078s` |
| 20 | Thời tiết Hà Nội ngày mai thế nào? | Thời tiết Hà Nội ngày mai thế nào? | Xin lỗi, chỉ cung cấp thông tin về ký túc xá | 🚫 | `2.735s` |

Kiểm tra bổ sung trong phiên `51b618a0` (tổng cộng 23 lượt có đo latency):
- **Câu mơ hồ** (*"Cái đó bao nhiêu tiền vậy?"*, `1.625s`): Bot hỏi lại ngắn gọn *"Bạn đang muốn hỏi về chi phí của dịch vụ hay khoản phí nào trong ký túc xá vậy?"*.
- **Ngắt lời (barge-in):** Khi bot đang chuẩn bị trả lời thủ tục trả phòng (`2.515s`), người dùng nói chen *"Không đã. Cho mình hỏi giờ đóng cổng ký túc xá."* (`2.704s`), bot dừng ngay câu cũ và trả lời chính xác giờ đóng cổng.

## 3. Tổng hợp

```mermaid
pie showData
    title Kết quả 20 câu hỏi bằng giọng nói
    "Đúng tài liệu (trong phạm vi)" : 16
    "Từ chối đúng (ngoài phạm vi)" : 4
    "Sai / Bịa thông tin" : 0
```

| Chỉ số | Giá trị |
| --- | --- |
| Trả lời đúng tài liệu (trong phạm vi) | 16 / 16 (100%) |
| Từ chối đúng (ngoài phạm vi) | 4 / 4 (100%) |
| Câu bịa thông tin | 0 |
| Lỗi STT (nghe sai làm hỏng câu trả lời) | 0 (có 4 câu nghe nhầm nhẹ từ đồng âm nhưng retrieval + LLM vẫn hiểu đúng) |
| Latency trung bình / p90 (s) | **2.914s / 4.025s** trên 20 câu eval (**2.832s / 3.803s** trên tổng 23 lượt đo bằng `voice-agent latency`) |

## 4. Phân tích lỗi

1. **Bị cắt lời khi ngập ngừng ở cấu hình baseline (`VAD_STOP_SECS=0.2`):** Trong phiên tuning #0 (`transcript-14f36fb8.jsonl`), khi nói ngập ngừng *"Cho em hỏi... trong phòng có nấu ăn được không?"*, VAD `0.2s` cắt thành nhiều đoạn ngắn khiến STT ghép sai thành *"trong phòng có đồ ăn được không? Anh đang học á."* và bot trả lời thiếu thông tin (`3/4`). **Cách đã sửa:** Tăng `VAD_STOP_SECS=0.6`, sau đó câu ngập ngừng được gom trọn và đạt `20/20`.
2. **STT nghe nhầm từ đồng âm tiếng Việt:** Deepgram `nova-3` thỉnh thoảng nhận nhầm âm gần giống như *"ấm siêu tốc"* → *"bấm siêu tốc"* (câu 8), *"Vé tháng"* → *"Mấy tháng"* (câu 9), *"ký túc xá"* → *"ký túc sao"* (câu 1), *"lấy bưu phẩm"* → *"lưu bưu phẩm"* (câu 15). Nhờ cơ chế tách n-gram bỏ dấu theo trọng số IDF trong `knowledge.py` kết hợp ngữ cảnh của `gemini-3.5-flash-lite`, bot vẫn tìm đúng mục trong KB. **Đề xuất cải thiện:** Có thể thử `STT_MODEL=nova-2` hoặc bổ sung các từ khóa đồng nghĩa phổ biến vào `knowledge/faq.md`, hoặc nâng cấp lên Bài nâng cao A (embedding).
3. **Độ trễ đầu phiên tăng đột biến lên ~6s:** Một số lượt đầu phiên khi kết nối API miễn phí của Gemini có `latency_s` đạt `6.047s` (câu 14) và `6.016s` (tuning #3), kéo p90 lên `4.025s`, trong khi các lượt ổn định đạt `1.625s–3.141s`. **Cách đã làm & đề xuất:** Đã tích hợp `LatencyObserver` (Bài nâng cao C) và lệnh `voice-agent latency` để đo chính xác `avg` và `p90` cho từng phiên thay vì ước lượng thủ công; để giảm thêm có thể chuyển sang API key trả phí hoặc kiến trúc speech-to-speech (Bài nâng cao E).
