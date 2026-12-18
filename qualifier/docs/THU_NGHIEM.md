# Thử nghiệm và bằng chứng

Mục đích: ghi rõ cái gì **đã kiểm chứng**, cái gì **chưa**, và cách tái lập. Mọi số trong mục 1 được tính trực tiếp từ `runs/extended/compare.csv`; không có số nào là ước đoán.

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

Phạm vi kết luận: đây là **20 case đầu** của tập train, không phải kết quả trên toàn bộ 100 case. Không ngoại suy sang 100 case hay sang tập chấm ẩn.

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

### Chạy 100 case (`full100`): **đang chạy, chưa có kết quả**

Lần chạy 100 case (`python run.py bench --train ../data/train --limit 100 --time 18 --timeout 25 --workers 2 --seed 0 --out runs/full100`, thư mục `runs/full100`) vẫn đang diễn ra tại thời điểm viết; `compare.csv` của nó chưa được ghi. Chưa có số liệu hoàn tất nào để công bố: **không** tuyên bố hiệu suất, tỉ lệ hợp lệ hay thời gian trung bình cho 100 case dựa trên lần chạy này. Cập nhật mục này sau khi chạy xong và đã kiểm tra bằng validator.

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

1. Hoàn tất `full100`, rồi validate lại toàn bộ 100 output với input thô tương ứng, ghi lại log.
2. Ghi cấu hình máy (CPU, số lõi) và phiên bản Python/shapely/numpy (tham số lần chạy 20 case đã ghi ở mục 1); số lõi ảnh hưởng thời gian.
3. Baseline mới chạy trên 20 case đầu; so sánh trước/sau trên 100 case phụ thuộc vào `full100` và một lượt baseline tương ứng.
4. Kiểm tra với trình chấm của website cho các case dùng xoay tự do (README mô tả khác biệt).
5. Kịch bản rollback: nếu solver mới kém hoặc lỗi, quay về bản đã có hiệu suất/hợp lệ đã đo.

## 4. Ngưỡng chấp nhận trước khi nộp

- 0 output vi phạm validator trên tập đã chạy.
- Thời gian mỗi case < 120 s với biên an toàn (mặc định ngân sách 100 s).
- Không thay đổi nào của solver mà chưa chạy lại benchmark và so với bản trước.
- Log không chứa tên người, email, đường dẫn cá nhân.
