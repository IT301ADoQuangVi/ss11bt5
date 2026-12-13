# Phân tích và thiết kế: MoMo Payment Queue

## 1. Cấu trúc dữ liệu

- `PaymentQueue.requests` là `collections.deque`: thêm cuối bằng `append()`, lấy đầu bằng `popleft()`.
- Mỗi yêu cầu là tuple `(mã, số điện thoại, số tiền)`. Bộ đếm `issued` nằm trong `PaymentQueue`, nên mã YC tăng liên tục kể cả khi yêu cầu đã được xử lý.
- `LinkedQueue` dùng node liên kết đơn, giữ `head`, `tail` và `_size`.

## 2. Input/Output và trường hợp biên

| Chức năng | Input | Output / xử lý lỗi |
|---|---|---|
| Xem hàng đợi | Đối tượng `PaymentQueue` | In từng yêu cầu theo FIFO và tổng số đang chờ; hàng rỗng in số lượng 0. |
| Gửi yêu cầu | Số điện thoại, số tiền dạng chuỗi | Kiểm tra điện thoại đúng 10 chữ số, bắt đầu bằng 0; tiền là số nguyên trong [1.000, 50.000.000]. Hợp lệ thì cấp mã YCxxxxx, thêm cuối deque. Sai thì ValueError với thông báo quy định, không thay đổi hàng đợi hoặc bộ đếm. |
| Xử lý k yêu cầu | Số nguyên dương k | Lấy tối đa k phần tử bằng `popleft()`, trả về list theo thứ tự gửi. Nếu k lớn hơn số đang chờ thì xử lý hết. k không hợp lệ báo `Số yêu cầu phải là số nguyên dương`; hàng rỗng báo `Không có yêu cầu đang chờ`. |
| Đo ba cách | Dãy kích thước n | Dựng sẵn list, LinkedQueue, deque trước khi bấm giờ; chỉ đo vòng lặp lấy hết phần tử. Trả về (n, ms list, ms linked, ms deque). |
| Đo bộ nhớ | n | Trả về `sys.getsizeof` của list và deque chứa n số nguyên; không cộng kích thước các số nguyên. |
| Thoát | Lựa chọn 5 | In `MoMo cảm ơn bạn!` và kết thúc. |

## 3. Luồng chương trình

1. Khởi tạo hàng đợi mẫu gồm bốn yêu cầu, mã từ YC00001 đến YC00004.
2. In menu và đọc lựa chọn.
3. Với lựa chọn 1, duyệt deque để hiển thị mà không xóa phần tử.
4. Với lựa chọn 2, đọc điện thoại và số tiền, gọi `submit`; dữ liệu sai được bắt và in thông báo, chương trình tiếp tục.
5. Với lựa chọn 3, đọc k, gọi `process`; hàm chỉ lấy từ đầu deque bằng `popleft`.
6. Với lựa chọn 4, đo ba cách tại n = 20.000, 40.000, 80.000 và đo bộ nhớ tại 80.000.
7. Với lựa chọn 5, in lời cảm ơn và thoát. Lựa chọn khác in thông báo menu không hợp lệ.

### Mã giả xử lý yêu cầu

```text
process(queue, k):
    nếu k không phải số nguyên dương: báo ValueError
    nếu queue rỗng: báo ValueError
    kết quả = []
    lặp min(k, số phần tử đang chờ) lần:
        lấy phần tử đầu bằng popleft()
        thêm vào kết quả
    trả kết quả
```

## 4. Độ phức tạp Big-O

Gọi n là số phần tử đang có trong hàng đợi.

| Thao tác | Một lần lấy đầu | Lấy hết n phần tử |
|---|---:|---:|
| List với `pop(0)` | O(n) do phải dời các phần tử còn lại | O(n²) |
| LinkedQueue với `dequeue()` | O(1) nhờ cập nhật head | O(n) |
| Deque với `popleft()` | O(1) trung bình | O(n) |

Thêm cuối vào deque và enqueue vào LinkedQueue đều O(1). List `pop(0)` càng chậm khi hàng đợi dài vì phải dịch chuyển các phần tử sau vị trí đầu.

## 5. Đo hiệu năng trên máy chạy

Chạy `python main.py`, chọn chức năng 4 để lấy số đo thực tế. Các giá trị thay đổi theo CPU, hệ điều hành, phiên bản Python và tải máy; không dùng số minh họa trong đề làm kết quả máy của mình.

| n | list.pop(0) (ms) | LinkedQueue (ms) | deque (ms) |
|---:|---:|---:|---:|
| 20.000 | 40,2 | 1,6 | 0,6 |
| 40.000 | 141,7 | 3,6 | 0,9 |
| 80.000 | 550,5 | 6,6 | 1,7 |

Số đo được lấy trong môi trường Python 3.13.5 (Linux). Khi n tăng gấp đôi, tỉ lệ thời gian theo từng khoảng 20.000 → 40.000 và 40.000 → 80.000 lần lượt là: list khoảng 3,52x và 3,88x; LinkedQueue khoảng 2,32x và 1,83x; deque khoảng 1,63x và 1,93x. List tiến gần xu hướng bốn lần, hai cách lấy đầu O(1) tiến gần xu hướng hai lần. Kết quả thực tế dao động theo CPU, phiên bản Python và tải hệ thống.

### Bộ nhớ

Đo bằng `sys.getsizeof` với 80.000 số nguyên trong môi trường Python 3.13.5: list **640.056 byte**, deque **660.760 byte**. Đây là bộ nhớ của cấu trúc chứa tham chiếu, không bao gồm bộ nhớ của từng đối tượng phần tử. Deque trong lần đo này lớn hơn list 20.704 byte.

## 6. So sánh và kết luận

- **List + pop(0):** cài đặt đơn giản nhưng mỗi lần lấy đầu phải dịch chuyển phần tử, tổng chi phí lấy hết là O(n²). Không phù hợp hàng chục nghìn yêu cầu.
- **LinkedQueue tự cài:** enqueue/dequeue O(1), chủ động kiểm soát cấu trúc và có thể học rõ cơ chế node. Đổi lại, mỗi phần tử cần node riêng cùng tham chiếu next; code và kiểm thử phức tạp hơn, dễ phát sinh lỗi liên kết hoặc cập nhật tail.
- **collections.deque:** append/popleft O(1), đã được Python tối ưu và kiểm thử rộng rãi, API ngắn gọn, ít mã cần bảo trì. Dung lượng thực tế cần đo bằng `sys.getsizeof`; deque có thể có phần overhead riêng so với list.

**Kết luận:** chọn `collections.deque` cho hàng đợi thanh toán MoMo. Nó đáp ứng FIFO, lấy đầu O(1), code gọn và giảm gánh nặng bảo trì. Không nên dùng list.pop(0) cho tải lớn; LinkedQueue là phương án có độ phức tạp phù hợp nhưng không đem lại lợi ích đủ rõ để tự duy trì khi deque đã có sẵn.
