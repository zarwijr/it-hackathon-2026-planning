# Tối ưu hóa xếp bộ rập 2D cho ngành may với ràng buộc khoảng cách cắt

> Tên đội: *(chờ xác nhận)* · Cập nhật: 2026-12-18 · Trạng thái: bản nháp để đăng ký (hạn 20/12/2026 23:59 giờ VN)

## 1. Bài toán thực tế

Trong xưởng cắt may, các mảnh rập (thân trước, thân sau, tay, túi…) của nhiều bộ quần áo được xếp lên một khổ vải chữ nhật trước khi cắt. Xếp chặt hơn nghĩa là mỗi tấm vải cho ra nhiều bộ hơn, vải thừa ít hơn. Mảnh rập có hình dạng bất kỳ (đa giác, có cung tròn), chỉ được **xoay và tịnh tiến, không lật**, và hai mảnh phải cách nhau tối thiểu **1 mm** để lưỡi cắt không làm hỏng mảnh bên cạnh. Đây là bài toán *2D irregular nesting / strip packing*, thuộc lớp NP-khó, nên thực tế dùng heuristic.

## 2. Đề bài chính thức (tóm tắt, theo tài liệu đề)

Nguồn: <https://docs.google.com/document/d/1njmnKPSuhtUYkZwaulVTtCOkXdtalkSG/edit>

| Mục | Quy định |
|---|---|
| Vận hành | Chạy offline, tối đa **120 s mỗi test case** |
| Hình học | Dung sai `eps = 1e-6`; khoảng cách giữa hai mảnh ≥ **1 mm**; mảnh tròn xuất ra bằng **tâm** |
| Biến đổi | Chỉ xoay + tịnh tiến, **không lật** |
| Đầu ra rỗng | Hợp lệ |
| Đầu ra sai / quá giờ | `WA = L × W` (coi như bỏ hết vải) |
| Xếp hạng | Tổng `WA` nhỏ hơn thì tốt hơn; hai đội chênh `< 0,01 mm²` thì **so thời gian chạy** |

`WA` là diện tích vải không dùng trên khổ vải `L × W`; dữ liệu mẫu `set_000003` có `L = 6000`, `W = 1500` mm (đọc từ file input).

## 3. Mục tiêu đo được

1. **Tính hợp lệ:** 100 % output qua `submission/validator.py` (khoảng cách ≥ 1 mm − 1e-6, trong khổ vải, đủ bộ, không lật). Mục tiêu: 0 lần `WA = L·W` do sai hoặc quá giờ.
2. **Chất lượng:** tăng hiệu suất sử dụng vải (= diện tích mảnh đã đặt / `L·W`) so với baseline xếp theo hộp bao (`evaluation/baseline.py`).
3. **Thời gian:** hoàn tất dưới 120 s mỗi case, mặc định solver dùng ngân sách 100 s.
4. **Tái lập:** mọi số liệu trình bày phải sinh lại được bằng lệnh trong repo (xem mục 6).

Chỉ tiêu định lượng cụ thể (ví dụ hiệu suất trung bình mục tiêu) **chưa đặt**. Benchmark chung điều kiện trên 100 case đã hoàn tất hai lần, gồm lần với solver hiện tại đã sửa độ bền (xem mục 6 và `docs/THU_NGHIEM.md`), nên có thể đặt chỉ tiêu dựa trên số đo đó; không công bố mục tiêu mà không dựa trên số đo.

## 4. Phương pháp (theo `README.md` của repo)

1. Mọi bộ giống nhau → lấp vải bằng **mẫu lặp**: gói `k` bộ (thường `k = 2`) xếp chặt vào một dải đứng rộng `P` cuộn vòng theo trục x (như mặt trụ), rồi tịnh tiến bản sao theo chiều dài vải, mỗi bản cách `P`.
2. Hai đầu vải được lấp thêm bộ đầy đủ bằng Bottom-Left-Fill (BLF); mỗi bộ chỉ nhận nếu đủ mọi mảnh.
3. Khoảng cách 1 mm đảm bảo bằng cách nở mỗi mảnh 0,5005 mm rồi chỉ cấm chồng lấn, kết hợp lưới ô bảo thủ.
4. Tìm vị trí bằng tương quan FFT trên lưới chiếm chỗ; quy tắc chọn: `top`, `bottom`, `contactλ`, BLF tuyến tính.
5. Thử xoay 0/90/180/270° cùng góc căn hộp bao nhỏ nhất (và góc căn cạnh dài); chạy song song nhiều biến thể, giữ phương án có nhiều bộ nhất, dừng sớm khi chạm cận trên `floor(L·W / A_set)`.
6. Kiểm tra lại bằng hình học vector chính xác; bộ nào vi phạm bị loại trước khi ghi file.

Cơ sở học thuật: Burke, Hellier, Kendall, Whitwell, *A new bottom-left-fill heuristic algorithm for the two-dimensional irregular packing problem*, **Operations Research 54(3)**, 2006, doi:[10.1287/opre.1060.0293](https://doi.org/10.1287/opre.1060.0293). Đây là tài liệu tham khảo cho nhóm BLF; lưu ý solver của đội là biến thể riêng (mẫu lặp + FFT), không phải bản cài đặt lại bài báo.

## 5. Hạn chế (trung thực)

- Lưới 2,5–5 mm làm hao 1–3 mm mỗi điểm tiếp xúc; mảnh không bao giờ được ép tới đúng khoảng cách 1,001 mm.
- Kết quả của heuristic tham lam nhạy với thứ tự/quy tắc; danh mục biến thể che bớt nhưng không giải quyết. Local search thật (hoán đổi thứ tự/góc, giữ nếu `P` giảm) là bước tiếp theo, **chưa làm**.
- Phần đuôi dùng BLF đơn giản nên cuối cuộn vải thường dùng chưa hết.
- Chỉ vài góc xoay, chưa xoay tự do.
- Trình kiểm tra của website khác validator của đội ở vài điểm (góc nhận diện, cạnh song song); README mô tả cách xử lý bằng nhiễu rất nhỏ (< 0,001 mm), cần đối chiếu lại trước khi nộp.
- Dữ liệu thật của ban tổ chức có thể khác phân bố với tập train.
- Lần chạy 100 case **cũ** (`full100`) dùng solver gốc, trước các bản sửa độ bền; lần **hiện tại** (`final100`) dùng solver sau sửa. Hai lần cho n, WA và `valid` trùng khớp mọi dòng, nên các bản sửa chưa cho thấy cải thiện chất lượng, chỉ cho thấy không làm kém đi trên 100 case train.
- Mọi kiểm tra là **cục bộ**, dùng validator của đội, **không phải trình chấm chính thức** của ban tổ chức; 200 output của `final100` replay 0 sai lệch cũng chỉ theo validator này.
- Cấu hình máy và dấu SHA-256 của lần hiện tại được ghi trong `evidence/run-metadata.json`.
- `WA` trong tóm tắt 100 case là tổng của các giá trị đã làm tròn theo từng dòng CSV, không phải tổng chính xác chưa làm tròn.

## 6. Nguồn bằng chứng (đều kiểm chứng được)

| Bằng chứng | Vị trí | Mức tin cậy / giới hạn |
|---|---|---|
| Benchmark 100 case, lần **hiện tại** (`final100`, solver sau sửa độ bền), baseline vs solver | `evidence/summary-final100.json`, `evidence/compare-final100.csv`: 100/100 `valid` cho cả hai; n **876 → 1 567** (+78,9 %); tổng WA **537 866 701 → 263 315 480 mm²** (−51,04 %); solver có n lớn hơn và WA nhỏ hơn ở **100/100** case; thời gian solver TB **13,277 s**, lớn nhất 13,4 s (`--time 18 --timeout 25 --workers 2 --seed 0`) | Chạy cục bộ; WA là tổng đã làm tròn từng dòng CSV; `--time 18` khác mặc định 100 s; cấu hình máy ghi trong `evidence/run-metadata.json` |
| Replay lần hiện tại | `evidence/replay-final100.json`: 200 output (100 baseline + 100 solver), **0 sai lệch** | Validator của đội, **không phải trình chấm chính thức** |
| Benchmark 100 case, lần **cũ** (`full100`, solver gốc trước sửa độ bền) | `evidence/summary-100.json`, `evidence/compare-100.csv`: cùng n, WA, `valid` như lần hiện tại trên **mọi dòng**; solver TB **13,259 s**, lớn nhất 13,3 s (3 CPU, Python 3.14.4, numpy 2.5.5, shapely 2.2.0) | Chỉ để đối chiếu; không cộng gộp với lần hiện tại |
| Replay lần cũ | `evidence/replay-100.json`: 200 output, **0 sai lệch** | Validator của đội (bản ứng viên) |
| Smoke test ứng viên | `evidence/candidate-smoke-3.csv`: 3 case, `valid` = True; thời gian 7,0–7,3 s | Chỉ 3 case; đã được `final100` thay thế, giữ để lưu vết |
| Benchmark 20 case | `evidence/compare-20.csv` (xem `docs/THU_NGHIEM.md`) | Lần chạy riêng, chỉ 20 case đầu; giữ phân biệt với 100 case |
| Tóm tắt lịch sử 100 case train | `out/summary_all.csv`: **100 dòng khác nhau, cột `valid` = True**, hiệu suất trung bình **71,99 %**, thời gian trung bình **35,39 s** | Số **lịch sử**, không do benchmark ở trên sinh lại; mới chỉ **kiểm tra lại số học độc lập** (cộng/trung bình); chưa phải kiểm chứng hình học độc lập toàn bộ |
| Một case gốc đã kiểm chứng | `data/train/set_000003.json` ghép `out/set_000003.json`, **n = 15** | Case thô duy nhất đã validate trực tiếp |
| `out/web/` | Dùng ID thay thế cho website | **Không dùng để validate trực tiếp** (ID không khớp input gốc) |
| Demo trực quan | `docs/demo.html` (sinh bằng `docs/build_demo.py`) | Chỉ minh họa + đối chiếu số đếm/diện tích; không thay validator |
| Unit test | `evaluation/test_validator.py` (legacy) và bộ test mới | 45 unit test + 27 kiểm tra legacy đã đạt với solver hiện tại |

Mã công khai có sẵn trước hackathon (phải khai báo, xem `THUYET_TRINH.md`):

- <https://github.com/anhduong77/Garment-Pattern-Nesting/tree/988c8b5cf09885e3ea9030bf6e6bcbb901e89efe>
- <https://github.com/miqua2308/ITHackathon/tree/74dc598ba24ae50e4b483cc6d452a932927db66c>

(Commit local hiện tại `988c8b5 init prj` trùng tiền tố với snapshot đầu; nhóm cần xác nhận hai bên có cùng nội dung trước khi khẳng định.)

## 7. Vai trò đề xuất (không ghi thông tin cá nhân)

| Vai | Phụ trách |
|---|---|
| **P1** | Liaison với BTC, tích hợp, solver S1, thuyết trình (pitch) |
| **P2** | Hình học và test (validator, ca biên) |
| **P3** | Baseline và rollback (phương án lùi an toàn) |
| **P4** | Pipeline và README |
| **P5** | Benchmark và log (không chứa thông tin cá nhân) |

## 8. Khai báo AI

Claude Code hỗ trợ cài đặt; Codex hỗ trợ điều phối, review và test. Đội chịu trách nhiệm về nội dung và kết quả nộp.
