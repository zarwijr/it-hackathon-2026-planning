# Kế hoạch thuyết trình và nộp bài

Tiêu đề: **Tối ưu hóa xếp bộ rập 2D cho ngành may với ràng buộc khoảng cách cắt** · Tên đội: *(chờ xác nhận)*

## 1. Mốc thời gian (theo thể lệ, Điều 7–12; đối chiếu lại bản gốc)

Thể lệ: <https://docs.google.com/document/d/1jIezSsPTNhp5ivj2uzhcDu2BRN-9w39J/edit>

| Ngày | Việc |
|---|---|
| **20/12/2026 23:59 (giờ VN)** | Hạn đăng ký online kèm đề xuất (proposal) |
| 21/12 | Chọn top 10; công bố ngày 22/12 |
| 26–27/12 (dự kiến) | Chung kết; **tạo repo mới khi có thông báo** |

Quy tắc cần tuân thủ:
- Mã công khai có trước phải **khai báo**; phần sáng tạo/kỹ thuật làm trong cuộc thi phải tách rõ khỏi phần khai báo (hai repo tham chiếu ở `DE_TAI.md`).
- **Khai báo AI:** Claude Code (cài đặt), Codex (điều phối, review, test).
- Slide **tối đa 12**; video demo **tối đa 3 phút**; pitch **5 phút** + **3 phút** hỏi đáp.

## 2. Kịch bản pitch 5 phút (cố định giờ)

| Giờ | Slide | Nội dung | Người |
|---|---|---|---|
| 0:00–0:30 | 1–2 | Móc: một khổ vải 6000×1500 mm, mỗi mm² thừa là tiền. Bài toán: xếp mảnh rập, cách nhau ≥ 1 mm, không lật | P1 |
| 0:30–1:15 | 3 | Luật chấm: 120 s/case, sai hoặc quá giờ = `WA = L·W`, hòa < 0,01 mm² thì xét thời gian. Hệ quả: **hợp lệ trước, đẹp sau** | P1 |
| 1:15–2:30 | 4–6 | Ý tưởng mẫu lặp (dải cuộn + tịnh tiến), nở 0,5005 mm bảo đảm 1 mm, FFT tìm chỗ, lấp đuôi bằng BLF; trích Burke et al. 2006 | P1 |
| 2:30–3:30 | 7–8 | **Demo** `demo.html`: `set_000003` (n = 15) – bấm chọn từng bộ, chỉ thanh tỉ lệ, đọc n/WA/hiệu suất ngay trên trang | P2 |
| 3:30–4:15 | 9–10 | Bằng chứng: 100 case, hiệu suất TB 71,99 %, 35,39 s TB; nói rõ cái nào đã kiểm độc lập | P5 |
| 4:15–4:45 | 11 | Hạn chế + rollback + việc tiếp theo (local search) | P3 |
| 4:45–5:00 | 12 | Khai báo mã công khai + AI; chốt một câu | P1 |

Nguyên tắc nói: chỉ đọc số có trong `THU_NGHIEM.md`; số chưa kiểm thì nói "chưa kiểm".

## 3. Video demo ≤ 3 phút

1. 0:00–0:20 Giới thiệu bài toán (một câu + ảnh khổ vải).
2. 0:20–1:10 Chạy `python run.py solve` trên một input, cho thấy log và thời gian.
3. 1:10–1:50 `python run.py check` báo hợp lệ.
4. 1:50–2:40 Mở `demo.html`, chọn một bộ, đọc n/WA/hiệu suất; thử nạp input+output cục bộ.
5. 2:40–3:00 Kết quả benchmark và hạn chế.

Quay sẵn bản dự phòng; không phụ thuộc mạng.

## 4. Hỏi đáp 3 phút – câu dễ gặp

| Câu hỏi | Trả lời trung thực |
|---|---|
| Có chắc hợp lệ không? | Validator chính xác theo đề; chỉ `set_000003` được ghép với input gốc để validate độc lập, 100 dòng CSV mới kiểm số học |
| Khác bài báo Burke ở đâu? | Dùng BLF làm tham chiếu; solver là mẫu lặp + FFT, không phải cài lại bài báo |
| Tối ưu tới đâu? | Heuristic, chưa có cận chặt; có cận trên theo diện tích |
| Mã có sẵn là gì? | Hai repo tham chiếu đã khai báo; phần mới làm trong cuộc thi ghi ở repo chung kết |
| AI làm gì? | Claude Code cài đặt, Codex điều phối/review/test; đội chịu trách nhiệm kết quả |

## 5. Kế hoạch tập (hôm nay 18/12 → chung kết)

| Ngày | Việc | Kết quả cần có |
|---|---|---|
| 18–19/12 | P1 + P4 hoàn thiện proposal từ `DE_TAI.md`; P5 validate lại 100 output | Hồ sơ đăng ký, log |
| 20/12 | Nộp đăng ký **trước 20:00** (đệm 4 giờ) | Biên nhận |
| 21–22/12 | Dựng 12 slide, quay video 3 phút | Slide v1, video v1 |
| 23/12 | Tập lần 1 bấm giờ, mỗi người một đoạn | Danh sách chỗ vượt giờ |
| 24/12 | Tập lần 2 có người đóng vai giám khảo hỏi 3 phút | Bộ câu hỏi bổ sung |
| 25/12 | Chạy thử toàn bộ trên máy sẽ dùng, tắt mạng; P3 kiểm tra rollback | Checklist xanh |
| 26–27/12 | Tạo repo mới ngay khi có thông báo; nộp đúng yêu cầu | Repo + khai báo |

Checklist ngày thi: demo.html mở offline được, dữ liệu mẫu và lệnh `run.py check` chạy được, bản video dự phòng, slide ≤ 12, khai báo AI và mã công khai, không có thông tin cá nhân trong log/slide.
