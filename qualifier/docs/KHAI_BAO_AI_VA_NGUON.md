# Kiểm kê AI và nguồn mã

Bản nháp nội bộ ngày 18/12/2026. Đội cần xác nhận trước khi dùng làm bản khai chính thức.

## Quy định cần đối chiếu

- Điều 9.1 yêu cầu tạo kho mới sau khi công bố đề chung kết và cấp quyền đọc cho BTC. Commit thường xuyên trong thời gian thi.
- Điều 9.2 cho phép dùng mã do đội viết sẵn khi mã đã công khai trước ngày khai mạc và được khai báo đầy đủ. Phần mã có sẵn không được tính điểm sáng tạo, kỹ thuật.
- Điều 10 yêu cầu khai báo trung thực công cụ AI, phạm vi và mục đích sử dụng. Đội chịu trách nhiệm kiểm tra và giải thích được kết quả.
- Điều 22 yêu cầu khai báo mã có sẵn, mã nguồn mở và giấy phép tương ứng. Đối chiếu văn bản thể lệ và mẫu khai do BTC công bố trước khi nộp.

## Nguồn

- Mã nền được lấy từ https://github.com/anhduong77/Garment-Pattern-Nesting tại commit 988c8b5. Xác nhận với chủ kho quyền sở hữu, giấy phép và thời điểm công khai. Chưa thấy LICENSE trong bản làm việc.
- Các chỉnh sửa, tài liệu và công cụ trong nhánh tích hợp hiện tại cũng có trước cuộc thi. Nếu dùng ở chung kết, cần xác định phạm vi, quyền sử dụng và điều kiện công khai của toàn bộ phần này. Kho tích hợp hiện là kho riêng, chưa đáp ứng điều kiện công khai.
- Dữ liệu lấy từ https://github.com/miqua2308/ITHackathon. Cần xác nhận nguồn chính thức, commit đã dùng và quyền phân phối dữ liệu mẫu trong examples/ trước khi công khai.
- Mã dùng lại cần được ghi nguồn và giấy phép. Các thư viện trong requirements.txt gồm numpy, scipy, shapely, matplotlib, ipykernel và notebook. Kiểm tra giấy phép đúng phiên bản và các phụ thuộc khi phát hành.

### Thông tin giấy phép từ môi trường chạy

Nguồn kiểm tra ngày 18/12/2026 là metadata của bản phân phối đã cài trong môi trường Linux. Đây là thông tin khai báo của gói, cần đối chiếu thêm các tệp giấy phép và phụ thuộc đóng gói khi phát hành.

| Gói | Phiên bản | Trường metadata |
|---|---|---|
| numpy | 2.5.5 | License-Expression: BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| scipy | 1.18.1 | License: văn bản BSD; classifier BSD License |
| shapely | 2.2.0 | License-Expression: BSD-3-Clause |
| matplotlib | 3.11.2 | License: License agreement for matplotlib; classifier Python Software Foundation License |
| ipykernel | 7.4.0 | License-Expression: BSD-3-Clause |
| notebook | 7.7.0 | License-Expression: BSD-3-Clause |

Các gói có thể kèm thư viện nền và thành phần bên thứ ba với điều khoản riêng. Chưa kiểm kê đầy đủ các thành phần này.

## Công cụ AI đã dùng

- Codex hỗ trợ điều phối, rà soát mã, chạy kiểm thử, so sánh bằng chứng và cập nhật tài liệu.
- Claude Code, mô hình Sonnet, hỗ trợ triển khai sửa lỗi, kiểm thử, tài liệu và công cụ tổng hợp, phát lại bằng chứng.
- Kết quả kiểm thử hiện tại được ghi tại evidence/. Thành viên cần đọc, hiểu và xác nhận phần mã chịu trách nhiệm. Chưa ghi nhận xác nhận rà soát của từng thành viên.

## Trước khi khai báo

- [ ] Xác nhận tác giả, quyền sử dụng và giấy phép của mã gốc cùng mã tích hợp.
- [ ] Xác nhận dữ liệu và quyền phân phối mẫu.
- [ ] Thống nhất phạm vi mã có sẵn, công cụ AI và mục đích sử dụng với cả đội.
- [ ] Công khai phần mã được phép dùng đúng hạn theo Điều 9.2 và lưu bằng chứng thời điểm.
- [ ] Nếu vào chung kết, tạo kho mới sau khi công bố đề, cấp quyền đọc BTC và ghi rõ phần dùng lại.
- [ ] Điền biểu mẫu khai báo chính thức theo hướng dẫn của BTC.
