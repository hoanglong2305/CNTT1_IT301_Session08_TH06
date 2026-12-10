"""Chương trình menu dòng lệnh lệnh chuyển tiền chờ Agribank. Chạy: python main.py"""
from lenh_cho import make_line, money, submit, pending_total, process, bench_drain, memory_per_item

SIZES = (10000, 20000, 40000)


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== AGRIBANK - LỆNH CHUYỂN TIỀN CHỜ XỬ LÝ =====")
    print("1. Xem lệnh chờ")
    print("2. Nhập lệnh")
    print("3. Xử lý lệnh")
    print("4. Đo so sánh với list")
    print("5. Thoát")


def show_pending_orders(line):
    """In danh sách các lệnh đang chờ và tổng số lệnh, tổng số tiền."""
    current = line.head
    while current is not None:
        order_code, account, amount = current.value
        print(f"{order_code} | {account} | {money(amount)}")
        current = current.next
    print(f"Tổng: {line.size} lệnh, {money(pending_total(line))}")


def handle_submit(line):
    """Nhận dữ liệu từ người dùng và thêm lệnh chuyển tiền mới."""
    account_text = input("Tài khoản nhận: ")
    amount_text = input("Số tiền: ")
    try:
        order_code, _, amount = submit(line, account_text, amount_text)
        print(f"Đã nhập {order_code}: {money(amount)}. Còn {line.size} lệnh chờ.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def handle_process(line):
    """Nhận số lượng k và xử lý tối đa k lệnh chờ theo thứ tự nhập."""
    k_text = input("Số lệnh cần xử lý: ")
    try:
        processed_orders = process(line, k_text)
        for order_code, _, amount in processed_orders:
            print(f"Đã xử lý {order_code}: {money(amount)}")
        print(f"Còn {line.size} lệnh chờ.")
    except ValueError as error:
        print(f"Lỗi: {error}")


def handle_benchmark():
    """Đo thời gian lấy hết phần tử và bộ nhớ mỗi phần tử giữa list và OrderLine."""
    rows = bench_drain(SIZES)
    print("n | pop(0) (ms) | remove_first (ms)")
    for size, list_ms, linked_ms in rows:
        print(f"{size} | {list_ms:.1f} | {linked_ms:.1f}")
    list_slot_bytes, node_bytes = memory_per_item()
    print(f"Bộ nhớ mỗi phần tử: list {list_slot_bytes:g} byte, node {node_bytes:g} byte")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-5; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    line = make_line()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-5): ").strip()
        except (EOFError, KeyboardInterrupt):
            print("Agribank cảm ơn quý khách!")
            break

        if choice == "1":
            show_pending_orders(line)
        elif choice == "2":
            handle_submit(line)
        elif choice == "3":
            handle_process(line)
        elif choice == "4":
            handle_benchmark()
        elif choice == "5":
            print("Agribank cảm ơn quý khách!")
            break
        else:
            print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.")


if __name__ == "__main__":
    main()
