# IT Hackathon 2026 — kế hoạch điều phối

Cập nhật: 06/12/2026 (giờ Việt Nam). Trạng thái: **đang xác minh yêu cầu; chưa gán vai trò, chưa viết solver dự thi**. Repository này dùng riêng để nghiên cứu và điều phối, không phải repository nộp chung kết.

## Mục tiêu đội

Đăng ký hợp lệ, hoàn thiện proposal đúng mẫu, chuẩn bị một cách giải có thể tạo bố trí hợp lệ trong giới hạn thời gian, rồi trình bày được kết quả và phần việc do đội tự thực hiện. Ưu tiên theo thứ tự: **đúng thể lệ → luôn có lời giải hợp lệ → tăng số bộ → benchmark ổn định → demo và thuyết trình**.

## Tài liệu và nguồn

- [Bài đăng BTC](https://www.facebook.com/share/p/18aCRK7y5W/)
- [Thư mục hồ sơ chính thức](https://drive.google.com/drive/folders/1qbiFZDVQR2JTLp1Ldg--HhynToMFABuj)
- [Mẫu hồ sơ/proposal](https://docs.google.com/document/d/1MsSBKgikpohKFWonOSFVT1WQr196bjm5/edit)
- [Đề thi chính thức](https://docs.google.com/document/d/1njmnKPSuhtUYkZwaulVTtCOkXdtalkSG/edit), ban hành 02/12/2026
- [Thể lệ chính thức](https://docs.google.com/document/d/1jIezSsPTNhp5ivj2uzhcDu2BRN-9w39J/edit)
- [Dataset công khai](https://github.com/miqua2308/ITHackathon)
- [Website chính thức: mẫu, hướng dẫn, visualizer/checker](https://it-hackathon-2026.vercel.app/)
- [Kho điều phối riêng tư](https://github.com/zarwijr/it-hackathon-2026-planning)

Đã mở website và đọc 7 slide hướng dẫn: đọc JSON, tọa độ và ô đặt mảnh, xoay không lật, biên vải, khe 1 mm, JSON đầu ra. Giao diện có 5 mẫu, vùng vải và bộ đếm vi phạm. **Chưa gửi bài thử**, chưa xác minh mã checker hoặc backend leaderboard.

## Yêu cầu đã xác minh

### Đội và đăng ký

- Người dự thi phải là sinh viên hệ chính quy của trường đại học/cao đẳng tại Việt Nam khi đăng ký; cần thẻ sinh viên hoặc xác nhận còn hiệu lực.
- Mỗi đội có 3–5 người; hiện nhóm Zalo có 5 thành viên, đúng mức tối đa. Mỗi người chỉ ở một đội.
- Đăng ký trực tuyến theo thông báo trên fanpage; thời gian ghi trong thể lệ là 03–20/12/2026. Chưa có giờ đóng đăng ký được xác nhận.
- Hồ sơ cần tên đội, tên trưởng nhóm, thông tin sinh viên theo Điều 7 và proposal.
- Proposal mẫu yêu cầu: tổng quan nghiên cứu (B1), ý tưởng/tính cấp thiết/tính mới (B2), kết quả sơ khởi nếu có (B3, tùy chọn), tài liệu đã trích dẫn (B4), mục tiêu và nội dung/phương pháp nghiên cứu (B5), sản phẩm dự kiến (B6).
- Mẫu S1 có trường ngày sinh, giới tính, CCCD, thông tin ngân hàng và địa chỉ; Điều 7 chỉ nêu thông tin sinh viên/liên hệ, còn Điều 18 nói định danh và tài khoản ngân hàng chỉ thu của người đạt giải để chi trả/thuế. **Không thu thập hoặc đưa trường nhạy cảm vào GitHub/Zalo; hỏi BTC trường nào thật sự bắt buộc trước khi nộp.**

### Bài toán

- Tối đa hóa số bộ rập hoàn chỉnh giống nhau trên vải 6000×1500 mm; mỗi bộ phải đủ mọi loại và đúng số lượng.
- Mảnh là đa giác đơn (có thể lõm, không lỗ) hoặc hình tròn; tối đa 30 loại và 40 mảnh/bộ; đa giác 3–256 đỉnh.
- Xoay tự do từ 0° đến dưới 360°, không lật; hình đối xứng gương là loại riêng.
- Mỗi cặp mảnh, kể cả trong cùng bộ, cách nhau tối thiểu 1 mm. Mảnh được chạm mép vải nhưng phải nằm trọn trong khung.
- Output JSON có set_id, piece_id; đa giác xuất vertices cùng thứ tự, hình tròn xuất center. Checker xác nhận hình đầu ra là bản xoay + tịnh tiến của input, epsilon 1e-6 mm.
- Một lỗi làm lời giải của test đó không hợp lệ: n=0 và WA=L×W. Output rỗng hợp lệ nếu không xếp được bộ nào.
- Mỗi test tối đa 2 phút. Không truy cập mạng khi chạy, không hardcode lời giải theo tên/hash/kích thước test. Có thể dùng bitmap/lưới để tìm ứng viên nhưng kết quả chính thức được kiểm tra trên hình học vector gốc; cần xác minh chính xác bằng vector trước khi xuất.
- Mục tiêu WA = L×W − n×A_bộ; trong một test, tăng thêm một bộ luôn giảm WA một lượng A_bộ. Không nhầm cận trên diện tích với nghiệm tối ưu.

## Quy định và hồ sơ chung kết

- Thể lệ Điều 9 nói mọi dòng mã sản phẩm phải viết trong 24 giờ; đội tạo repository mới sau công bố đề, cấp quyền đọc BTC và commit thường xuyên (khuyến nghị 2 giờ/lần). Điều 9.2 lại cho phép mã do đội viết trước nếu đã công khai trước khai mạc và khai báo, nhưng phần đó không được tính điểm sáng tạo/kỹ thuật. **Chưa có xác nhận cách áp dụng hai câu này; không chuyển code viết sẵn vào sản phẩm dự thi trước khi hỏi BTC.**
- AI được phép nếu khai báo đúng công cụ/phạm vi/mục đích; thành viên phải hiểu và giải thích được kết quả. Không gửi dữ liệu cá nhân của người khác hoặc thông tin bí mật của nhà tài trợ lên AI bên ngoài nếu chưa được phép.
- Hồ sơ nộp: link repo + README cài/chạy, slide tối đa 12 trang, video demo tối đa 3 phút; thuyết trình tối đa 5 phút và Q&A tối đa 3 phút. Commit sau mốc hết giờ không được tính.
- Lịch đề ghi: khai mạc 08:00 26/12; bắt đầu code 09:00; kết thúc 11:00 27/12; nộp trước 11:15; pitch 13:00; trao giải 14:30. Khoảng 09:00→11:00 hôm sau là 26 giờ dù nhiều điều khoản nói 24 giờ. Cần BTC xác nhận mốc khóa code, tag chính thức và hạn nộp.
- Chấm thi có hai cơ chế chưa được nối với nhau: đề mô tả leaderboard theo tổng WA và thời gian; Điều 15–16 của thể lệ chấm 100 điểm (sáng tạo 20, kỹ thuật & AI 25, khả thi 20, sản phẩm/demo 15, trình bày 10, AI có trách nhiệm/tuân thủ 10). Cần hỏi cơ chế nào xác định thứ hạng/giải, hay áp dụng cả hai theo công thức nào.
- Điều 6 ghi tối đa 10 đội chung kết; bảng lịch Điều 8 ghi sơ loại chọn tối đa [30] đội. Có thể là hai vòng khác nhau nhưng lịch không giải thích bước chọn từ 30 xuống 10; cần hỏi.
- Đề nói 1000 file train, mỗi bộ 8–40 mảnh, đa giác 52–75 đỉnh. README dataset ghi 9–40 mảnh và 4–96 đỉnh; file mẫu cũng có đa giác 4–5 đỉnh. Tập train không thay thế các giới hạn tổng quát của đề.
- Website đã kiểm tra giao diện nhưng chưa kiểm tra leaderboard/backend hoặc runtime thực tế. Cần hướng dẫn môi trường, ngôn ngữ/chương trình vào-ra, memory/runtime và cách đo 2 phút/test.

## Backlog chưa gán người

| ID | Việc | Deliverable/tiêu chí hoàn tất |
|---|---|---|
| #1 | Hồ sơ đội và proposal | Tên đội/đề tài; hồ sơ thành viên tối thiểu; proposal đủ B1, B2, B4, B5, B6; B3 nếu có; mọi nguồn được trích dẫn; điểm bất nhất về dữ liệu cá nhân được hỏi BTC. |
| #2 | Nghiên cứu thuật toán và benchmark | Bảng so sánh hướng baseline/heuristic, giả định và rủi ro; kế hoạch tập dev/holdout, seed, chỉ số WA/số bộ/thời gian/tính hợp lệ. Nghiên cứu trước; chờ làm rõ quy tắc code trước khi tạo solver. |
| #3 | Chuẩn bị chung kết và demo | Checklist repo mới, commit/tag, khai báo AI/thư viện, README, slide, video, demo và thuyết trình; xác nhận runtime và giờ khóa. |
| #4 | Đầu vào, hình học, checker | Bảng schema JSON; quy tắc rigid transform, biên, khoảng cách, set đủ mảnh, epsilon; ca biên và quy trình kiểm tra vector trước xuất. |
| #5 | Làm rõ với BTC | Câu trả lời có nguồn/ngày về giờ thi, chấm WA so với thang 100, 10 so với [30] đội, mã chuẩn bị trước, hồ sơ/CCCD-ngân hàng, sai khác dataset, môi trường checker. |

## Chia vai sau khi nhóm phản hồi

Chưa gán người. Sau khi nhận nguyện vọng và thời gian của cả 5 thành viên, phân một người chính và một người phối hợp cho từng mảng: (a) hồ sơ/proposal; (b) hình học/validator; (c) thuật toán xếp; (d) dữ liệu/benchmark; (e) tích hợp, tuân thủ AI, demo/trình bày. Một người có thể kiêm nhiệm nếu nhóm đồng thuận.

## Nguyên tắc

- Chỉ đưa kết luận đã đọc từ đề/thể lệ/website vào mục “đã xác minh”; giữ riêng suy luận AI và câu hỏi chờ BTC.
- Không đưa CCCD, tài khoản ngân hàng, ngày sinh, địa chỉ hoặc dữ liệu riêng của thành viên vào repository.
- Chưa gán vai trò hoặc công khai code; thảo luận hướng nghiên cứu và hoàn thiện proposal trước.
- Không dùng repository điều phối làm repository nộp bài.
