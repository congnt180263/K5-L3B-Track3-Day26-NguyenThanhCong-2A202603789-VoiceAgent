# Voice Agent Architecture Record

Team cập nhật tài liệu này cùng source. Ghi quyết định kiểm chứng được (số liệu, file, lệnh),
không ghi API key. `voice-agent submission-check` fail nếu còn chữ `TODO`.

> 👀 Xem bài mẫu đã điền đầy đủ, có sơ đồ và biểu đồ: [`ARCHITECTURE.example.md`](docs/examples/ARCHITECTURE.example.md)

## 1. System overview

**Domain:** Hỏi đáp nội quy, thủ tục và dịch vụ **Ký túc xá Sinh viên**.
**Người dùng mục tiêu:** Sinh viên nội trú hoặc sắp nhập học cần hỏi nhanh bằng giọng nói về giờ đóng cổng, phí phòng, điện nước, gửi xe, giặt sấy, wifi, sửa chữa, chuyển/trả phòng và y tế.
**Phạm vi:** 18 chủ đề trong `knowledge/faq.md`. **Ngoài phạm vi:** điểm thi, học phí, thời tiết, giá cả thị trường → từ chối lịch sự và gợi ý hỏi chủ đề ký túc xá.

```text
Mic ─► WebRTC ─► Silero VAD ─► Deepgram STT ─► Google Gemini LLM ◄──► search_knowledge
                                                       │
Loa ◄── WebRTC ◄────────────── Gemini TTS ◄────────────┘
                                 │
                     LatencyObserver ─► logs/transcript-<session>.jsonl
```

## 2. Thành phần và cấu hình chốt

| Thành phần | Provider / model | Tham số chính | Lý do chọn |
| --- | --- | --- | --- |
| STT | Deepgram `nova-3` | `AGENT_LANGUAGE=vi` | Hỗ trợ streaming tiếng Việt, dùng free credit |
| LLM | Google Gemini `gemini-3.5-flash-lite` | `temperature=0.2`, `max_tokens=150` | Phản hồi nhanh, bám sát tài liệu và trả lời súc tích dưới 3 câu |
| TTS | Google Gemini `GeminiTTSService` (`gemini-3.8-flash-lite-tts`) | `voice=Kore`, `speed=1.0`, `prompt` tiếng Việt | Tạo audio tiếng Việt trực tiếp qua Gemini API key, không cần thêm tài khoản trả phí |
| VAD / turn-taking | Silero VAD | `VAD_STOP_SECS=0.6`, `VAD_CONFIDENCE=0.7`, `ALLOW_INTERRUPTIONS=true` | Giảm cắt lời khi ngập ngừng so với `0.2s`, không phải chờ lâu như `0.9s` |
| Knowledge base | 18 mục trong `knowledge/faq.md` | `KB_TOP_K=3`, `KB_MIN_SCORE=0.2` | Retrieval keyword + IDF đạt 100% (20/20) trên `eval/questions.json` |
| Latency Observer (Bài nâng cao C) | `LatencyObserver` (`src/voice_agent/observers.py`) | Đo `UserStoppedSpeakingFrame` → `BotStartedSpeakingFrame` | Tự động ghi `latency_s` từng lượt vào JSONL và thống kê avg/p90 qua `voice-agent latency` |

## 3. Grounding và an toàn

- System prompt trong `src/voice_agent/prompts.py` yêu cầu trả lời bằng tiếng Việt, tối đa 3 câu ngắn, không dùng markdown/emoji/bảng/gạch đầu dòng để TTS đọc tự nhiên.
- Với mọi câu hỏi kiến thức, LLM bắt buộc gọi tool `search_knowledge` trước khi trả lời và chỉ dùng nội dung trong `results`.
- Khi `found=false`, agent trả lời theo mẫu *"Xin lỗi, mình chưa có thông tin này trong tài liệu."* và gợi ý chuyển chủ đề khác; câu chào hỏi/cảm ơn không cần gọi tool.
- `TranscriptLogger` (`src/voice_agent/transcript.py`) chỉ lưu text hội thoại và số đo `latency_s` theo từng lượt; không ghi audio và không ghi API key. `.env` nằm trong `.gitignore`.

## 4. Thí nghiệm tuning

Đo latency = từ lúc ngừng nói đến lúc nghe tiếng đầu tiên của bot (`LatencyObserver` ghi vào `logs/transcript-*.jsonl`, tổng hợp bằng `voice-agent latency logs/transcript-*.jsonl`). Mỗi cấu hình hỏi cùng ≥ 5 câu.

| # | Thay đổi so với baseline | Latency TB (s) | Số lần bị cắt lời | Đúng / tổng | Nhận xét |
| --- | --- | ---: | ---: | ---: | --- |
| 0 | Baseline (`VAD_STOP_SECS=0.2`, `gemini-3.5-flash-lite`, `max_tokens=300`) | 2.41 (p90: 2.57) | 1 | 3/4 | Ngập ngừng "Cho em hỏi..." bị tách lượt sớm; câu 5 ngắt kết nối trước khi bot trả lời (`transcript-14f36fb8.jsonl`) |
| 1 | `VAD_STOP_SECS=0.6` | 2.51 (p90: 2.93) | 0 | 5/5 | Hết cắt lời khi ngập ngừng; câu 5 từ chối đúng (`transcript-4d2cc68c.jsonl`) |
| 2 | `VAD_STOP_SECS=0.9` | 2.49 (p90: 2.68) | 0 | 5/5 | Gom trọn câu ngập ngừng và ngắt nghỉ nhẹ, nhưng cảm giác chờ lâu hơn trước khi bot bắt đầu xử lý (`transcript-79932b0d.jsonl`) |
| 3 | #1 + `LLM_MAX_TOKENS=150`, `LLM_TEMPERATURE=0.2` | 3.67 (p90: 5.99) | 0 | 5/5 | Câu trả lời gọn, bám tài liệu; 2 lượt đầu trễ API ~6s, 3 lượt sau ổn định `1.67–2.44s` (`transcript-7017877c.jsonl`) |

```mermaid
%%{init: {"themeVariables": {"xyChart": {"plotColorPalette": "#7e57c2"}}}}%%
xychart-beta
    title "Latency trung bình đo tự động theo cấu hình (s)"
    x-axis ["#0 baseline", "#1 VAD 0.6", "#2 VAD 0.9", "#3 chot"]
    y-axis "giay" 0 --> 4.5
    bar [2.41, 2.51, 2.49, 3.67]
```

**Kết luận cấu hình chốt và trade-off:** Chốt **Cấu hình #3** (`VAD_STOP_SECS=0.6`, `LLM_MAX_TOKENS=150`, `LLM_TEMPERATURE=0.2`). Tăng `VAD_STOP_SECS` từ `0.2s` lên `0.6s` loại bỏ lỗi cắt lời sớm khi ngập ngừng (từ 3/4 ở #0 lên 5/5 ở #1–#3) mà không phải chờ chậm như `0.9s` ở #2. Giới hạn `max_tokens=150` và `temperature=0.2` giúp câu trả lời súc tích hơn cho TTS; trade-off thực tế cho thấy độ trễ còn phụ thuộc vào biến động mạng/API của nhà cung cấp (2 lượt đầu phiên #3 lên ~6s làm trung bình tăng, nhưng khi ổn định các lượt sau chỉ còn `1.67–2.44s`).

## 5. Failure policy

| Tình huống | Hành vi mong muốn | Đã kiểm tra? |
| --- | --- | --- |
| Câu hỏi ngoài tài liệu | Từ chối lịch sự, gợi ý chủ đề khác | ✅ Đã kiểm tra: offline 4/4 `null` (`voice-agent eval`); giọng nói 4/4 từ chối đúng (`transcript-a0ef33d3.jsonl`, `transcript-51b618a0.jsonl`) |
| STT nghe sai / câu mơ hồ | Hỏi lại một câu ngắn | ✅ Đã kiểm tra: câu mơ hồ *"Cái đó bao nhiêu tiền vậy?"* bot hỏi lại ngắn gọn; STT nghe nhầm nhẹ (*"bấm siêu tốc"*, *"Mấy tháng"*) vẫn trả lời đúng (`transcript-51b618a0.jsonl`, `transcript-9d67d079.jsonl`) |
| Người dùng ngắt lời | Bot dừng phát âm thanh ngay khi `ALLOW_INTERRUPTIONS=true` | ✅ Đã kiểm tra: khi bot đang trả lời thủ tục trả phòng, người dùng nói chen *"Khoan đã..."* bot dừng câu cũ và trả lời ngay câu giờ đóng cổng (`transcript-51b618a0.jsonl`) |
| Provider lỗi 401/429/timeout | `voice-agent check --online` kiểm tra key trước khi chạy | ✅ Đã kiểm tra `voice-agent check --online` báo `deepgram: key hợp lệ`, `gemini: key hợp lệ` |
| Người dùng im lặng lâu | Bot chờ, không tự bịa lời | ✅ Đã kiểm tra trong các phiên chạy trực tiếp, bot giữ im lặng chờ đến khi có tiếng nói |

## 6. Reproducibility

- Python `3.12.10` · `pipecat-ai` `1.18.0` · Windows 11.
- Cài đặt: `python -m pip install -e ".[dev]"`
- Kiểm tra offline & unit test: `ruff check .`, `pytest -q` (59 passed), `voice-agent eval` (100%, 20/20).
- Kiểm tra online & chạy agent: `voice-agent check --online` → `voice-agent run` → mở `http://localhost:7860/client`.
- Đo latency tự động sau khi nói: `voice-agent latency logs/transcript-*.jsonl`.
