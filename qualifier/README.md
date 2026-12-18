# Garment Pattern Nesting: bộ giải xếp rập 2D (IT Hackathon 2026, HCMIU)

Bài toán: xếp các mảnh rập (đa giác và hình tròn) lên khổ vải L × W (6000 × 1500 mm) sao cho
số bộ đầy đủ n lớn nhất; chỉ xoay + tịnh tiến (không lật), khoảng cách giữa mọi cặp mảnh >= 1 mm.

## Nguồn gốc (attribution)

Mã gốc: <https://github.com/anhduong77/Garment-Pattern-Nesting>, commit `988c8b5` ("init prj").
Nhánh này (`codex/qualifier-integration`) xây tiếp trên commit đó: thêm `run.py`, `evaluation/common.py`,
`evaluation/compare.py`, `tests/`, `docs/`, `examples/`, `final/` và chỉnh `evaluation/pipeline.py`,
`evaluation/render.py`, `evaluation/run_bench.py`, `submission/solve.py`, `submission/validator.py`.
Dữ liệu huấn luyện thuộc bộ đề của cuộc thi, lấy từ <https://github.com/miqua2308/ITHackathon.git>.

## 1. Cài đặt

Yêu cầu Python >= 3.10. Kho planning là kho riêng, cần được cấp quyền truy cập. Mã gốc công khai được ghi ở mục Nguồn gốc.

```bash
git clone --branch codex/qualifier-integration https://github.com/zarwijr/it-hackathon-2026-planning.git planning
cd planning/qualifier
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt      # numpy, scipy, shapely>=2.1, matplotlib (+ ipykernel, notebook cho notebook)
```

### Dữ liệu huấn luyện

Clone repo dữ liệu thành thư mục anh em `data` cạnh `qualifier` trong `planning`:

```bash
cd ..                                                    # thư mục planning
git clone https://github.com/miqua2308/ITHackathon.git data
ls data/train | head                                     # kỳ vọng thấy set_*.json
cd qualifier
```

Cấu trúc kỳ vọng:

```
<thư mục cha>/
├── qualifier/    # thư mục trong repo planning
└── data/
    └── train/set_*.json
```

Nếu đặt ở chỗ khác, dùng `--train DIR` (với `bench`) hoặc biến môi trường `ITH_TRAIN=DIR`.
Thứ tự tìm mặc định: `$ITH_TRAIN`, `data/repo/train` trong thư mục dự án, `../data/train`.
Các lệnh `solve`, `check`, `render`, `test` và demo không cần bộ dữ liệu này: có sẵn mẫu trong `examples/`.

## 2. Các lệnh (`run.py`)

Chạy được từ bất kỳ thư mục nào. Kết quả mới được ghi vào `runs/` (đã gitignore).

| Bước | Lệnh |
|---|---|
| solve | `python run.py solve INPUT.json [OUTPUT.json] [--time 100] [--seed 0] [--workers N] [--verbose] [--right-angles]` |
| check | `python run.py check INPUT.json OUTPUT.json` (exit 0 = hợp lệ, 1 = không hợp lệ) |
| test | `python run.py test` |
| bench | `python run.py bench [--limit 10] [--time 20] [--timeout S] [--workers 2] [--seed 0] [--train DIR] [--out runs/compare]` |
| render | `python run.py render INPUT.json OUTPUT.json [out.png]` (PNG, không cần màn hình) |
| demo | `python docs/build_demo.py [INPUT.json OUTPUT.json] [-o docs/demo.html] [--decimals 2]` |

Mặc định `solve` ghi `runs/<tên input>`; `render` ghi `runs/render.png`; `--time` mặc định 100 s
(nên >= 12 s vì worker dừng ở khoảng 90 % ngân sách).

### Chạy lại từ đầu với mẫu có sẵn (không cần dữ liệu ngoài)

```bash
python run.py solve examples/set_000003.input.json runs/set_000003.json --time 30
python run.py check examples/set_000003.input.json runs/set_000003.json
python run.py check examples/set_000003.input.json examples/set_000003.output.json   # kết quả mẫu đã commit
python run.py render examples/set_000003.input.json examples/set_000003.output.json runs/set_000003.png
python docs/build_demo.py                                                            # sinh docs/demo.html
python run.py test
```

### Với bộ dữ liệu train (sibling `../data/train`)

```bash
python run.py solve ../data/train/set_000003.json runs/set_000003.json --time 100
python run.py check ../data/train/set_000003.json runs/set_000003.json
python run.py bench --limit 10 --time 20 --timeout 40 --workers 2 --out runs/cmp
python run.py bench --train /duong/dan/toi/train --limit 5     # nếu dữ liệu ở chỗ khác
```

`bench` chạy baseline (`evaluation/baseline.py`) và solver trên cùng file, cùng seed, mỗi file có timeout;
in wall time, n, WA = L·W − n·A_set, valid; kết quả sai hoặc quá thời gian tính n = 0, WA = L·W;
ghi `compare.csv` trong thư mục `--out`.

### Ví dụ (`examples/`)

`examples/set_000003.input.json` và `examples/set_000003.output.json` là bản sao của mẫu công khai của cuộc thi
(`../data/train/set_000003.json` và `out/set_000003.json`); không chứa dữ liệu cá nhân.
`docs/build_demo.py` dùng cặp `../data/train/set_000003.json` + `out/set_000003.json` nếu cả hai tồn tại,
ngược lại dùng cặp trong `examples/`; trang demo sinh ra giống nhau ở cả hai trường hợp.

## 3. Quy tắc kiểm tra (`submission/validator.py`)

Chỉ xoay + tịnh tiến (không lật); khoảng cách chính xác >= 1 mm giữa mọi cặp (đa giác và hình tròn);
được chạm biên vải; sai số 1e-6 mm; thiếu, thừa hay sai mảnh đều không hợp lệ;
`placements` rỗng hợp lệ (n = 0).

## 4. Ý tưởng thuật toán (tóm tắt)

* Mọi bộ giống nhau, nên vải được lấp bằng **mẫu lặp**: một khối `k` bộ (thường k = 2) được xếp sát nhất có thể
  vào một dải dọc rộng `P`, cuộn vòng theo x như mặt trụ; sao chép khối cách nhau đúng `P` dọc chiều dài 6000 mm.
  Phần trống hai đầu vải được lấp bằng các bộ đầy đủ bổ sung (Bottom-Left-Fill, tất cả hoặc không).
* **Khe 1 mm**: mỗi đa giác nở ra 0,5005 mm (Shapely `buffer`), vẽ lên lưới ô r mm (r = 2,5–5) theo hướng bảo toàn;
  hai mảnh không chồng lên nhau trên lưới thì cách nhau >= 1,001 mm. Tọa độ xuất là phép xoay + tịnh tiến chính xác
  của đỉnh đầu vào, cùng thứ tự đỉnh.
* **Góc xoay**: 0/90/180/270 độ cùng góc căn hình chữ nhật bao nhỏ nhất theo trục, và (bộ "rich") góc làm hai
  cạnh dài nhất song song trục x. Hình tròn chỉ xuất tâm.
* **Tìm vị trí**: tương quan FFT 2D giữa lưới chiếm chỗ và mặt nạ mảnh cho biết mọi vị trí rảnh cùng lúc;
  vị trí chọn được kiểm tra lại từng ô. Các luật chọn: `top`, `bottom`, `contact` (chu vi tiếp xúc), BLF tuyến tính.
* **Danh mục song song**: mỗi tiến trình một biến thể (phương pháp, kích thước lưới, k, tập góc, luật, nhiễu thứ tự);
  biến thể đầu tiên là BLF nhanh để luôn có đáp án hợp lệ; dừng sớm khi n đạt cận trên floor(L·W / A_set).
* **Kiểm tra cuối**: `submission/validator.py` chạy trên bố cục tốt nhất; bộ nào vi phạm bị loại rồi kiểm tra lại,
  nên chỉ ghi ra các bộ đã được xác minh. `submission/site_check.py` mô phỏng phép thử khoảng cách số thực của
  trang web chấm; `solve.py` xoay nhẹ từng mảnh (< 0,001 mm tổng cộng) và giữ cách mép vải 2e-4 mm để tránh
  các cạnh song song tuyệt đối. `--right-angles` chỉ dùng 0/90/180/270 độ.
* Không truy cập mạng khi chạy; không nhận diện test theo tên file, hash hay kích thước.

Điểm yếu đã biết: lưới làm mất khoảng 1–3 mm mỗi chỗ tiếp xúc; kết quả tham lam nhạy với thay đổi nhỏ;
phần đuôi dùng BLF đơn giản nên cuối tấm vải thường chưa dùng hết; chỉ thử vài góc xoay.

## 5. Cấu trúc thư mục

| Đường dẫn | Mục đích |
|---|---|
| `run.py` | điểm vào duy nhất: solve, check, test, bench, render |
| `submission/solve.py` | bộ giải |
| `submission/validator.py` | bộ kiểm tra chính xác (viết theo luật đề bài) |
| `submission/site_check.py` | mô phỏng phép thử khoảng cách của trang web (dùng trong `solve.py`) |
| `evaluation/common.py` | đường dẫn và tìm thư mục train |
| `evaluation/compare.py` | `run.py bench`: baseline so với solver |
| `evaluation/baseline.py` | baseline xếp theo hộp bao (shelf packing) |
| `evaluation/pipeline.py` | JSON → solve → validate → log + `summary.csv` |
| `evaluation/run_bench.py` | chạy một solver trên N file train, kiểm tra từng output |
| `evaluation/render.py` | vẽ bố cục ra PNG |
| `evaluation/test_validator.py` | test đơn vị của validator |
| `evaluation/evaluation.ipynb` | notebook đánh giá |
| `tests/` | test hồi quy, CLI, demo, validator (`python run.py test`) |
| `examples/` | cặp input/output mẫu `set_000003` |
| `docs/` | Đề tài, thử nghiệm, thuyết trình, kiểm kê AI và nguồn mã, demo |
| `evidence/` | CSV, tóm tắt, cấu hình và kết quả kiểm tra của benchmark |
| `out/` | kết quả gốc tùy chọn trên máy làm việc; không đi kèm kho planning |
| `final/` | chỗ dành cho mã vòng chung kết |
| `runs/` | kết quả sinh mới (gitignore) |
