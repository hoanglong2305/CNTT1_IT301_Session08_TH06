"""Nghiệp vụ lệnh chuyển tiền chờ xử lý tại Agribank.

Lệnh là tuple (mã lệnh, số tài khoản nhận, số tiền). Lệnh được xử lý theo thứ tự nhập: lấy ở head, nhập ở tail.
Danh sách lệnh là danh sách liên kết đơn có head, tail, size. Không dùng list Python để lưu danh sách lệnh.
"""
import sys
import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class OrderLine:
    """Danh sách liên kết đơn có head, tail, size; issued là số lệnh đã cấp mã."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0
        self.issued = 0

    def add_last(self, value):
        """Thêm value sau tail, tăng size."""
        new_node = Node(value)
        if self.tail is None:
            # Danh sách đang rỗng: head và tail cùng trỏ vào node mới
            self.head = new_node
            self.tail = new_node
        else:
            # Nối node mới vào sau tail rồi cập nhật tail
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def remove_first(self):
        """Lấy và trả về giá trị ở head, giảm size; rỗng báo IndexError("danh sách rỗng, không có phần tử để lấy")."""
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        value = self.head.value
        self.head = self.head.next
        self.size -= 1
        if self.head is None:
            # Vừa lấy node cuối cùng nên cần đưa tail về None
            self.tail = None
        return value


def money(value):
    """Có sẵn. 2500000 -> "2.500.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(line, account_text, amount_text):
    """Nhập lệnh: tài khoản đủ 13 chữ số, số tiền là số nguyên 10.000 đến 500.000.000. Mã lệnh "LC" + số lệnh đã cấp (4 chữ số).
    Lỗi: "Số tài khoản phải gồm 13 chữ số", "Số tiền phải là số nguyên từ 10.000 đến 500.000.000". Trả về lệnh vừa nhập."""
    account = account_text.strip()
    if len(account) != 13 or not (account.isascii() and account.isdigit()):
        raise ValueError("Số tài khoản phải gồm 13 chữ số")

    amount_raw = amount_text.strip()
    if not (amount_raw.isascii() and amount_raw.isdigit()):
        raise ValueError("Số tiền phải là số nguyên từ 10.000 đến 500.000.000")
    amount = int(amount_raw)
    if amount < 10_000 or amount > 500_000_000:
        raise ValueError("Số tiền phải là số nguyên từ 10.000 đến 500.000.000")

    # Chỉ tăng số thứ tự đã cấp khi dữ liệu hợp lệ để không làm nhảy mã lệnh
    line.issued += 1
    order_code = f"LC{line.issued:04d}"
    order = (order_code, account, amount)
    line.add_last(order)
    return order


def make_line():
    """Có sẵn. Danh sách mẫu 4 lệnh."""
    line = OrderLine()
    for account, amount in [("1500201234567", "2500000"), ("3100205551234", "15000000"),
                            ("1500209876543", "750000"), ("5400201112223", "120000000")]:
        submit(line, account, amount)
    return line


def pending_total(line):
    """Tổng số tiền các lệnh đang chờ, duyệt từ head."""
    total_amount = 0
    current = line.head
    while current is not None:
        total_amount += current.value[2]
        current = current.next
    return total_amount


def process(line, k_text):
    """Xử lý tối đa k lệnh (k nguyên dương) theo thứ tự, trả về list lệnh đã xử lý.
    Lỗi: "Số lệnh phải là số nguyên dương"; không còn lệnh: "Không có lệnh chờ xử lý"."""
    k_raw = k_text.strip()
    if not (k_raw.isascii() and k_raw.isdigit()):
        raise ValueError("Số lệnh phải là số nguyên dương")
    k_value = int(k_raw)
    if k_value <= 0:
        raise ValueError("Số lệnh phải là số nguyên dương")

    if line.size == 0:
        raise ValueError("Không có lệnh chờ xử lý")

    # Xử lý tối đa k lệnh; nếu k lớn hơn số lệnh hiện có thì xử lý hết
    process_count = min(k_value, line.size)
    processed_orders = []
    for _ in range(process_count):
        processed_orders.append(line.remove_first())
    return processed_orders


def bench_drain(sizes, number=1):
    """Với từng n: dựng sẵn list và OrderLine n phần tử (không tính giờ), đo (ms) lấy hết từ đầu bằng pop(0) và bằng remove_first.
    Trả về list bộ (n, ms list, ms danh sách liên kết)."""
    results = []
    for n in sizes:
        list_seconds = 0.0
        linked_seconds = 0.0
        for _ in range(number):
            # Dựng sẵn dữ liệu list bên ngoài phần tính giờ
            sample_list = list(range(n))
            start_time = timeit.default_timer()
            while sample_list:
                sample_list.pop(0)
            list_seconds += timeit.default_timer() - start_time

            # Dựng sẵn dữ liệu OrderLine bên ngoài phần tính giờ
            sample_line = OrderLine()
            for item in range(n):
                sample_line.add_last(item)
            start_time = timeit.default_timer()
            while sample_line.size > 0:
                sample_line.remove_first()
            linked_seconds += timeit.default_timer() - start_time

        list_ms = (list_seconds / number) * 1000
        linked_ms = (linked_seconds / number) * 1000
        results.append((n, list_ms, linked_ms))
    return results


def memory_per_item():
    """Byte cho mỗi phần tử: list = (getsizeof([0] * 1000) - getsizeof([])) / 1000; node = getsizeof(Node(0)) + getsizeof(Node(0).__dict__).
    Không tính bộ nhớ của chính giá trị. Trả về (byte mỗi ô list, byte mỗi node)."""
    list_slot_bytes = (sys.getsizeof([0] * 1000) - sys.getsizeof([])) / 1000
    sample_node = Node(0)
    node_bytes = sys.getsizeof(sample_node) + sys.getsizeof(sample_node.__dict__)
    return (list_slot_bytes, node_bytes)
