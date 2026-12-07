"""Danh sách phát có nút Hoàn tác: danh sách liên kết đơn cho các bài, và một nhật ký thao tác do bạn tự thiết kế."""


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class _HistoryNode:
    """Node trong nhật ký thao tác (danh sách liên kết đôi để thêm/lấy đầu và bỏ cuối đều O(1))."""

    def __init__(self, action, song_value, position, prev=None, next=None):
        self.action = action          # "add" hoặc "remove"
        self.song_value = song_value  # "MÃ_BÀI - TÊN_BÀI"
        self.position = position      # vị trí tính từ 1
        self.prev = prev
        self.next = next


class UndoablePlaylist:
    def __init__(self, limit=3):
        self.head = None       # bài đầu danh sách phát
        self.tail = None       # bài cuối danh sách phát
        self.size = 0          # số bài
        self.limit = limit     # số thao tác gần nhất còn hoàn tác được
        # Nhật ký thao tác dùng danh sách liên kết đôi
        self._log_head = None
        self._log_tail = None
        self._log_size = 0
        # Ngăn xếp làm lại (redo) dùng danh sách liên kết đơn
        self._redo_head = None

    def _push_log(self, action, song_value, position):
        """Ghi một thao tác mới vào đầu nhật ký; nếu vượt limit thì bỏ thao tác cũ nhất ở cuối."""
        if self.limit <= 0:
            return
        node = _HistoryNode(action, song_value, position, prev=None, next=self._log_head)
        if self._log_head is not None:
            self._log_head.prev = node
        else:
            self._log_tail = node
        self._log_head = node
        self._log_size += 1

        if self._log_size > self.limit:
            # Bỏ node cũ nhất ở cuối nhật ký
            oldest = self._log_tail
            self._log_tail = oldest.prev
            if self._log_tail is not None:
                self._log_tail.next = None
            else:
                self._log_head = None
            self._log_size -= 1

    def _pop_log(self):
        """Lấy và gỡ thao tác gần nhất ở đầu nhật ký."""
        if self._log_head is None:
            return None
        node = self._log_head
        self._log_head = node.next
        if self._log_head is not None:
            self._log_head.prev = None
        else:
            self._log_tail = None
        self._log_size -= 1
        return node

    def _push_redo(self, action, song_value, position):
        """Đẩy thao tác vừa hoàn tác vào đầu ngăn xếp redo."""
        self._redo_head = _HistoryNode(action, song_value, position, next=self._redo_head)

    def _pop_redo(self):
        """Lấy thao tác ở đỉnh ngăn xếp redo."""
        if self._redo_head is None:
            return None
        node = self._redo_head
        self._redo_head = node.next
        return node

    def _append_node(self, song_value):
        """Thêm một bài vào cuối danh sách phát và cập nhật head, tail, size."""
        new_node = Node(song_value)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def _remove_tail_node(self):
        """Gỡ bài cuối danh sách phát và cập nhật head, tail, size."""
        if self.head is None:
            return
        if self.head is self.tail:
            self.head = None
            self.tail = None
        else:
            prev = self.head
            while prev.next is not self.tail:
                prev = prev.next
            prev.next = None
            self.tail = prev
        self.size -= 1

    def _insert_at(self, song_value, position):
        """Chèn bài vào đúng vị trí (tính từ 1) và cập nhật head, tail, size."""
        new_node = Node(song_value)
        if position <= 1 or self.head is None:
            new_node.next = self.head
            self.head = new_node
            if self.tail is None:
                self.tail = new_node
        else:
            prev = self.head
            for _ in range(position - 2):
                if prev.next is None:
                    break
                prev = prev.next
            new_node.next = prev.next
            prev.next = new_node
            if new_node.next is None:
                self.tail = new_node
        self.size += 1

    def _remove_by_code(self, code):
        """Tìm và gỡ bài có mã code; trả về (song_value, position) hoặc (None, 0)."""
        prev = None
        current = self.head
        position = 1
        while current is not None:
            current_code = current.value.split(" - ", 1)[0]
            if current_code == code:
                if prev is None:
                    # Gỡ bài ở đầu danh sách
                    self.head = current.next
                    if self.head is None:
                        self.tail = None
                else:
                    # Gỡ bài ở giữa hoặc cuối danh sách
                    prev.next = current.next
                    if current is self.tail:
                        self.tail = prev
                self.size -= 1
                return current.value, position
            prev = current
            current = current.next
            position += 1
        return None, 0

    def add_song(self, code, title):
        """Thêm một bài vào cuối danh sách phát. Trả về thông báo (xem đề, mục 2.1)."""
        clean_code = code.strip().upper()
        clean_title = title.strip()

        current = self.head
        while current is not None:
            if current.value.split(" - ", 1)[0] == clean_code:
                return f"Bài {clean_code} đã có trong danh sách phát."
            current = current.next

        song_value = f"{clean_code} - {clean_title}"
        self._append_node(song_value)
        self._push_log("add", song_value, self.size)
        self._redo_head = None  # Thao tác mới xóa lịch sử redo
        return f"Đã thêm: {song_value}"

    def remove_song(self, code):
        """Bỏ bài có mã code. Trả về thông báo (xem đề, mục 2.2)."""
        clean_code = code.strip().upper()
        song_value, position = self._remove_by_code(clean_code)
        if song_value is None:
            return f"Không tìm thấy bài {clean_code} trong danh sách phát."

        self._push_log("remove", song_value, position)
        self._redo_head = None  # Thao tác mới xóa lịch sử redo
        return f"Đã bỏ: {song_value}"

    def undo(self):
        """Hoàn tác thao tác gần nhất còn trong nhật ký. Trả về thông báo (xem đề, mục 2.3)."""
        entry = self._pop_log()
        if entry is None:
            return "Không còn thao tác nào để hoàn tác."

        if entry.action == "add":
            self._remove_tail_node()
            self._push_redo("add", entry.song_value, entry.position)
            return f"Đã hoàn tác thêm: {entry.song_value}"

        self._insert_at(entry.song_value, entry.position)
        self._push_redo("remove", entry.song_value, entry.position)
        return f"Đã hoàn tác bỏ: {entry.song_value} (về vị trí {entry.position})"

    def redo(self):
        """Làm lại thao tác vừa hoàn tác gần nhất (tính năng mở rộng)."""
        entry = self._pop_redo()
        if entry is None:
            return "Không còn thao tác nào để làm lại."

        if entry.action == "add":
            self._append_node(entry.song_value)
            self._push_log("add", entry.song_value, self.size)
            return f"Đã làm lại thêm: {entry.song_value}"

        code = entry.song_value.split(" - ", 1)[0]
        self._remove_by_code(code)
        self._push_log("remove", entry.song_value, entry.position)
        return f"Đã làm lại bỏ: {entry.song_value}"

    def to_lines(self):
        """Trả về list các dòng hiển thị danh sách phát (xem đề, mục 2.4)."""
        if self.head is None:
            return ["Danh sách phát đang trống."]

        lines = []
        current = self.head
        index = 1
        while current is not None:
            lines.append(f"{index}. {current.value}")
            current = current.next
            index += 1
        return lines


if __name__ == "__main__":
    playlist = UndoablePlaylist(limit=3)
    print(playlist.undo())
    print(playlist.add_song("ZM001", "Bình minh trên phố"))
    print(playlist.add_song("  zm002 ", " Mưa đêm "))
    print(playlist.add_song("ZM003", "Đường về nhà"))
    print(playlist.add_song("zm001", "Bình minh trên phố"))
    print(playlist.remove_song("ZM999"))
    print(playlist.remove_song("zm001"))
    print(playlist.undo())
    for line in playlist.to_lines():
        print(line)
    print(playlist.undo())
    print(playlist.add_song("ZM004", "Phố cũ"))
    print(playlist.remove_song("ZM004"))
    print(playlist.undo())
    print(playlist.undo())
    print(playlist.undo())
    print(playlist.undo())
    for line in playlist.to_lines():
        print(line)
    print("Số bài:", playlist.size, "| bài cuối:", playlist.tail.value)
