# Thử nghiệm và bằng chứng

Mục đích: ghi rõ cái gì **đã kiểm chứng**, cái gì **chưa**, và cách tái lập. Không có số liệu nào ở đây là ước đoán.

## 1. Số liệu hiện có

| Hạng mục | Giá trị | Trạng thái |
|---|---|---|
| `out/summary_all.csv` | 100 dòng khác nhau, `valid = True` | Kiểm tra lại số học độc lập (đếm, trung bình) |
| Hiệu suất sử dụng trung bình | 71,99 % | Như trên |
| Thời gian chạy trung bình | 35,39 s / case | Như trên (ngưỡng đề: 120 s) |
| Case gốc đã validate | `set_000003`, n = 15 | Đã validate trực tiếp với input gốc |
| `out/web/` | — | Dùng ID thay thế, **không** validate trực tiếp được |

Lưu ý diễn giải: cột `valid` trong CSV do pipeline của đội ghi; chỉ `set_000003` được ghép lại với input thô để validate độc lập. Vì vậy không tuyên bố "100/100 hợp lệ theo chấm chính thức".

## 2. Tái lập

```bash
cd project
python run.py check ../data/train/set_000003.json out/set_000003.json   # validator chính xác
python run.py test                                                        # unit test validator
python docs/build_demo.py                                                 # sinh docs/demo.html
```

Đọc `summary_all.csv` (các cột: `file, valid, failed, n, UB, pieces, cloth_mm2, used_mm2, WA_mm2, waste_ratio, n_over_UB, runtime_s`): hiệu suất = `used_mm2 / cloth_mm2`.

## 3. Việc còn thiếu (ưu tiên)

1. Validate lại toàn bộ 100 output với input thô tương ứng (P2 + P5), ghi log vào `logs/`.
2. Chạy baseline `evaluation/baseline.py` cùng 100 case, cùng máy, để có so sánh trước/sau (P3).
3. Ghi cấu hình máy (CPU, số lõi), phiên bản Python/shapely/numpy; số lõi ảnh hưởng thời gian.
4. Kiểm tra với trình chấm của website cho các case dùng xoay tự do (README mô tả khác biệt).
5. Kịch bản rollback: nếu solver mới kém hoặc lỗi, quay về bản đã có hiệu suất/hợp lệ đã đo (P3).

## 4. Ngưỡng chấp nhận trước khi nộp

- 0 output vi phạm validator trên tập đã chạy.
- Thời gian mỗi case < 120 s với biên an toàn (mặc định ngân sách 100 s).
- Không thay đổi nào của solver mà chưa chạy lại benchmark và so với bản trước.
- Log không chứa tên người, email, đường dẫn cá nhân.
