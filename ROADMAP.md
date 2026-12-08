# IT Hackathon 2026 — roadmap toàn đội

Cập nhật: 07/12/2026, giờ Việt Nam (UTC+7). Đây là kế hoạch điều phối bản 0.1 để nhóm rà soát. Huy là R1 và chịu trách nhiệm điều phối; Codex hỗ trợ phần nghiên cứu, kế hoạch, ghi quyết định và cập nhật backlog theo yêu cầu của Huy. R2–R5 đang ghép theo nguyện vọng đã gửi, chưa coi là phân công cuối cùng cho tới khi thành viên xác nhận. Lịch của Dương và giờ đóng form chưa rõ.

## Kế hoạch bắt đầu 08/12 — bản đề xuất cập nhật

Kế hoạch này thay thế các mốc R4 cũ bên dưới khi có mâu thuẫn; mọi giờ theo Việt Nam và cần thành viên xác nhận. BTC chưa trả lời. Mục tiêu trước thi là hoàn tất hồ sơ, thiết kế, quy trình và diễn tập; sản phẩm dự thi phải theo thể lệ và hướng dẫn BTC.

| Hạn đề xuất | Người | Đầu ra |
|---|---|---|
| 08/12 20:00 | Huy + cả nhóm | Chốt phương thức làm việc, xác nhận vai trò/lịch; Huy lập khung proposal và danh mục câu hỏi BTC. |
| 09/12 20:00 | Huyền; Trúc góp ý | Schema input/output và checklist ràng buộc, ma trận ca biên v0; Trúc nghiên cứu baseline song song. |
| 10/12 20:00 | Trúc; Huyền review nếu đồng ý | Pseudocode baseline và fallback, tối đa hai hướng cải tiến; ghi giả định/rủi ro. Dương bắt đầu pilot 100 file chọn rải đều, tách thời gian thiết lập/xử lý/review. |
| 11/12 20:00 | Dương; Huy hỗ trợ | Báo cáo pilot, protocol đánh giá v0 và ước lượng tải; thống nhất phạm vi, người hỗ trợ và mốc thống kê toàn bộ. Không coi 1000 file là cam kết ngày 11/12. |
| 12/12 20:00 | Trinh + cả nhóm | Sơ đồ interface, checklist tích hợp và khung demo; Dương tiếp tục thống kê theo phạm vi đã thống nhất. |
| 13/12 20:00 | Huy + chủ mảng | Proposal v0 B1/B2/B4/B5/B6; B3 chỉ có kết quả thật. |
| 14–15/12 20:00 | Cả nhóm | Review chéo, chốt proposal v1, nguồn và câu hỏi còn mở. |
| 17/12 20:00 | Huy + Huyền | Kiểm hồ sơ, thông tin và điều kiện; bản dự kiến nộp. |
| 18/12 18:00 | Cả nhóm | Duyệt hồ sơ, ghi rõ ai còn chờ. |
| 19/12 18:00 | Huy; Trinh kiểm | Hạn nội bộ nộp form chính thức, lưu biên nhận; hạn BTC ghi 20/12, giờ đóng chưa xác nhận. |
| 21–22/12 | Huy + Trinh | Kiểm kết quả sơ loại và hướng dẫn chính thức, điều chỉnh lịch/điều kiện. |
| 23/12 20:00 | Cả nhóm | Hoàn tất thiết kế, contract, phương án dự phòng và runbook. |
| 24/12 20:00 | Trinh + Huy | Checklist thiết bị, repo, AI/giấy phép, nộp bài. |
| 25/12 18:00 | Cả nhóm | Diễn tập pitch/Q&A; chốt người trực, bàn giao và phương án xử lý sự cố. |

Trong khi chờ BTC: đọc tài liệu, soạn proposal, thiết kế thuật toán/validator, phân tích mẫu bằng phương pháp phù hợp và chuẩn bị quy trình. Điều 9.1–9.2 về mã viết trước còn mâu thuẫn: chưa đưa mã chuẩn bị trước vào bài dự thi; việc viết solver, verifier hoặc harness chuẩn bị trước còn chờ BTC xác nhận. Mọi kết quả, hạn giờ thi và quy tắc chấm chưa được BTC trả lời phải đánh dấu chưa xác minh.

## Đích đến

**Đến 19/12/2026 18:00:** Huy nộp bộ hồ sơ đăng ký chính thức đã được nhóm duyệt. Đây là hạn sớm do đội tự đặt, trước hạn BTC 20/12 (chưa rõ giờ đóng), để còn xử lý lỗi form; lưu biên nhận và bản cuối ở nơi riêng.

**Đến khai mạc Hackathon:** có proposal thống nhất, hiểu rõ đầu vào/đầu ra và các bất biến hình học, có thiết kế thuật toán cùng benchmark protocol, runbook tích hợp/thuyết trình; các câu hỏi mâu thuẫn đã được BTC trả lời hoặc được ghi là rủi ro. Chưa viết solver hoặc code sản phẩm trước khi BTC giải thích Điều 9.1/9.2.

**Trong vòng thi:** ưu tiên theo thứ tự: (1) output đúng thể lệ và hợp lệ hình học, (2) có fallback hợp lệ, (3) tăng số bộ, (4) đo được WA/runtime trên tập được phép, (5) trình bày trung thực bằng chứng. Một nghiệm không hợp lệ làm hỏng điểm của test, nên không đổi tính hợp lệ lấy một cải thiện chưa được kiểm chứng.

Mục tiêu sản phẩm dự kiến (cần chốt trong proposal): chương trình xếp đủ bộ rập giống nhau trên vải cố định 6000×1500 mm, cho đa giác đơn hoặc hình tròn, xuất JSON hợp lệ và tối đa hóa số bộ trong giới hạn runtime 2 phút/test. Đây là mục tiêu từ đề; chưa cam kết số bộ hoặc điểm khi chưa có benchmark.

## Sơ đồ vai trò và ranh giới

R1–R5 là mã vai trò, còn issue #1–#5 là mã công việc. Bảng dưới phản ánh nguyện vọng và nhiệm vụ đề xuất, không hàm ý mọi thành viên đã xác nhận lịch.

| Người / vai trò | Chủ sở hữu đầu ra | Việc cụ thể | Không ôm thay người khác | Review / phối hợp |
|---|---|---|---|---|
| **Huy — R1, điều phối và hồ sơ** | Mục tiêu chung, lịch, decision log, câu hỏi BTC, proposal cuối và checklist nộp | Chốt giả định; giao hạn; ghép B1–B6; theo dõi blocker; giữ mạch câu chuyện; cuối cuộc thi kiểm tra link, commit/tag, README, khai báo AI và giờ nộp. Codex hỗ trợ nghiên cứu, soạn nháp, kiểm tra nguồn và theo dõi việc Huy giao. | Không tự viết toàn bộ nghiên cứu, thuật toán, dữ liệu hay demo; các chủ mảng chịu trách nhiệm cung cấp bằng chứng và phần chuyên môn. | Nhận đầu ra từ tất cả; duyệt cuối cùng với cả nhóm. |
| **Ngọc Huyền — R2, hình học/JSON/xác thực** | Hợp đồng dữ liệu và checklist tính hợp lệ | Lập bảng schema input/output; ghi rõ rigid rotation + translation, không lật; biên vải; khe ≥1 mm; đủ quantity; epsilon; ca tròn/đa giác lõm/chạm biên; checklist xác nhận trước xuất. | Không tự sở hữu optimizer; không tự nhận rằng website visualizer là checker chính thức. | R3 rà tích hợp được; R4 cung cấp ca đại diện; Huyền đã nói nguyện vọng 1 là mảng 2, nguyện vọng 2 hỗ trợ proposal hoặc thuật toán. |
| **Thanh Trúc — R3, thuật toán xếp** | Hướng thuật toán và fallback | Viết sơ đồ/pseudocode; so sánh baseline và 1–2 biến thể; xác định fallback hợp lệ, thời gian mỗi bước và tiêu chí dừng; trình bày giả định/rủi ro. Chia việc thành lát nhỏ, có reviewer vì Trúc nói mới tiếp xúc thuật toán dạng này. | Không tuyên bố phương án tốt nhất trước benchmark; không viết solver trước khi quy tắc mã chuẩn bị được làm rõ. | Huyền hỗ trợ/review một phần nếu muốn và còn tải; Dương chuẩn hóa phép đo; Trúc đã chọn mảng 3. |
| **Ánh Dương — R4, dữ liệu/benchmark** | Báo cáo bộ dữ liệu và protocol đo | Thống kê đủ 1000 file, ghi version/SHA, schema, số loại/số mảnh/số đỉnh; đối chiếu README với đề; chọn dev/holdout theo quy tắc; thiết kế bảng validity, số bộ n, WA, runtime, seed/cấu hình và quy trình tái lập. | Không sửa solver hoặc quyết định thay R3; không hardcode theo tên/hash/kích thước test. Lịch tham gia vẫn chờ Dương xác nhận. | R3 thống nhất chỉ số; R2 dùng mẫu làm ma trận ca biên; Huy rà cách nêu bằng chứng. |
| **Vũ Thị Nhật Trinh — R5, tích hợp/demo/phát hành** | Interface map, release checklist và run-of-show | Chốt cách các module bàn giao; checklist build/run/output/repo/README/tag/AI disclosure; chuẩn bị demo và bố cục pitch. Mỗi chủ mảng tự cung cấp bằng chứng và slide chuyên môn; R5 điều phối lắp ghép. | Không phải người duy nhất viết slide, kiểm tra mọi thuật toán, hoặc sửa hộ toàn bộ module. | Cần một reviewer kỹ thuật khác rà phát hành; Trinh chọn mảng 5 và sẵn sàng hỗ trợ slide/thuyết trình. |

### Chia nội dung proposal để không dồn cho Huy

| Phần mẫu | Người soạn nội dung | Người ráp/duyệt |
|---|---|---|
| B1 — tổng quan nghiên cứu | Trúc tổng hợp hướng thuật toán; Dương bổ sung nguồn dữ liệu/metric; mỗi ý có trích dẫn | Huy biên tập, Huyền rà ràng buộc bài toán |
| B2 — ý tưởng, tính cấp thiết/tính mới | Huy soạn luận điểm; Huyền/Trúc rà novelty và ràng buộc; không tuyên bố mới nếu chưa có đối chiếu tài liệu | Cả nhóm duyệt |
| B3 — kết quả sơ khởi | Dương chỉ ghi nếu có kết quả thật, có cách chạy và lưu bằng chứng | Huy giữ trống nếu chưa có |
| B4 — tài liệu tham khảo | Mỗi người đưa nguồn cho phần mình | Huy chuẩn hóa danh mục |
| B5 — mục tiêu, nội dung, phương pháp | Trúc: hướng tìm lời giải; Huyền: xác thực hình học; Dương: thiết kế đánh giá; Trinh: tích hợp/demo | Huy kết nối thành phương pháp thống nhất |
| B6 — sản phẩm dự kiến | Trinh mô tả giao diện/phát hành/demo; Trúc mô tả solver ở mức mục tiêu; Huyền mô tả validator theo yêu cầu | Huy chốt câu chữ và đối chiếu đề |

## Lịch làm việc nội bộ (giờ Việt Nam)

Các giờ dưới đây là mốc nhóm đề xuất, không phải hạn của BTC. Mỗi buổi async có thể thay bằng bàn giao trong Zalo; nếu bận, thành viên báo một giờ thay thế và người hỗ trợ. Hạn chính thức đăng ký ghi ngày 20/12 nhưng chưa có giờ đóng, vì vậy nhóm dùng hạn nội bộ sớm hơn.

| Ngày/giờ | Người chịu trách nhiệm | Đầu ra cụ thể / tiêu chí xong |
|---|---|---|
| **07/12, 20:30** | Huy + Codex | Công bố roadmap bản 0.1, danh sách vấn đề còn mở, đề nghị thành viên báo xung đột lịch; xác nhận Huy là R1. |
| **08/12, 20:00** | Mỗi thành viên; Huy tổng hợp | Mỗi người gửi: lịch có thể làm, xác nhận/điều chỉnh vai trò, 1 đầu ra có thể nhận, 1 rủi ro/blocker. Dương bổ sung giờ rảnh và nguyện vọng thứ hai. Huy tổng hợp phản hồi nhóm; câu hỏi BTC đã gửi ngày 07/12, cập nhật khi có trả lời. |
| **09/12, 20:00** | Huyền (R2), Dương review | Bảng JSON + checklist hình học v0, ít nhất các nhóm ca: đa giác lồi/lõm, tròn, xoay/tịnh tiến, biên, khe dưới/đúng/trên 1 mm, quantity thiếu/dư; đánh dấu điều chưa rõ. |
| **10/12, 20:00** | Trúc (R3), Huyền reviewer | Sơ đồ/pseudocode 1 baseline an toàn + tối đa 2 hướng cải tiến để benchmark; ghi chi phí, giả định, rủi ro và fallback. Các ý như grid/tile, NFP/BLF, metaheuristic chỉ là giả thuyết nghiên cứu cho tới khi đo. |
| **11/12, 20:00** | Dương (R4), Trúc/Huyền góp ca | Báo cáo thống kê toàn bộ 1000 file công khai, version/SHA và cách chạy lại; chỉ rõ sai khác README/đề; protocol benchmark v0. Không hardcode/học thuộc test. |
| **12/12, 20:00** | Trinh (R5), cả nhóm | Interface map giữa input → placement → validation → output; release/demo checklist; khung 5 phút và ai cung cấp hình/bằng chứng nào. |
| **13/12, 20:00** | Huy + từng chủ mảng | Proposal v0 đủ B1, B2, B4, B5, B6; B3 để trống nếu không có kết quả; mọi khẳng định có nguồn hoặc được đánh dấu giả thuyết. |
| **14/12, 20:00** | Review chéo: R2↔R3, R3↔R4, R5↔R1 | Mỗi người để lại tối thiểu 3 nhận xét cụ thể hoặc ghi “không còn blocker”; nhận xét phải trỏ tới câu/đầu ra, không chỉ “ổn”. |
| **15/12, 20:00** | Huy + chủ phần | Proposal v1 và decision log cập nhật; mọi câu hỏi BTC có trạng thái: đã trả lời / đang chờ / giả định có kiểm soát. |
| **16/12, 20:00** | R5 + cả nhóm | Diễn tập đọc proposal và pitch nội bộ 1 lần; sửa jargon, mâu thuẫn và chỗ chưa có bằng chứng. |
| **17/12, 20:00** | Huy + Huyền | Kiểm tra điều kiện đội, tên đội/đề tài, form, nguồn, dữ liệu nhạy cảm, định dạng; tạo bản nộp final-candidate. |
| **18/12, 18:00** | Cả nhóm; Huy chốt | Sign-off từng thành viên; rà cuối proposal và xác nhận giờ nộp. Nếu thiếu phản hồi, ghi rõ người/mục đang chờ và báo Huy. |
| **19/12, 18:00** | Huy (nộp chính thức), Trinh (checklist), một người review | Hạn nội bộ của đội để nộp form đăng ký chính thức. Lưu biên nhận/link và bản cuối ở nơi riêng; không đưa dữ liệu nhạy cảm vào GitHub. |
| **20/12** | Huy | Hạn BTC hiện công bố, giờ đóng chưa rõ. Kiểm tra trạng thái/biên nhận; xử lý lỗi form ngay khi phát hiện. |
| **21/12** | Cả nhóm | Vòng sơ loại nếu BTC tổ chức; đề/rules hiện ghi ngày này nhưng danh sách “tối đa [30]” là placeholder. |
| **22/12** | Huy + Trinh | Đọc kết quả/hướng dẫn kỹ thuật nếu có; cập nhật mốc, điều kiện runtime, repository và scoring từ nguồn chính thức. |
| **23/12, 20:00** | Huyền + Trúc + Dương + Trinh | Freeze thiết kế/contract và runbook. Mã sản phẩm chỉ bắt đầu theo cách BTC xác nhận phù hợp Điều 9; nếu chưa có lời giải thích, tiếp tục dừng ở pseudocode/tài liệu. |
| **24/12, 20:00** | Trinh + Huy | Runbook ngày thi và khai báo AI/thư viện; kiểm tra sẵn sàng thiết bị/tài khoản/link. Không đưa dữ liệu cá nhân lên công cụ ngoài. |
| **25/12, 18:00** | Cả nhóm; Trinh điều phối | Diễn tập pitch 5 phút + Q&A 3 phút theo nội dung được phép; mọi số liệu là số đã chạy và lưu bằng chứng, nếu chưa có thì trình bày kế hoạch/rủi ro thay vì giả lập kết quả. |

## Cân tải, dependency và cổng nghiệm thu

Các ước lượng dưới đây là **giờ công dự kiến đến 19/12**, không phải giờ đã cam kết; phải hiệu chỉnh khi từng người xác nhận lịch trước 08/12. Mục tiêu là giữ phần chuẩn bị đăng ký ở khoảng 4–6 giờ/người, không đếm số issue để kết luận công bằng.

| Owner | Ước lượng giờ chuẩn bị | Cách giữ tải trong giới hạn |
|---|---:|---|
| Huy / R1 | 4–6h | Ghép và biên tập; chủ mảng tự viết ý chuyên môn và nguồn. |
| Huyền / R2 | 4–6h | Geometry contract v0 + ma trận ca; hỗ trợ Trúc một phiên review ngắn theo nguyện vọng phụ. |
| Trúc / R3 | 4–6h | Nghiên cứu/pseudocode theo lát nhỏ; không cần khảo sát mọi thuật toán. |
| Dương / R4 | 4–6h dự kiến, **rủi ro vượt mức** | Thử workload trên 100 file lấy rải đều trong dataset trước 09/12, ghi riêng thời gian chuẩn bị phương pháp, xử lý và review. Pilot chỉ dùng để ước lượng tải, không nhân tuyến tính để suy ra thời gian cho cả 1000 file; nếu báo cáo vượt khung hoặc Dương thiếu giờ, thống nhất helper nhưng Dương giữ ownership. |
| Trinh / R5 | 4–6h | Chốt interface/demo checklist; mỗi chủ mảng tự cung cấp bằng chứng/slide chuyên môn. |

Đây chưa chứng minh tải thực tế ngang nhau. Chỉ có lịch ban đầu của Huyền, Trúc và Trinh; Dương còn xác nhận, lịch Huy chưa được ước lượng. Sau phản hồi, cập nhật giờ dự kiến và giảm phạm vi deliverable nếu vượt khung, không lặng lẽ chuyển trách nhiệm.

**Dependency R2↔R3:** đầu ra 09/12 của R2 là contract v0 để R3 bắt đầu; chưa khóa bất biến mới. Trúc có thể làm thiết kế song song từ đề, rồi gửi yêu cầu sửa contract ngày 10/12. Huyền + Trúc chốt contract tương thích ở cross-review 14/12 và đưa vào proposal v1 ngày 15/12. Nếu Huyền đồng ý, bố trí một phiên 30–45 phút review pseudocode cho Trúc; đây là hỗ trợ đề xuất, chưa xác nhận.

**Cổng nghiệm thu trước khi khóa phân vai:**
- 08/12 20:00: mỗi người phản hồi role, giờ có thể làm, xung đột lịch và blocker; chỉ sau đó mới giữ deadline 11/12 của R4.
- 09/12: R2 giao geometry/JSON v0 và mở câu hỏi; R4 báo tiến độ thử workload trên 100 file lấy rải trong dataset; tách thời gian thiết lập, xử lý, review và không ngoại suy tuyến tính sang 1000 file. Nếu dùng script, không đưa/tái sử dụng trong sản phẩm dự thi trước khi BTC làm rõ.
- 12/12: R5 có sơ đồ luồng input→placement→validation→output; R2/R3 xác nhận interface khả thi; chọn người review checklist phát hành (đề xuất R2, cần xác nhận).
- 14/12: review chéo có comment cụ thể hoặc nêu “không còn blocker”; mọi thay đổi contract được đưa vào decision log.
- 18/12: sign-off bởi từng thành viên; 19/12 Huy nộp hồ sơ chính thức theo hạn nội bộ.

## Runbook Hackathon 26–27/12

**Mốc tuyệt đối đang mâu thuẫn:** lịch sự kiện ghi 26/12 09:00 → 27/12 11:00 (26 giờ); nhiều điều khoản nói 24 giờ. Cho đến khi BTC xác nhận, không tự chọn mốc khóa. Check-in ghi 26/12 08:00; nộp trước 11:15 ngày 27/12; pitch 13:00; trao giải 14:30. Dùng T0 và T_end chính thức sau khi BTC xác nhận.

| Mốc theo T0/T_end chính thức | Trách nhiệm / kiểm soát |
|---|---|
| T0 đến T0+1h | Huy đọc prompt/constraints; R2 xác nhận schema và test hợp lệ; R3/R4 phân tích mục tiêu; R5 tạo repo mới đúng yêu cầu BTC. Chốt contract và checklist trước khi code lan rộng. |
| T0+2h | Trúc có baseline/fallback được mô tả và một cách tạo output; Huyền xác định validator tối thiểu; Dương chốt benchmark log; Trinh tích hợp skeleton. Commit theo quy định sau mỗi ~2h hoặc sớm hơn. |
| T0+6h | Có đường đi end-to-end ưu tiên hợp lệ; nếu chưa xếp thêm bộ nào, vẫn giữ output rỗng hoặc fallback chỉ khi BTC/checker chấp nhận. Không để optimizer phá validator. |
| T0+12h | Rà tính đúng, thời gian runtime và lỗi biên; R4 ghi lại các thay đổi và số liệu đã đo; Huy điều phối chọn phương án dựa trên bằng chứng. |
| Mỗi 2h | Chủ module báo: commit/hash, việc xong, blocker, số liệu; R5 tích hợp, R2 kiểm tính hợp lệ, R4 đo trên tập được phép, Huy cập nhật decision log. |
| T_end−4h | Feature freeze; chỉ sửa lỗi gây invalid/build failure hoặc cải tiến có bằng chứng rõ và có thể quay lại. |
| T_end−2h | Release candidate: clean build/run, xác nhận JSON, kiểm tra runtime/test, chụp lại log và commit/tag dự kiến. |
| T_end−1h | Đóng gói README, repo quyền đọc cho BTC, slide/video nếu bắt buộc, khai báo AI/thư viện; một người khác kiểm từng mục. |
| T_end | Khóa theo giờ BTC xác nhận; lưu commit/tag cuối. Không commit sau giờ kết thúc. Nộp trước hạn riêng mà BTC xác nhận; lịch đang ghi 11:15 ngày 27/12. |

## Câu chuyện trình bày đề xuất (tối đa 5 phút + Q&A 3 phút)

Mạch kể: **bài toán xếp nhiều bộ rập dưới ràng buộc hình học chặt → nhóm ưu tiên nghiệm đúng trước → dùng thuật toán tìm vị trí và cải thiện số bộ → validator/benchmark chứng minh điều gì hoạt động → nêu kết quả và giới hạn trung thực**. Đây là cấu trúc kể chuyện, chưa phải tuyên bố về thành tích.

| Thời lượng | Nội dung | Bằng chứng / người đóng góp |
|---|---|---|
| 0:00–0:35 | Vấn đề và mục tiêu: nhiều mảnh phải xếp đủ bộ trên khổ vải cố định, sai một ràng buộc có thể làm test mất điểm | Huy mở; dẫn đề/metric chính thức |
| 0:35–1:10 | Ràng buộc khó: không lật, xoay tự do, khe 1 mm, đa giác lõm/tròn, output JSON | Huyền; contract/ma trận test |
| 1:10–2:05 | Cách giải: fallback, cách tìm vị trí, cách cải thiện trong giới hạn 2 phút | Trúc; chỉ nói cách đã triển khai |
| 2:05–2:50 | Đo lường: validity, số bộ, WA/runtime, tập và cấu hình | Dương; chỉ số liệu có log tái lập |
| 2:50–3:45 | Demo end-to-end: input → placement → validator/visualizer → JSON | Trinh điều phối; tác giả module giải thích phần mình |
| 3:45–4:30 | Kết quả thật, lỗi đã phát hiện, giới hạn và phần chưa giải quyết | Huy + chủ mảng; không che mẫu fail |
| 4:30–5:00 | Kết luận: điều nhóm chứng minh được và bước cải tiến kế tiếp | Huy; kết câu gắn lại với mục tiêu |

Phân lượt là phương án nội bộ, không phải yêu cầu BTC mọi thành viên đều phải nói. Điều 12.2 giới hạn pitch 5 phút và Q&A 3 phút; Điều 15 chấm cả sự rõ ràng, trả lời và phân công. Chuẩn bị người phát biểu chính, người demo và người trả lời từng miền; nếu ban giám khảo yêu cầu ai cũng nói thì đổi theo hướng dẫn.

## Đã hỏi BTC — đang chờ phản hồi

Ngày 07/12/2026 lúc 18:53 (giờ Việt Nam), Huy (R1) gửi email tới địa chỉ BTC được ghi trong Điều 2 và Điều 36 của Thể lệ: [mở email](https://mail.google.com/mail/u/?authuser=huyle03pk%40gmail.com#all/1a2505a69286d4f3). Thư hỏi 8 điểm dưới đây; chưa có phản hồi tại thời điểm cập nhật.

1. **Giờ đóng form đăng ký ngày 20/12 và múi giờ áp dụng.**
2. **24 giờ hay 26 giờ;** T0, thời điểm dừng nhận commit/tag và hạn nộp 11:15.
3. **Mã/công cụ chuẩn bị trước theo Điều 9.1–9.2:** script thống kê, local verifier, benchmark harness có thể được chuẩn bị trước không; điều kiện công khai/khai báo và ranh giới với mã sản phẩm.
4. **Leaderboard WA/runtime hay thang 100 điểm ở Điều 15–16** quyết định thứ hạng/giải ra sao.
5. **10 đội chung kết so với placeholder [30] đội sơ loại:** số 30 đã chốt chưa, tiêu chí và bước vào chung kết.
6. **Dữ liệu ở Mẫu S1:** bản hiện hành có ngày sinh, giới tính, địa chỉ; hỏi trường nào bắt buộc, mục đích/thời hạn lưu và link thông báo dữ liệu. Bản mẫu đã rà không có trường CCCD/ngân hàng; Điều 18 giới hạn việc thu số định danh/ngân hàng cho người đạt giải.
7. **Môi trường chấm:** OS, ngôn ngữ/toolchain, cách gọi, bộ nhớ, cách tính 2 phút mỗi bộ, checker và leaderboard.
8. **Phiên bản đề/tập test:** đề ban hành 02/12 có cố định tại khai mạc không; giới hạn tập ẩn theo ràng buộc tổng quát nào và tài liệu nào là chuẩn khi thống kê tập train khác README.

Cho đến khi BTC làm rõ Điều 9.1–9.2, nhóm tiếp tục nghiên cứu tài liệu, pseudocode và thiết kế protocol; chưa viết hoặc tái sử dụng code sản phẩm dự thi.
## Theo dõi rủi ro

| Rủi ro | Dấu hiệu sớm | Hành động |
|---|---|---|
| Lịch BTC/code window chưa rõ | Không có trả lời đến 22/12 | Huy cập nhật nhóm; giữ ranh giới “chỉ nghiên cứu”; không chuyển code chuẩn bị vào bài dự thi. |
| Trúc bị quá tải thuật toán mới | Không có baseline/pseudocode 10/12 | Huyền ghép cặp review ngắn; giảm số hướng cải tiến; giữ một baseline đơn giản làm mốc. |
| Dương chưa phản hồi lịch hoặc 1000-file task quá rộng | Chưa xác nhận 08/12 hoặc thử nghiệm 100 file đầu cho thấy phần thống kê vượt khung | Huy hỏi khung giờ; chia một phần thống kê/QA cho Huy hoặc Trúc mà Dương vẫn giữ ownership, sau khi trao đổi; không tự ý gán thêm người. |
| Proposal biến thành lời hứa chưa kiểm chứng | Claim không có nguồn hoặc số liệu | Huy yêu cầu nguồn/log hoặc đổi thành mục tiêu/giả thuyết. |
| Tích hợp dồn cuối | Interface chưa rõ 12/12 | Trinh chốt định dạng artifact; chủ module tự làm checklist; mỗi buổi có người nhận bàn giao. |
| Sai giờ khóa | 24/26h mâu thuẫn tồn tại | Dùng giờ BTC xác nhận, giữ buffer; không phụ thuộc vào lịch dự thảo. |

## Nguồn chuẩn để theo dõi

- [Thể lệ chính thức](https://docs.google.com/document/d/1jIezSsPTNhp5ivj2uzhcDu2BRN-9w39J/edit)
- [Đề thi chính thức](https://docs.google.com/document/d/1njmnKPSuhtUYkZwaulVTtCOkXdtalkSG/edit)
- [Mẫu proposal](https://docs.google.com/document/d/1MsSBKgikpohKFWonOSFVT1WQr196bjm5/edit)
- [Website/visualizer](https://it-hackathon-2026.vercel.app/)
- [Dataset](https://github.com/miqua2308/ITHackathon)
- [Plan và backlog điều phối](https://github.com/zarwijr/it-hackathon-2026-planning)

## Trạng thái nhóm tại 07/12/2026

- Huy xác nhận mình là Huy; R1 được ghi cho Huy, Codex hỗ trợ phần điều phối Huy giao.
- Huyền: nguyện vọng 1 R2; nguyện vọng 2 hỗ trợ proposal hoặc thuật toán; rảnh đến 20/12 và full-time 26–27/12.
- Trúc: nguyện vọng R3; có thể tham gia đến 20/12 và ngày thi nếu được báo trước; muốn có hỗ trợ/review.
- Dương: nguyện vọng R4; nền tảng dữ liệu; còn chờ thời gian và nguyện vọng thứ hai.
- Trinh: nguyện vọng R5; hỗ trợ slide/thuyết trình kỹ thuật; có thể tham gia đến 20/12 và full-time 26–27/12 nếu có lịch.
- Nhóm Zalo hiện có 5 người. Kế hoạch này cần các thành viên xác nhận/điều chỉnh; không đánh đồng nguyện vọng với xác nhận cuối.

## Cập nhật Zalo và email — 08/12/2026

- **Ánh Dương (19:31 ngày 07/12):** do có lịch công ty, bạn đề nghị thực hiện việc ước lượng mẫu sau 09/12. Lịch mong muốn: buổi tối mỗi ngày sau 09/12; thứ Bảy và Chủ nhật cả ngày. Bạn nhận xét sơ bộ file JSON có vẻ nhẹ, nhưng chưa báo kết quả pilot hoặc xác nhận hoàn thành thống kê 1.000 file ngày 11/12. Mốc pilot trước 09/12 không còn phù hợp; điều chỉnh sau khi thống nhất thời gian và khối lượng với Dương.
- Đến lúc kiểm tra 08/12, chưa có thư trả lời trong chuỗi email hỏi BTC ngày 07/12; tìm thư từ địa chỉ BTC kể từ 07/12 chưa thấy thư mới.
