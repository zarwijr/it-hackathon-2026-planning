# Thử nghiệm và bằng chứng

Mục đích: ghi rõ cái gì **đã kiểm chứng**, cái gì **chưa**, và cách tái lập. Các số của benchmark 20 case được tính trực tiếp từ `evidence/compare-20.csv` (bản đi kèm trong repo; thư mục `runs/extended` không còn trong cây hiện tại). Có **hai lần chạy 100 case** được phân biệt rõ: lần chạy **cũ** (solver gốc, trước sửa độ bền) lấy từ `evidence/summary-100.json`, `evidence/compare-100.csv`, `evidence/replay-100.json`; lần chạy **hiện tại** (solver đã sửa độ bền) lấy từ `evidence/summary-final100.json`, `evidence/compare-final100.csv`, `evidence/replay-final100.json`. Không có số nào là ước đoán.

## 1. Benchmark 20 case có thể tái lập (bằng chứng hiện tại)

Nguồn: `evidence/compare-20.csv` (40 dòng = 20 case `set_000000`…`set_000019` × {baseline, solver}), sinh bởi `evaluation/compare.py` (`python run.py bench`). Cùng input, cùng seed, mỗi file có timeout riêng; output sai/lỗi/quá giờ được tính là n = 0, WA = L·W. Cột `WA_mm2` = L·W − n·A_set (diện tích vải lãng phí, **càng nhỏ càng tốt**).

### Tổng hợp theo solver (tính từ CSV)

| Chỉ số | Baseline | Solver | Ghi chú |
|---|---|---|---|
| Số case | 20 | 20 | |
| `valid = True` | 20/20 | 20/20 | cột `note` rỗng, không lỗi/timeout |
| Tổng số bộ (n) | 192 | 335 | |
| n trung bình / case | 9,6 | 16,75 | +74 % |
| Tổng WA (mm²) | 107 316 437 | 51 332 903 | −52,2 % |
| WA trung bình / case (mm²) | ≈ 5 365 822 | ≈ 2 566 645 | |
| Thời gian chạy / case | 0,1 s | 13,1–13,4 s (TB ≈ 13,28 s) | `wall_s` |

So sánh từng case: solver có n lớn hơn baseline ở **20/20** case và WA nhỏ hơn ở **20/20** (WA lớn nhất của solver 3 353 235 < WA nhỏ nhất của baseline 4 205 024).

Phạm vi kết luận của bảng này: đây là **20 case đầu** của tập train, do solver ở thời điểm chạy đó sinh ra (CSV không ghi phiên bản solver nên không khẳng định là bản trước hay sau sửa độ bền). Kết quả 100 case nằm ở mục "Chạy 100 case" bên dưới và là các lần chạy riêng. Không ngoại suy sang tập chấm ẩn.

### Phạm vi của validator

- Validator là `submission/validator.py` của đội, cùng module được `evaluation/compare.py` dùng để gán `valid`/`n`/`WA`. Đây **không** phải trình chấm chính thức của ban tổ chức.
- Các kiểm tra được phủ bởi test (`tests/test_regression.py`, `tests/test_demo_cli_validator.py`): mảnh nằm trong vải (chạm biên được chấp nhận); khoảng cách tối thiểu giữa các mảnh đa giác/tròn (kể cả khe hở sát ngưỡng, dung sai 1e-6); xoay góc bất kỳ được chấp nhận, lật gương hoặc xoay quá dung sai bị loại; bộ thiếu/thừa mảnh (không đủ đúng số lượng từng loại) làm **toàn bộ output bị loại** (`valid = False`, n = 0, WA = L·W), không chỉ bộ đó bị bỏ qua; dữ liệu sai định dạng; output rỗng hợp lệ với n = 0; CLI `check` trả mã khác 0 khi sai; chạy end-to-end baseline và solver từ thư mục làm việc khác.
- Chưa có đối chiếu với trình chấm của website cho các case dùng xoay tự do (xem mục 3).

### Thời gian chạy

- Baseline ≈ 0,1 s/case; solver ≈ 13,3 s/case trong lần chạy này, thấp xa ngưỡng 120 s của đề.
- Tham số của lần chạy: `--train ../data/train --limit 20 --time 18 --timeout 25 --workers 2 --seed 0` (do đội cung cấp; bản thân CSV không ghi lại chúng). CSV cũng không ghi số lõi CPU hay phiên bản thư viện, nên thời gian trên chỉ có giá trị tham khảo cho cấu hình đó. Giá trị mặc định của `solve` là `--time 100`, nên **không** suy ra từ 13,3 s rằng chế độ mặc định nhanh như vậy.

### Lệnh tái lập

```bash
cd project
python run.py bench --train ../data/train --limit 20 --time 18 --timeout 25 --workers 2 --seed 0 --out runs/extended
python run.py test        # unit test validator, CLI, regression end-to-end
```

Lệnh trên ghi ra `runs/extended`; bản kết quả đã lưu của lần chạy 20 case là `evidence/compare-20.csv`.

`--train` có thể thay bằng biến môi trường `ITH_TRAIN`; nếu bỏ cả hai, `bench` tự tìm `data/repo/train` trong project rồi `../data/train`. Chạy lại trên máy/cấu hình khác có thể cho thời gian và kết quả lệch.

### Chạy 100 case: hai lần chạy **đã hoàn tất** (tách biệt với benchmark 20 case ở trên)

Cả hai lần dùng cùng cấu hình `python run.py bench --train ../data/train --limit 100 --time 18 --timeout 25 --workers 2 --seed 0` (thư mục ra: `runs/full100` cho lần cũ, `runs/final100` cho lần hiện tại), 100 case train, 200 dòng CSV = 100 case × {baseline, solver}. Đây là số liệu **riêng** của 100 case, không thay thế và không trộn với bảng 20 case ở trên.

| Lần chạy | Solver | Bằng chứng |
|---|---|---|
| **Cũ** (`full100`) | Solver gốc, **trước** các bản sửa độ bền | `evidence/summary-100.json`, `compare-100.csv`, `replay-100.json` |
| **Hiện tại** (`final100`) | Solver **sau** các bản sửa độ bền (robustness fixes) | `evidence/summary-final100.json`, `compare-final100.csv`, `replay-final100.json` |

**Cấu hình lần cũ** (từ `summary-100.json`): Python 3.14.4, numpy 2.5.5, shapely 2.2.0, `cpu_count` = 3, `affinity` = 3, `--time 18`, `--timeout 25`, `--workers 2`, `--seed 0`. Cấu hình và dấu SHA-256 của lần hiện tại được ghi trong `evidence/run-metadata.json`. Các tham số là `--time 18 --timeout 25 --workers 2 --seed 0`.

| Chỉ số (100 case) | Baseline | Solver cũ (`full100`) | Solver hiện tại (`final100`) |
|---|---|---|---|
| `valid = True` | 100/100 | 100/100 | 100/100 |
| Tổng số bộ (n) | 876 | 1 567 | 1 567 |
| n TB / case | 8,76 | 15,67 (+78,9 % so với baseline) | 15,67 (+78,9 %) |
| Tổng WA (mm²) | 537 866 701 | 263 315 480 (−51,04 %) | 263 315 480 (−51,04 %) |
| WA trung bình / case (mm²) | ≈ 5 378 667 | ≈ 2 633 155 | ≈ 2 633 155 |
| Thời gian chạy TB / case (`wall_mean_s`) | 0,1 s | 13,259 s | **13,277 s** |
| Thời gian chạy lớn nhất (`wall_max_s`) | 0,1 s | 13,3 s | **13,4 s** |

So sánh từng case (`comparison` trong cả hai file tóm tắt): solver có n lớn hơn baseline ở **100/100** case (`n_better` = 100) và WA nhỏ hơn ở **100/100** (`WA_better` = 100).

**Đối chiếu lần cũ và lần hiện tại:** so sánh `compare-100.csv` với `compare-final100.csv` cho thấy `n`, `WA_mm2` và `valid` **trùng khớp trên mọi dòng** (các tổng trong hai file tóm tắt cũng trùng nhau như bảng trên). Chỉ có thời gian chạy (`wall_s`) khác nhau nhẹ giữa hai lần (TB 13,259 s → 13,277 s; lớn nhất 13,3 s → 13,4 s), cùng mức ~13 s do `--time 18`. Nghĩa là các bản sửa độ bền không làm đổi chất lượng đo được trên 100 case train này.

**Làm tròn:** `WA_mm2` trong các file `summary-*.json` là tổng của các giá trị `WA_mm2` **đã làm tròn theo từng dòng** trong CSV tương ứng, không phải tổng của WA chính xác chưa làm tròn. Tổng chính xác có thể lệch nhẹ so với các số trên; mọi phần trăm ở đây được tính từ các tổng đã làm tròn đó.

**Kiểm tra lại bằng validator (replay):**
- Lần cũ: `replay-100.json` ghi 100 output baseline + 100 output solver (tổng **200**), `mismatches` = `[]` (**0 sai lệch**), thời gian replay ≈ 5,4 s. Các output này do solver **gốc** sinh ra, được replay bằng validator của ứng viên (bản sau sửa).
- Lần hiện tại: `replay-final100.json` ghi `counts` = 100 baseline + 100 solver (tổng **200** output), `mismatches` = `[]` (**0 sai lệch**) so với `compare-final100.csv`, thời gian replay ≈ 5,3 s (`elapsed_s` = 5,277).
- Replay dùng validator của ứng viên (`submission/validator.py`), **không phải trình chấm chính thức** của ban tổ chức; kết quả là **cục bộ**, chưa phải kết quả chính thức.

**Kiểm thử:** `python run.py test` đã chạy thành công với **45 unit test** và **27 kiểm tra legacy**.

**Smoke test 3 case (có trước `final100`):** `candidate-smoke-3.csv` (`set_000000`–`set_000002`, 6 dòng `valid = True`, n solver = 28, 19, 25, thời gian solver 7,0–7,3 s; tham số không ghi trong file). Nay đã được thay thế về mặt bằng chứng bởi lần chạy đầy đủ `final100`; giữ lại chỉ để lưu vết.

### Bảng bằng chứng (tóm tắt)

| Bằng chứng | File | Phạm vi | Giới hạn |
|---|---|---|---|
| Benchmark 20 case | `evidence/compare-20.csv` | 20 case × 2 | Chỉ 20 case đầu; CSV không ghi phiên bản solver |
| Benchmark 100 case, lần **cũ** | `evidence/summary-100.json`, `evidence/compare-100.csv` | 100 case × 2 | Solver gốc, trước sửa độ bền; WA là tổng đã làm tròn từng dòng |
| Replay lần **cũ** | `evidence/replay-100.json` | 200 output, 0 sai lệch | Validator của đội, không phải trình chấm chính thức |
| Benchmark 100 case, lần **hiện tại** | `evidence/summary-final100.json`, `evidence/compare-final100.csv` | 100 case × 2 | Solver sau sửa độ bền; cấu hình máy ghi tại `evidence/run-metadata.json`; chạy cục bộ |
| Replay lần **hiện tại** | `evidence/replay-final100.json` | 200 output, 0 sai lệch | Validator của đội, không phải trình chấm chính thức |
| Smoke test ứng viên | `evidence/candidate-smoke-3.csv` | 3 case × 2 | Chỉ 3 case; đã được `final100` thay thế |

### Công cụ kiểm chứng bằng chứng (không chạy solver)

Dùng CSV của lần **hiện tại** (`compare-final100.csv`) cùng thư mục output cùng lần chạy `runs/final100` (CSV và thư mục output phải khớp nhau):

```bash
# Tổng hợp CSV -> JSON (số case, valid, tổng n, tổng WA, wall TB/max, cải thiện từng case)
python evaluation/summarize.py evidence/compare-final100.csv -o /tmp/summary.json

# Phát lại output đã lưu qua validator và đối chiếu n/WA với CSV (WA sai số tuyệt đối <= 1 mm², CSV làm tròn)
python evaluation/replay.py --csv evidence/compare-final100.csv --train ../data/train \
    --outputs runs/final100 --json /tmp/replay.json   # thoát 1 nếu lệch, 2 nếu lỗi đường dẫn/CSV

python -m unittest tests.test_evidence_utils          # test nhỏ cho hai công cụ trên

# Tổng hợp bản 20 case đi kèm trong repo (không cần runs/extended):
python evaluation/summarize.py evidence/compare-20.csv -o /tmp/summary20.json
```

`replay.py` chỉ chạy validator (vài giây cho 100 case), không chạy solver. Output thiếu/không hợp lệ được tính n = 0, WA = L·W như `compare.py`. Không ghép `compare-100.csv` (lần cũ) với `runs/final100`: output của lần cũ (`runs/full100`) không còn trong cây hiện tại, và không có output đã lưu cho 20 case nên `replay.py` không áp dụng cho `compare-20.csv`. `replay-final100.json` là kết quả replay của `compare-final100.csv` với `runs/final100`.

## 2. Số liệu lịch sử (giữ nguyên, **chưa tái lập**)

Các số dưới đây có từ trước, lấy từ `out/summary_all.csv` của một lần chạy cũ. Chúng **không** được sinh lại bởi benchmark ở mục 1 và không có baseline cùng điều kiện để so sánh; chỉ giữ lại để lưu vết.

| Hạng mục | Giá trị | Trạng thái |
|---|---|---|
| `out/summary_all.csv` | 100 dòng có `valid = True` | Đếm lại ở lần rà soát này |
| Hiệu suất sử dụng trung bình | 71,99 % | Số cũ, **chưa tính lại** |
| Thời gian chạy trung bình | 35,39 s / case | Số cũ, **chưa tính lại** |
| `set_000003` | n = 15 | Khớp dòng solver `set_000003` trong mục 1 (n = 15) |

Lưu ý diễn giải: cột `valid` trong CSV do pipeline của đội ghi, không phải kết quả chấm lại trong lần rà soát này. Vì vậy không tuyên bố "100/100 hợp lệ theo chấm chính thức".

Cột của `summary_all.csv`: `file, valid, failed, n, UB, pieces, cloth_mm2, used_mm2, WA_mm2, waste_ratio, n_over_UB, runtime_s`; hiệu suất = `used_mm2 / cloth_mm2`.

## 3. Hạn chế và việc còn thiếu (ưu tiên)

Đã hoàn thành: benchmark 100 case lần thứ hai với solver **hiện tại** (sau sửa độ bền) và so với lần cũ: n, WA, `valid` trùng khớp mọi dòng; 200 output replay 0 sai lệch; 45 unit test + 27 test legacy đạt (theo báo cáo của đội). Còn lại:

1. Mọi kết quả đều **cục bộ**, dùng validator của đội, **không phải trình chấm chính thức**. Chưa đối chiếu với trình chấm của website cho các case dùng xoay tự do (README mô tả khác biệt); đây là việc còn thiếu quan trọng nhất.
2. Cấu hình máy/thư viện chỉ được ghi cho lần cũ (Python 3.14.4, numpy 2.5.5, shapely 2.2.0, 3 CPU); `summary-final100.json` và lần chạy 20 case không ghi. Số lõi ảnh hưởng thời gian, nên thời gian trên máy khác có thể lệch.
3. Bảng 20 case và hai bảng 100 case là các lần chạy riêng, không gộp số. Kết quả chỉ áp dụng cho tập train; chưa có số liệu trên dữ liệu ẩn của ban tổ chức.
4. Hai lần chạy cho kết quả chất lượng giống hệt nhau, nên chưa có bằng chứng cải thiện chất lượng từ các bản sửa độ bền; bằng chứng hiện có chỉ cho thấy chúng không làm kém đi trên 100 case train.
5. Thời gian đo ở `--time 18`; mặc định `solve` là `--time 100` chưa được benchmark đầy đủ 100 case trong tài liệu này, cần xác nhận biên an toàn dưới 120 s trước khi nộp.
6. Kịch bản rollback: nếu solver mới kém hoặc lỗi, quay về bản đã có hiệu suất/hợp lệ đã đo.

## 4. Ngưỡng chấp nhận trước khi nộp

- 0 output vi phạm validator trên tập đã chạy.
- Thời gian mỗi case < 120 s với biên an toàn (mặc định ngân sách 100 s).
- Không thay đổi nào của solver mà chưa chạy lại benchmark và so với bản trước.
- Log không chứa tên người, email, đường dẫn cá nhân.
