"""Nghiệp vụ hàng đợi yêu cầu thanh toán của ví MoMo."""
import sys
import time
from collections import deque


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class LinkedQueue:
    """Có sẵn. Hàng đợi liên kết của Session 09."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def enqueue(self, value):
        """Có sẵn."""
        node = Node(value)
        if self.tail is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node
        self._size += 1

    def dequeue(self):
        """Có sẵn. Rỗng báo IndexError("hàng đợi rỗng")."""
        if self.head is None:
            raise IndexError("hàng đợi rỗng")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        self._size -= 1
        return value


class PaymentQueue:
    """Có sẵn. Hàng đợi yêu cầu (requests là deque) và số yêu cầu đã cấp mã."""

    def __init__(self):
        self.requests = deque()
        self.issued = 0


def money(value):
    """Có sẵn. 150000 -> "150.000đ"."""
    return f"{value:,}".replace(",", ".") + "đ"


def submit(queue, phone_text, amount_text):
    """Kiểm tra và thêm yêu cầu thanh toán vào cuối deque."""
    phone = str(phone_text).strip()
    if len(phone) != 10 or not phone.isdigit() or not phone.startswith("0"):
        raise ValueError("Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0")

    amount_value = str(amount_text).strip()
    if not amount_value.isdigit():
        raise ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")
    amount = int(amount_value)
    if not 1000 <= amount <= 50000000:
        raise ValueError("Số tiền phải là số nguyên từ 1.000 đến 50.000.000")

    queue.issued += 1
    request = (f"YC{queue.issued:05d}", phone, amount)
    queue.requests.append(request)
    return request


def make_queue():
    """Có sẵn. Hàng đợi mẫu 4 yêu cầu."""
    queue = PaymentQueue()
    for phone, amount in [("0901112223", "150000"), ("0934556677", "2500000"), ("0987001122", "45000"), ("0909090909", "800000")]:
        submit(queue, phone, amount)
    return queue


def process(queue, k_text):
    """Lấy tối đa k yêu cầu ở đầu deque theo đúng thứ tự FIFO."""
    value = str(k_text).strip()
    if not value.isdigit() or not value or int(value) <= 0:
        raise ValueError("Số yêu cầu phải là số nguyên dương")
    count = int(value)
    if not queue.requests:
        raise ValueError("Không có yêu cầu đang chờ")

    completed = []
    for _ in range(min(count, len(queue.requests))):
        completed.append(queue.requests.popleft())
    return completed


def bench_drain(sizes):
    """Đo riêng thời gian lấy hết từng hàng đợi đã được dựng sẵn."""
    results = []
    for n in sizes:
        values = list(range(n))

        list_queue = values.copy()
        linked_queue = LinkedQueue()
        deque_queue = deque(values)
        for value in values:
            linked_queue.enqueue(value)

        start = time.perf_counter()
        while list_queue:
            list_queue.pop(0)
        list_ms = (time.perf_counter() - start) * 1000

        start = time.perf_counter()
        while linked_queue.head is not None:
            linked_queue.dequeue()
        linked_ms = (time.perf_counter() - start) * 1000

        start = time.perf_counter()
        while deque_queue:
            deque_queue.popleft()
        deque_ms = (time.perf_counter() - start) * 1000

        results.append((n, list_ms, linked_ms, deque_ms))
    return results


def memory_report(n):
    """Trả về kích thước cấu trúc list và deque, không tính kích thước phần tử."""
    return sys.getsizeof(list(range(n))), sys.getsizeof(deque(range(n)))
