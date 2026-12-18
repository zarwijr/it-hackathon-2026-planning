# Thử nghiệm và bằng chứng

Mục đích: ghi rõ cái gì **đã kiểm chứng**, cái gì **chưa**, và cách tái lập. Các số của benchmark 20 case được tính trực tiếp từ `runs/extended/compare.csv`; các số của 100 case lấy từ `evidence/summary-100.json`, `evidence/compare-100.csv`, `evidence/replay-100.json`; không có số nào là ước đoán.

## 1. Benchmark 20 case có thể tái lập (bằng chứng hiện tại)

Nguồn: `runs/extended/compare.csv` (40 dòng = 20 case `set_000000`…`set_000019` × {baseline, solver}), sinh bởi `evaluation/compare.py` (`python run.py bench`). Cùng input, cùng seed, mỗi file có timeout riêng; output sai/lỗi/quá giờ được tính là n = 0, WA = L·W. Cột `WA_mm2` = L·W − n·A_set (diện tích vải lãng phí, **càng nhỏ càng tốt**).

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

Phạm vi kết luận của bảng này: đây là **20 case đầu** của tập train. Kết quả 100 case nằm ở mục "Chạy 100 case" bên dưới và là lần chạy riêng. Không ngoại suy sang tập chấm ẩn.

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

`--train` có thể thay bằng biến môi trường `ITH_TRAIN`; nếu bỏ cả hai, `bench` tự tìm `data/repo/train` trong project rồi `../data/train`. Chạy lại trên máy/cấu hình khác có thể cho thời gian và kết quả lệch.

### Chạy 100 case (`full100`): **đã hoàn tất** (bằng chứng tách biệt với benchmark 20 case ở trên)

Lần chạy 100 case (`python run.py bench --train ../data/train --limit 100 --time 18 --timeout 25 --workers 2 --seed 0 --out runs/full100`) đã xong. Bằng chứng nằm trong thư mục `evidence/`: `summary-100.json`, `compare-100.csv` (200 dòng = 100 case × {baseline, solver}), `replay-100.json`, `candidate-smoke-3.csv`. Đây là số liệu **riêng** của 100 case, không thay thế và không trộn với bảng 20 case ở trên.

**Cấu hình** (từ `summary-100.json`): Python 3.14.4, numpy 2.5.5, shapely 2.2.0, `cpu_count` = 3, `affinity` = 3, `--time 18`, `--timeout 25`, `--workers 2`, `--seed 0`.

| Chỉ số (100 case) | Baseline | Solver | Ghi chú |
|---|---|---|---|
| `valid = True` | 100/100 | 100/100 | |
| Tổng số bộ (n) | 876 | 1 567 | n TB / case: 8,76 → 15,67 (+78,9 %) |
| Tổng WA (mm²) | 537 866 701 | 263 315 480 | −51,04 % |
| WA trung bình / case (mm²) | ≈ 5 378 667 | ≈ 2 633 155 | |
| Thời gian chạy TB / case | 0,1 s | 13,259 s | `wall_mean_s` |
| Thời gian chạy lớn nhất | 0,1 s | 13,3 s | `wall_max_s` |

So sánh từng case (`comparison`): solver có n lớn hơn baseline ở **100/100** case (`n_better` = 100) và WA nhỏ hơn ở **100/100** (`WA_better` = 100).

**Làm tròn:** `WA_mm2` trong `summary-100.json` là tổng của các giá trị `WA_mm2` **đã làm tròn theo từng dòng** trong `compare-100.csv`, không phải tổng của WA chính xác chưa làm tròn. Tổng chính xác có thể lệch nhẹ so với các số trên; mọi phần trăm ở đây được tính từ các tổng đã làm tròn đó.

**Kiểm tra lại bằng validator (replay):** `replay-100.json` ghi 100 output baseline + 100 output solver (tổng **200**), `mismatches` = `[]` (**0 sai lệch**) so với các giá trị trong CSV, thời gian replay ≈ 5,4 s. Replay dùng validator của ứng viên (`submission/validator.py`), **không phải trình chấm chính thức** của ban tổ chức.

**Quan trọng về phiên bản solver:** 200 output của `full100` do solver **gốc** sinh ra, **trước** các bản sửa độ bền (robustness fixes). Validator của ứng viên (phiên bản sau sửa) đã replay lại cả 200 output này. Do đó kết quả 100 case phản ánh solver trước khi sửa; **chưa** chạy lại toàn bộ 100 case với solver sau khi sửa. Với bản sau sửa chỉ có smoke test 3 case (`candidate-smoke-3.csv`): `set_000000`–`set_000002`, 6 dòng đều `valid = True`, n và WA của solver trùng khớp với `compare-100.csv` ở 3 case này (n = 28, 19, 25); thời gian solver 7,0–7,3 s (tham số của smoke test không được ghi lại trong file, nên không so sánh với 13,3 s). 3 case không đủ để kết luận về 100 case.

### Bảng bằng chứng (tóm tắt)

| Bằng chứng | File | Phạm vi | Giới hạn |
|---|---|---|---|
| Benchmark 20 case | `runs/extended/compare.csv` | 20 case × 2 | Chỉ 20 case đầu |
| Benchmark 100 case | `evidence/summary-100.json`, `evidence/compare-100.csv` | 100 case × 2 | Solver gốc, trước sửa độ bền; WA là tổng đã làm tròn từng dòng |
| Replay validator | `evidence/replay-100.json` | 200 output, 0 sai lệch | Validator của đội, không phải trình chấm chính thức |
| Smoke test ứng viên | `evidence/candidate-smoke-3.csv` | 3 case × 2 | Chỉ 3 case; không thay thế chạy lại 100 case |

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

1. `full100` đã hoàn tất và 200 output đã được replay (0 sai lệch), nhưng output do solver **gốc, trước các bản sửa độ bền** sinh ra. Còn thiếu: chạy lại 100 case với solver sau sửa (hiện chỉ có smoke test 3 case) và so với `full100`.
2. Cấu hình `full100` đã ghi (Python 3.14.4, numpy 2.5.5, shapely 2.2.0, 3 CPU); lần chạy 20 case thì CSV không ghi cấu hình máy. Số lõi ảnh hưởng thời gian, nên thời gian trên máy khác có thể lệch.
3. Baseline đã chạy trên cả 100 case của `full100`; bảng 20 case và bảng 100 case là hai lần chạy riêng, không gộp số.
4. Mọi kiểm tra hiện có dùng validator của đội, **không phải trình chấm chính thức**. Chưa đối chiếu với trình chấm của website cho các case dùng xoay tự do (README mô tả khác biệt).
5. Kịch bản rollback: nếu solver mới kém hoặc lỗi, quay về bản đã có hiệu suất/hợp lệ đã đo.

## 4. Ngưỡng chấp nhận trước khi nộp

- 0 output vi phạm validator trên tập đã chạy.
- Thời gian mỗi case < 120 s với biên an toàn (mặc định ngân sách 100 s).
- Không thay đổi nào của solver mà chưa chạy lại benchmark và so với bản trước.
- Log không chứa tên người, email, đường dẫn cá nhân.
