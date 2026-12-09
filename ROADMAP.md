# IT Hackathon 2026 — lộ trình hai vòng

Cập nhật 08/12/2026. Tất cả mốc nội bộ dùng giờ Việt Nam (UTC+7). Huy (R1) điều phối và chốt bản nộp. Các đầu mối và khung giờ dưới đây là phương án để nhóm xác nhận. Tiến độ thực tế, lịch của từng người và các quyết định kỹ thuật được cập nhật trên GitHub Issues.

## Đích bàn giao

- **18/12, 18:00 — vòng loại sẵn sàng nộp.** Có chương trình chạy lại được từ bản checkout sạch, đọc JSON và sinh bố trí hợp lệ có ít nhất một bộ trên ca biết chắc xếp được. Có kết quả kiểm tra, README, minh họa và S1 cùng mô tả một phiên bản. **19/12, 18:00 — mục tiêu nộp nội bộ.** Hạn đăng ký ghi ở Điều 8 là **20/12, 23:59**. Huy cần đối chiếu form chính thức để biết sản phẩm đi qua form hay kênh riêng và định dạng/link cần nộp.
- **24/12, 20:00 — sẵn sàng vào chung kết nếu được chọn.** Lưu chính xác bản vòng loại đã nộp, cách tái lập, danh mục thư viện/giấy phép, nhật ký AI và sơ đồ chỗ có thể mở rộng. Chuẩn bị runbook, phân ca, khung slide/video và bản demo vòng loại. Nếu BTC công bố yêu cầu thêm trước ngày thi, dùng thông tin đó để lập danh sách nghiệm thu.
- **T_end−2 giờ — bản chung kết sẵn sàng nộp.** Trình bày rõ điểm xuất phát của vòng loại, yêu cầu mới của BTC, thay đổi đã làm trong vòng thi và số liệu đo lại. T_end là giờ khóa chính thức do BTC công bố.

Bản đề, thể lệ và S1 trong [thư mục cuộc thi](https://drive.google.com/drive/folders/1qbiFZDVQR2JTLp1Ldg--HhynToMFABuj) cập nhật tối 07/12. Bài xếp rập là **đề vòng loại**. BTC chọn tối đa **10 đội** vào chung kết. Điều 9.1 yêu cầu chung kết kế thừa sản phẩm vòng loại và phát triển thêm. Điều 9.2 vẫn quy định riêng về công khai và khai báo mã của đội viết trước. Có cơ sở để bắt đầu bản vòng loại ngay. Cách chuyển mã, quyền truy cập, mốc nào được tính điểm và phạm vi dùng công cụ tự viết ở chung kết cần BTC hướng dẫn. Giữ lịch sử phát triển và bản nộp vòng loại để đối chiếu. [Thể lệ](https://docs.google.com/document/d/1jIezSsPTNhp5ivj2uzhcDu2BRN-9w39J/edit) · [Đề vòng loại](https://docs.google.com/document/d/1njmnKPSuhtUYkZwaulVTtCOkXdtalkSG/edit) · [Mẫu S1](https://docs.google.com/document/d/1MsSBKgikpohKFWonOSFVT1WQr196bjm5/edit)

## Cách giải ưu tiên

| Thứ tự | Cách làm | Điều kiện để đi tiếp |
|---|---|---|
| 1. Có bản chạy từ đầu đến cuối | Dùng hộp bao có khoảng đệm an toàn để đặt mảnh theo hàng/cột. Thử một nhóm góc đơn giản. Đặt đủ từng bộ, hủy bộ đang đặt nếu thiếu mảnh, lưu bố trí tốt nhất đã qua kiểm tra. | Ca đơn giản biết có nghiệm cho ít nhất một bộ. JSON xuất ra đọc lại được. Kiểm cả đa giác và tròn. Danh sách rỗng chỉ dùng làm phương án trả kết quả khi chưa tìm được bộ hợp lệ. |
| 2. Cải thiện vừa đủ | Xếp tham lam với nhiều thứ tự mảnh và góc ứng viên. Dùng hộp bao để lọc nhanh, rồi kiểm hình gốc trước khi đặt. Có thể thêm vị trí ứng viên gần biên hoặc sát mảnh đã đặt. | So cùng bộ test, điều kiện máy, ngân sách thời gian và seed đã ghi. Chỉ chọn bản mới khi không tăng lỗi hoặc timeout và cải thiện được diện tích thừa hoặc thời gian theo thứ tự ưu tiên trong đề. Giữ bản cũ để quay lại. |
| 3. Nâng cấp khi có bằng chứng | Cân nhắc No-Fit Polygon, kỹ thuật tìm theo lưới hoặc local search nếu số liệu cho thấy cách đặt vị trí là nút thắt và còn đủ thời gian. Kiểm cuối trên hình học vector, kể cả khi dùng lưới để tìm ứng viên. | Giữ ở mức thử nghiệm nếu chưa qua cùng bộ ca và chưa tái lập được. Dừng cải tiến theo giờ khóa nội bộ. |

Bennell và Oliveira giải thích các mô hình hình học gồm raster, tính trực tiếp và No-Fit Polygon. Burke và cộng sự cho thấy Bottom-Left-Fill có thể tận dụng khoảng trống trong một bài toán xếp hình bất quy tắc. Umetani và Murakami nghiên cứu tìm kiếm trên raster với các góc ứng viên, nhưng thử nghiệm dùng bài toán và ngân sách thời gian khác. Đây là nguồn chọn phương pháp để thử. Chưa có benchmark của đội để xếp hạng các phương pháp. [Bennell & Oliveira](https://cs-gent.cs.kuleuven.be/vakgroepcw/sites/cs-gent.cs.kuleuven.be/files/nesting_problems_tutorialEJOR-184-2008.pdf) · [Burke và cộng sự](https://www.graham-kendall.com/papers/bhkw2006.pdf) · [Umetani & Murakami](https://arxiv.org/abs/2104.04525)

## Lịch vòng loại

| Mốc nội bộ | Đầu mối | Bàn giao và cách kiểm |
|---|---|---|
| **08/12, 20:00** | Huy, Huyền, Trúc, Trinh | Chốt phạm vi bản vòng loại và nơi giữ mã riêng của nhóm. Huy rà form và lập khung S1. Mỗi người xác nhận đầu ra và giờ bàn giao. |
| **09/12, 20:00** | Huyền + Trúc + Trinh | Chốt schema v0, ví dụ input/output, quy ước tọa độ và lỗi. Trúc mô tả baseline, Trinh ráp đường đi đọc/ghi JSON và lệnh chạy mẫu. |
| **10/12, 20:00** | Huyền + Trúc + Trinh; Dương bắt đầu buổi tối | Mục tiêu ghép lần đầu input → đặt mảnh → kiểm → xuất JSON. Dương xem dữ liệu công khai và chốt cách lấy ca mẫu. Từ **20:30–22:00** có Q&A BTC; mỗi người tự xác nhận tham gia và điều chỉnh giờ bàn giao nếu vướng. |
| **12/12, 18:00** | Trinh tích hợp, Huyền kiểm, Trúc sửa | **Bản mốc 1** có ít nhất một bộ hợp lệ trên ca dễ, luồng đầu cuối chạy được và có log kèm phiên bản. Dương cùng Huyền bổ sung ca khó. Nếu chưa đạt, dồn lực sửa lỗi luồng chính và hoãn tối ưu. |
| **13/12, 20:00** | Dương + Huyền + Trúc; Huy ghép S1 | Khóa bộ ca phát triển và bộ ca đối chứng. Chạy baseline, ghi validity, số bộ, WA và thời gian. Proposal v0 ghi kết quả có bằng chứng. Mẫu 100 file chỉ mở rộng khi việc đó giúp quyết định; thống kê đủ 1.000 file là phần bổ sung. |
| **14–15/12, 20:00** | Trúc cải thiện; Dương đo; Huyền review | Thử biến thể có một thay đổi chính mỗi lần. **15/12** chọn phiên bản theo số liệu, giữ fallback và khóa tính năng. Huy cập nhật S1 theo phiên bản được chọn. |
| **16–17/12, 20:00** | Trinh phát hành; một thành viên khác chạy lại | Từ checkout sạch, dùng README để cài/chạy và tái lập ca demo. So mã, ảnh minh họa, log và S1. Chuẩn bị link hoặc gói đúng form. |
| **18/12, 18:00** | Huy + cả nhóm | Duyệt một phiên bản vòng loại. Lưu commit/tag, cách chạy và bằng chứng. Nếu biến thể còn lỗi thì dùng baseline đã qua kiểm. |
| **19/12, 18:00** | Huy nộp; Trinh kiểm | Nộp theo kênh BTC và lưu biên nhận. Giữ ngày 20/12 để xử lý lỗi hình thức hoặc đường dẫn nếu phát sinh. |

### Chủ sở hữu đầu ra

- **Huy (R1)** giữ lịch, xác minh form, tổng hợp phần B1–B6, duyệt bản phát hành và lưu biên nhận. Các chủ mảng tự cung cấp nội dung và nguồn phần của mình.
- **Huyền (R2)** sở hữu schema, kiểm tra hình học và ca biên. Kiểm số mảnh từng bộ, xoay/tịnh tiến, thứ tự đỉnh, biên vải và khe giữa mọi cặp. Có ca lồi, lõm, tròn, lật, giao nhau, khe dưới/đúng/trên 1 mm, chạm biên và thiếu/dư mảnh.
- **Trúc (R3)** sở hữu baseline và một luồng cải tiến. Huyền review giao diện và tính hợp lệ. Dương đo độc lập. Khi hết thời gian tìm kiếm, trả về bố trí hoàn chỉnh tốt nhất đã kiểm.
- **Dương (R4)** sở hữu bộ ca, số liệu và cách tái lập. Bắt đầu sau 09/12 theo lịch bạn đã báo. Đo validity, số bộ, WA, thời gian toàn bộ lần chạy, timeout, seed, commit, máy và phiên bản dữ liệu. Một phần dữ liệu giữ riêng để so sau khi đã chọn biến thể. Mốc bàn giao ưu tiên bộ ca đại diện và bằng chứng quyết định, số lượng file mở rộng theo nhu cầu.
- **Trinh (R5)** sở hữu tích hợp, lệnh chạy, README, kiểm checkout sạch và demo. Mỗi chủ mảng góp log/hình và giải thích phần mình. R2 hoặc một thành viên kỹ thuật khác kiểm bản phát hành.

Khối lượng đi theo rủi ro và phụ thuộc. Nếu một việc chặn bản chạy, Huy điều người hỗ trợ cặp vào đó. Bớt cải tiến thuật toán hoặc số lượt đo mở rộng trước khi rút thời gian kiểm tính hợp lệ và nộp. Cần xác nhận riêng ca làm 21–25/12 vì các lịch đã báo tập trung vào trước 20/12 và ngày thi.

### Mốc nghiệm thu kỹ thuật

1. Luồng chạy từ file JSON đến file kết quả bằng lệnh trong README. Có một ca chắc chắn xếp được để phát hiện chương trình chỉ trả rỗng, một ca không xếp được và ca kiểm tra bộ dở dang.
2. Đọc lại JSON đã ghi ra và kiểm trên hình gốc. Đa giác đúng số/thứ tự đỉnh, tròn dùng tâm, mỗi set đủ mảnh, mọi mảnh nằm trong vải, khe tối thiểu theo đề. Dùng khoảng đệm đối với sai số số học. Nếu checker BTC truy cập được và cho phép chạy, đối chiếu trực tiếp trên ca đại diện và lưu kết quả.
3. So baseline với phương án mới trên cùng ca. Mỗi test invalid hoặc quá giờ chịu WA bằng diện tích toàn tấm theo đề. Báo tổng WA, số ca sai/quá giờ và thời gian. Chừa đủ thời gian cho kiểm tra cuối và ghi kết quả trong ngân sách 120 giây; ngân sách tìm kiếm nội bộ chốt sau khi đo môi trường.
4. Một thành viên ngoài người viết tái lập bản phát hành. Hình minh họa và số liệu lấy từ đúng phiên bản nộp. Mạch trình bày: ràng buộc xếp rập → cách giữ nghiệm hợp lệ → cải tiến nào được giữ → bằng chứng → giới hạn.

## Lộ trình chung kết khi được chọn

- **22/12** kiểm kết quả và hướng dẫn. Huy xác nhận cách kế thừa mã, quy trình repo/tag, yêu cầu phát triển thêm, cách chấm và giờ chính thức. **23–24/12** tái lập bản vòng loại và diễn tập bàn giao. **25/12, 18:00** là mốc dự phòng để diễn tập pitch 5 phút, Q&A 3 phút và kiểm thiết bị.
- **T0 đến T0+1 giờ** mở repo theo hướng dẫn BTC, tái lập phiên bản được phép kế thừa và chốt tiêu chí cho phần mới. **T0+5 giờ** có bản đầu tiên chạy từ đầu đến cuối đáp ứng lõi yêu cầu mới. **T0+12 giờ** so trước/sau trên cùng bộ ca, giữ phương án ổn định. R1 theo dõi lịch, R2 kiểm đúng, R3 phát triển, R4 đo, R5 tích hợp. Phân ca và bàn giao để duy trì tối thiểu một thành viên ở khu vực thi theo thể lệ.
- **T_end−4 giờ** khóa tính năng. **T_end−2 giờ** có gói sẵn sàng nộp: repo và quyền đọc, README, tag theo hướng dẫn, slide tối đa 12 trang, video tối đa 3 phút, khai báo AI và thư viện. **T_end−1 giờ** kiểm lại quyền truy cập, lệnh chạy, số liệu và form. Lên ngân sách theo 24 giờ cơ sở. Điều 8 ghi lịch dự kiến 09:00 ngày 26/12 đến 11:00 ngày 27/12, nộp trước 11:15. Điều 9.6 giao BTC công bố giờ cộng thêm. Dùng giờ chính thức khi được thông báo.

## BTC đã phản hồi — Q&A 10/12

Ngày 08/12 lúc 10:14 (giờ Việt Nam), BTC trả lời email của Huy và mời nhóm tham dự buổi giải mã đề/Q&A. Buổi họp online qua Google Meet, **20:30–22:00 ngày 10/12/2026**. [Email BTC](https://mail.google.com/mail/u/?authuser=huyle03pk%40gmail.com#all/1a253a5773ccdc23) · [Thông báo](https://www.facebook.com/share/p/1FrvdsLDnr/) · [Form đăng ký và gửi câu hỏi](https://forms.gle/LnkmeRrSVPiXo1fC9).

Email chuyển các câu hỏi sang buổi Q&A, chưa giải đáp từng vấn đề. Chưa có xác nhận Huy đăng ký hoặc tham dự. Form yêu cầu họ tên, MSSV, trường, điện thoại, email và câu hỏi. Huyền đã gửi thông báo Q&A trong nhóm Zalo ngày 08/12; ngày 09/12 đã cập nhật nhóm về phản hồi và hỏi ai tham dự được.

Câu hỏi ưu tiên chuẩn bị trước Q&A:
1. Nộp sản phẩm vòng loại bằng kênh nào, định dạng gì, có hạn riêng ngoài hạn đăng ký 20/12 23:59 không?
2. Cụ thể cách mang sản phẩm vòng loại vào repository chung kết, phạm vi được khai báo mã cũ, và phần phát triển thêm được đánh giá như thế nào theo Điều 9.1–9.2?
3. Môi trường chấm, ngôn ngữ, cách chạy, bộ nhớ và cách đo giới hạn 2 phút; checker chính thức và dữ liệu ẩn.
4. Quan hệ giữa kết quả WA/runtime và thang điểm BGK; giờ khóa code/tag và giờ nộp chính thức.
5. Trường ngày sinh, giới tính, địa chỉ trong S1 có bắt buộc không và xem thông báo dữ liệu ở đâu?
6. Đối tượng: bài đăng mở form và form Q&A có chỗ ghi TP.HCM, còn Điều 5 và một số chỗ trên bài đăng ghi toàn quốc. BTC xác nhận điều kiện áp dụng cho đội liên trường nếu có thành viên ngoài TP.HCM.

Trang mở đăng ký đội dẫn tới [form đăng ký cuộc thi](https://bit.ly/DKITHackathon2026). Form yêu cầu đăng nhập Google trong trình duyệt hiện tại, vì vậy chưa xem được các trường bên trong và chưa xác nhận cách nộp sản phẩm. Đây là form cuộc thi riêng với form Q&A.

## Các câu hỏi còn mở

BTC đã trả lời ngày 08/12 và chuyển câu hỏi tới buổi Q&A ngày 10/12. Tài liệu mới đã ghi giờ đóng đăng ký, tối đa 10 suất và cơ chế 24+ giờ. Cần chốt trên form/thông báo hoặc với BTC: định dạng và kênh nộp sản phẩm vòng loại, cách đưa bản vòng loại sang repo chung kết và khai báo theo Điều 9, yêu cầu phát triển thêm, mốc khóa/nộp chính thức, môi trường chạy, cách tính giải từ bảng WA và rubric 100 điểm, trường bổ sung trong S1 và các chi tiết dataset/test. [Issue #5](https://github.com/zarwijr/it-hackathon-2026-planning/issues/5)
