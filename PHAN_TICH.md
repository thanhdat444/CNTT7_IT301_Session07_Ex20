# Phân tích và thiết kế: nút "Hoàn tác"

## 1. Input / Output

| Chức năng | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `add_song(code, title)` | `code`: `str` (xóa khoảng trắng hai đầu, viết hoa)<br>`title`: `str` (xóa khoảng trắng hai đầu) | `"Đã thêm: <MÃ> - <TÊN>"` | - Bẫy 1 (bài đã tồn tại): `"Bài <MÃ> đã có trong danh sách phát."`, không ghi nhật ký |
| `remove_song(code)` | `code`: `str` (xóa khoảng trắng hai đầu, viết hoa) | `"Đã bỏ: <MÃ> - <TÊN>"` | - Bẫy 1 (không tìm thấy bài): `"Không tìm thấy bài <MÃ> trong danh sách phát."`, không ghi nhật ký |
| `undo()` | Không có | - Hoàn tác thêm: `"Đã hoàn tác thêm: <MÃ> - <TÊN>"`<br>- Hoàn tác bỏ: `"Đã hoàn tác bỏ: <MÃ> - <TÊN> (về vị trí <VỊ_TRÍ>)"` | - Bẫy 2 (bài ở đầu/giữa/cuối): trả về đúng vị trí cũ, sửa `head`/`tail` chuẩn<br>- Bẫy 3 (hết thao tác): `"Không còn thao tác nào để hoàn tác."`<br>- Bẫy 4 (vượt `limit`): chỉ hoàn tác được tối đa `limit` thao tác gần nhất, sau đó báo hết thao tác<br>- Bẫy 5 (đan xen): hoàn tác đúng thứ tự ngược lại |
| `to_lines()` | Không có | `list[str]` dạng `["1. <MÃ> - <TÊN>", ...]` | - Danh sách trống: `["Danh sách phát đang trống."]` |

## 2. Thiết kế nhật ký thao tác

| Câu hỏi thiết kế | Quyết định | Lý do |
|---|---|---|
| Mỗi thao tác ghi những thông tin gì? | `action` (`"add"` / `"remove"`), `song_value` (`"MÃ - TÊN"`), `position` (vị trí tính từ 1) | Đủ thông tin để đảo lại cả hai thao tác và ghép thông báo trả về đúng từng chữ |
| Các thao tác nối với nhau thế nào? | Danh sách liên kết đôi (`_HistoryNode` có `prev`, `next`), giữ `_log_head`, `_log_tail`, `_log_size` | Không dùng cấu trúc có sẵn của Python, vừa thêm/lấy ở đầu vừa bỏ phần tử ở cuối đều $O(1)$ |
| Thao tác mới thêm ở đầu nào, lấy ra ở đầu nào? | Đều ở đầu (`_log_head`) | Thao tác mới nhất cần lấy ra trước (LIFO) và thao tác ở `_log_head` thêm/xóa mất $O(1)$ |
| Bỏ thao tác cũ nhất thế nào khi vượt `limit`? | Khi `_log_size > limit`, chuyển `_log_tail` về `_log_tail.prev` và ngắt liên kết `next` của nó | Nhờ liên kết đôi nên bỏ node cũ nhất ở cuối chỉ mất $O(1)$ |

**Hình vẽ nhật ký sau ba thao tác ở bẫy 5** (`limit = 5`, ban đầu đã có 3 lần thêm `ZM001`, `ZM002`, `ZM003`; sau đó bỏ `ZM002`, thêm `ZM004`, bỏ `ZM001` nên lần thêm `ZM001` cũ nhất bị đẩy ra khỏi cuối nhật ký):

```text
_log_head                                                                           _log_tail
   v                                                                                   v
[remove | ZM001 | vt=1] <-> [add | ZM004 | vt=3] <-> [remove | ZM002 | vt=2] <-> [add | ZM003 | vt=3] <-> [add | ZM002 | vt=2] -> None
```

## 3. Hai phương án trả bài về chỗ cũ

| | Phương án 1: Ghi vị trí (`position`) | Phương án 2: Ghi mã bài đứng trước (`prev_code`) |
|---|---|---|
| Thông tin phải ghi | Số nguyên `position` (tính từ 1) | Chuỗi `prev_code` (hoặc `None` nếu từng đứng đầu) |
| Cách đưa bài về chỗ cũ | Nếu `position == 1`, chèn vào `head`; ngược lại đi `position - 2` bước tới `prev` rồi chèn sau `prev`, cập nhật `tail` nếu ở cuối | Nếu `prev_code is None`, chèn vào `head`; ngược lại duyệt tìm node mang `prev_code` rồi chèn ngay sau nó, cập nhật `tail` nếu ở cuối |
| Chi phí | $O(n)$ | $O(n)$ |
| Trường hợp dễ sai | Nhầm chỉ số 0 với 1, hoặc quên cập nhật `head`/`tail` khi chèn ở đầu/cuối | Phải so sánh chuỗi khi duyệt và vẫn phải đếm thêm bước mới biết số vị trí để in ra thông báo |

**Phương án được chọn và lý do:**
Chọn **Phương án 1 (ghi `position`)** vì thao tác chèn chỉ cần đếm bước đơn giản, không cần tách/so sánh chuỗi, và có sẵn luôn số `position` để trả về thông báo `"(về vị trí ...)"`.

**Vì sao phương án này vẫn đúng khi hoàn tác nhiều thao tác đan xen:**
Vì `undo` luôn xử lý các thao tác theo thứ tự **ngược lại hoàn toàn** (vào sau ra trước). Ngay trước thời điểm hoàn tác một thao tác bỏ ở vị trí `position`, mọi thao tác diễn ra sau nó đều đã được hoàn tác xong, nên danh sách phát lúc này quay về đúng trạng thái ngay sau khi bài đó bị bỏ. Do đó, chèn bài trở lại đúng `position` chắc chắn đưa nó về vị trí ban đầu.

## 4. Mã giả của `undo`

```text
hàm undo():
    entry = pop_log()
    nếu entry == None:
        trả về "Không còn thao tác nào để hoàn tác."

    nếu entry.action == "add":
        gỡ node cuối (tail) khỏi danh sách phát, cập nhật head, tail, size -= 1
        đẩy ("add", entry.song_value, entry.position) vào ngăn xếp redo
        trả về "Đã hoàn tác thêm: " + entry.song_value

    nếu entry.action == "remove":
        tạo new_node(entry.song_value)
        nếu entry.position == 1 hoặc head == None:
            new_node.next = head
            head = new_node
            nếu tail == None: tail = new_node
        ngược lại:
            prev = head
            lặp (entry.position - 2) lần:
                prev = prev.next
            new_node.next = prev.next
            prev.next = new_node
            nếu new_node.next == None: tail = new_node
        size += 1
        đẩy ("remove", entry.song_value, entry.position) vào ngăn xếp redo
        trả về "Đã hoàn tác bỏ: " + entry.song_value + " (về vị trí " + entry.position + ")"
```

## 5. Big-O thời gian

| Việc | Big-O | Lý do |
|---|---|---|
| `add_song` | $O(n)$ | Phải duyệt tối đa $n$ bài để kiểm tra trùng mã; thêm vào `tail` là $O(1)$ |
| `remove_song` | $O(n)$ | Duyệt tìm bài cần bỏ trong tối đa $n$ node |
| `undo` | $O(n)$ | Hoàn tác thêm phải tìm node trước `tail`; hoàn tác bỏ phải đi tới `position - 1` |
| `to_lines` | $O(n)$ | Duyệt qua toàn bộ $n$ bài để tạo danh sách chuỗi hiển thị |
| Ghi một thao tác vào nhật ký | $O(1)$ | Chèn trực tiếp vào đầu `_log_head` |
| Lấy thao tác gần nhất | $O(1)$ | Gỡ trực tiếp node ở đầu `_log_head` |
| Bỏ thao tác cũ nhất | $O(1)$ | Gỡ trực tiếp node ở cuối `_log_tail` nhờ liên kết đôi |

## Nghiên cứu mở rộng

**Stack là gì, push và pop, vì sao hoàn tác dùng stack; nhật ký của tôi khác stack thuần túy ở điểm:**
- **Stack (ngăn xếp)** là cấu trúc dữ liệu hoạt động theo nguyên tắc **LIFO** (Last In, First Out — vào sau ra trước). Hai thao tác chính là `push` (đẩy phần tử mới lên đỉnh) và `pop` (lấy phần tử ở đỉnh ra).
- Chức năng Hoàn tác dùng stack vì thao tác vừa làm gần nhất luôn phải là thao tác bị đảo lại đầu tiên.
- **Điểm khác biệt:** Stack thuần túy chỉ cho phép thêm/lấy ở **một đầu (đỉnh)** và không giới hạn sức chứa. Nhật ký trong bài có giới hạn `limit`, nên khi đầy phải xóa phần tử cũ nhất ở **đáy** — do đó phải dùng danh sách liên kết đôi để giữ được độ phức tạp $O(1)$ ở cả hai đầu.

**Thiết kế nút "Làm lại" (`redo`):**
- **Cấu trúc cần thêm:** Một ngăn xếp liên kết đơn `_redo_head` lưu các thao tác vừa bị hoàn tác.
- **Thay đổi trong `undo`:** Sau khi hoàn tác một thao tác từ nhật ký, đẩy thao tác đó sang `_redo_head` trước khi trả về.
- **Khi có thao tác mới (`add_song` hoặc `remove_song` thành công):** Xóa rỗng `_redo_head = None`, vì nhánh lịch sử cũ không thể làm lại sau khi người dùng đã chỉnh sửa theo hướng mới.

**Mã giả của `redo`:**
```text
hàm redo():
    entry = pop_redo()
    nếu entry == None:
        trả về "Không còn thao tác nào để làm lại."

    nếu entry.action == "add":
        thêm entry.song_value vào cuối danh sách phát
        push_log("add", entry.song_value, size)
        trả về "Đã làm lại thêm: " + entry.song_value

    nếu entry.action == "remove":
        gỡ bài có mã trong entry.song_value khỏi danh sách phát
        push_log("remove", entry.song_value, entry.position)
        trả về "Đã làm lại bỏ: " + entry.song_value
```

**Một ứng dụng có hoàn tác và một thao tác không hoàn tác được:**
Trong **Gmail** (hoặc trình soạn thảo email), người dùng có thể bấm **Hoàn tác** ngay sau khi xóa nhầm thư hoặc vừa bấm Gửi (trong vài giây chờ), nhưng thao tác **Xóa vĩnh viễn** trong mục Thùng rác thì không thể hoàn tác vì dữ liệu đã bị xóa khỏi máy chủ.

**Nguồn đã đọc:**
1. Wikipedia — *Stack (abstract data type)* & *Undo*: https://en.wikipedia.org/wiki/Stack_(abstract_data_type)
2. GeeksforGeeks — *Implement Undo and Redo features of a Text Editor*: https://www.geeksforgeeks.org/dsa/implement-undo-and-redo-features-of-a-text-editor/
