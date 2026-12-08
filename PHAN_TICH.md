# Phân tích và thiết kế: báo cáo ca Petrolimex

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem nhật ký bơm | Chọn `1` (str) | Từng dòng `Bxxxxx \| <nhiên liệu> \| <lít> lít` | Nhật ký rỗng: `(Nhật ký trống)` |
| 2. Ghi lần bơm | Chọn `2`, nhiên liệu (`str`), số lít (`str`) | `Đã ghi Bxxxxx: <nhiên liệu> <lít> lít.` | Sai nhiên liệu: `Lỗi: Nhiên liệu phải là RON95, E5 hoặc DO`. Sai số lít (ngoài `0.1..200` hoặc > 1 chữ số thập phân): `Lỗi: Số lít phải từ 0.1 đến 200, tối đa 1 chữ số thập phân` |
| 3. Báo cáo ca | Chọn `3`, ngưỡng lít (`str`) | Dòng tổng `RON95: ... \| E5: ... \| DO: ...`, `Lần bơm nhiều nhất: <mã>`, `Từ <ngưỡng> lít trở lên: <ds mã>` | Sai ngưỡng: `Lỗi: Số lít phải từ 0.1 đến 200, tối đa 1 chữ số thập phân`. Nhật ký rỗng: `((0, 0, 0), None, [])`. Bằng nhau lấy lần đầu; ngưỡng tính cả bằng ngưỡng |
| 4. Đo bản cũ và bản mới | Chọn `4` (str) | Bảng `n \| bản cũ (ms) \| bản mới (ms)` với `n = 500, 1000, 2000` | Không có |
| 5. Thoát | Chọn `5` (str) | `Đã chốt ca. Tạm biệt!` rồi kết thúc | Không có |
| Menu chính nhập sai | Chuỗi khác `"1"`..`"5"` | Không có | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

**Luồng chương trình:**
1. Khởi tạo `log = make_log()` (6 lần bơm mẫu, `issued = 6`).
2. Lặp vô hạn: in menu (1–5), đọc `choice`.
3. Thực hiện chức năng tương ứng; các lỗi `ValueError` từ `record` và `parse_liters` được bắt và in `Lỗi: <thông báo>`, không làm dừng chương trình.

## 2. Phân tích report_slow

| Dòng lệnh | Số node đi qua hoặc phần tử bị chép mỗi lần | Tổng theo n | Lý do |
|---|---|---|---|
| `log.count()` | `n` node | `n` | Duyệt từ `head` đến `None` để đếm |
| `log.get(i)` | `i` node (với `i` từ `0` đến `n - 1`) | `n(n - 1) / 2` | Mỗi lần lặp đều đi lại từ `head` |
| `totals = ...` | 3 phần tử tuple | `3n` | Tuple bất biến nên mỗi lần cộng tạo tuple mới |
| `over = over + [code]` | `k` phần tử (từ `0` đến `n`) | `O(n²)` | Nối list bằng `+` tạo list mới và chép toàn bộ phần tử cũ |

Big-O thời gian, bộ nhớ phụ:
- **Thời gian:** `O(n²)` do `log.get(i)` lặp trong vòng `for` và `over + [code]` chép lại danh sách.
- **Bộ nhớ phụ:** `O(n)` cho danh sách `over` (và các bản sao tạm khi nối list).

## 3. Thiết kế report_fast và số đo

- **Thiết kế:** Duyệt danh sách liên kết đúng **1 lượt** bằng con trỏ `current = log.head` cho tới `None`. Dùng 3 biến nguyên `t0, t1, t2` tích lũy decilít cho `RON95`, `E5`, `DO`; cập nhật `largest` khi `dl > largest_dl` (giữ lần đầu nếu bằng nhau); dùng `over.append(code)` khi `dl >= threshold`. Cuối cùng trả về `((t0, t1, t2), largest, over)`.
- **Big-O:** Thời gian `O(n)`, bộ nhớ phụ `O(n)` cho kết quả `over` (nếu không tính output thì `O(1)`).

Phiên bản Python, máy đo: Python 3.11.9 (64-bit, Windows).

| n | Bản cũ (ms) | Bản mới (ms) |
|---|---|---|
| 500 | 73.2 | 0.3 |
| 1.000 | 120.3 | 0.6 |
| 2.000 | 296.8 | 1.1 |

Nhận xét: Khi `n` tăng gấp đôi, bản cũ tăng khoảng 2–4 lần (do `O(n²)`), còn bản mới tăng tuyến tính khoảng 2 lần (`O(n)`).

## Nghiên cứu mở rộng

Node thường lưu thuộc tính ở đâu:
- Mỗi đối tượng `Node` thông thường lưu các thuộc tính (`value`, `next`) trong một bảng băm `__dict__` riêng biệt gắn với từng instance.

`__slots__` thay đổi gì, đánh đổi:
- Khi khai báo `__slots__ = ("value", "next")`, Python không tạo `__dict__` cho mỗi instance mà cấp phát các ô nhớ cố định cho từng thuộc tính, giúp giảm đáng kể RAM và truy cập thuộc tính nhanh hơn.
- **Đánh đổi:** Không thể thêm thuộc tính mới ngoài danh sách `__slots__` lúc chạy, và không hỗ trợ `weakref` mặc định trừ khi thêm `"__weakref__"` vào `__slots__`.

Kết quả `nghien_cuu.py`:
- `Node` thường (`object + __dict__`): **352 bytes** (`56 + 296` bytes).
- `SlotNode` (`__slots__`): **48 bytes**.
- Đỉnh `tracemalloc` khi tạo 100.000 node: `Node` thường **11.44 MB** (`11,994,800` bytes), `SlotNode` **7.62 MB** (`7,991,808` bytes).

Nguồn đã đọc:
1. Python Documentation — Data Model (`__slots__`): https://docs.python.org/3/reference/datamodel.html#slots
2. Python Documentation — `tracemalloc`: https://docs.python.org/3/library/tracemalloc.html
