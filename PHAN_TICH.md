# Phân tích và thiết kế: lệnh chờ Agribank

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem lệnh chờ | `"1"` (`str`) | Từng lệnh `<mã> \| <tài khoản> \| <tiền>` và `Tổng: <n> lệnh, <tổng tiền>` | Danh sách rỗng (Bẫy 1): chỉ in `Tổng: 0 lệnh, 0đ` |
| 2. Nhập lệnh | `"2"` (`str`), tài khoản (`str`, 13 chữ số), số tiền (`str`, nguyên `10.000..500.000.000`) | `Đã nhập <mã>: <tiền>. Còn <size> lệnh chờ.` (mã `LCxxxx` tiếp nối, không dùng lại — Bẫy 1) | TK sai 13 chữ số: `Lỗi: Số tài khoản phải gồm 13 chữ số`<br>Tiền ngoài khoảng/âm/thập phân/rỗng: `Lỗi: Số tiền phải là số nguyên từ 10.000 đến 500.000.000` (Bẫy 4) |
| 3. Xử lý lệnh | `"3"` (`str`), `k` (`str`, nguyên dương) | Từng lệnh `Đã xử lý <mã>: <tiền>` (tối đa `min(k, size)` lệnh) và `Còn <size> lệnh chờ.` (hết lệnh thì `head = tail = None, size = 0` — Bẫy 1) | `k <= 0` hoặc không phải số nguyên: `Lỗi: Số lệnh phải là số nguyên dương`<br>Không còn lệnh: `Lỗi: Không có lệnh chờ xử lý` (Bẫy 4) |
| 4. Đo so sánh | `"4"` (`str`) | Bảng thời gian `pop(0)` vs `remove_first` (chỉ đo phần lấy hết — Bẫy 2) và bộ nhớ mỗi phần tử đo thật trên máy (Bẫy 3) | Không có lỗi nhập liệu |
| 5. Thoát | `"5"` (`str`) | `Agribank cảm ơn quý khách!` và dừng chương trình | Không có |
| Menu sai | Chuỗi khác `"1".."5"` (`str`) | — | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` (Bẫy 4) |

## 2. Luồng chương trình

1. Khởi tạo `line = make_line()` (4 lệnh mẫu `LC0001..LC0004`, `issued = 4`).
2. Lặp cho đến khi chọn `"5"`:
   - In menu (`show_menu()`), đọc lựa chọn.
   - `"1"`: duyệt từ `line.head` in từng lệnh, gọi `pending_total(line)` in tổng.
   - `"2"`: đọc tài khoản, số tiền → gọi `submit()` (kiểm tra hợp lệ → tăng `issued` → `add_last()`); có `ValueError` thì in `Lỗi: <thông báo>`.
   - `"3"`: đọc `k` → gọi `process()` (kiểm tra `k > 0` → kiểm tra còn lệnh → lặp `min(k, size)` lần gọi `remove_first()`); có `ValueError` thì in `Lỗi: <thông báo>`.
   - `"4"`: gọi `bench_drain((10000, 20000, 40000))` và `memory_per_item()`, in kết quả.
   - `"5"`: in `Agribank cảm ơn quý khách!` và thoát.
   - Khác: in thông báo chọn lại từ 1 đến 5.

## 3. Thời gian

| Thao tác | list | Danh sách liên kết | Lý do |
|---|---|---|---|
| Lấy một phần tử ở đầu | $O(n)$ | $O(1)$ | `pop(0)` phải dịch trái $n - 1$ phần tử phía sau; `remove_first` chỉ dời `head = head.next`. |
| Lấy hết n phần tử | $O(n^2)$ | $O(n)$ | `pop(0)` lặp $n$ lần dịch tổng $\frac{n(n-1)}{2}$ phần tử; `remove_first` lặp $n$ lần mỗi lần $O(1)$. |

Phiên bản Python, máy đo: Python 3.14.5 (64-bit), Windows 11 AMD64.

| n | pop(0) (ms) | remove_first (ms) |
|---|---|---|
| 10.000 | 9.2 | 2.0 |
| 20.000 | 31.8 | 4.1 |
| 40.000 | 139.3 | 9.1 |

Khi $n$ gấp đôi:
- `pop(0)` tăng **3,5 – 4,4 lần** (`31.8 / 9.2 ≈ 3,46`; `139.3 / 31.8 ≈ 4,38`) — đúng quy luật $O(n^2)$.
- `remove_first` tăng **2,1 – 2,2 lần** (`4.1 / 2.0 ≈ 2,05`; `9.1 / 4.1 ≈ 2,22`) — đúng quy luật tuyến tính $O(n)$.

## 4. Bộ nhớ

- Trên máy đo (Python 3.14.5, 64-bit): mỗi ô `list` tốn **8 byte**, mỗi `Node` tốn **136 byte** (`48 byte` đối tượng `Node` + `88 byte` bảng thuộc tính `__dict__`).
- `Node` tốn hơn vì mỗi node là một đối tượng Python riêng (mang phần header quản lý đối tượng và `__dict__` lưu `value`, `next`), còn mỗi ô `list` chỉ chứa đúng 1 con trỏ 8 byte.
- Với **40.000 lệnh**, chênh lệch là: `40.000 × (136 - 8) = 5.120.000 byte = 5.000 KiB` (khoảng **4,88 MiB**).

## 5. Kết luận

Agribank nên chọn **danh sách liên kết đơn (`OrderLine`)**. Với `40.000` lệnh, `remove_first` nhanh hơn `pop(0)` hơn **15 lần** (`9.1 ms` so với `139.3 ms`) và giữ tốc độ tuyến tính khi lượng lệnh tăng mạnh cuối ngày, trong khi chỉ tốn thêm **5.000 KiB (~4,88 MiB)** RAM — hoàn toàn không đáng kể trên máy chủ ngân hàng.
