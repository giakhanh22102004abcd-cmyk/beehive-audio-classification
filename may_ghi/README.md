# Chương trình cho máy ghi tự ráp

> **Mục tiêu:** một bo ESP32 tự thức dậy mỗi giờ, ghi năm phút vào thẻ nhớ, có Wi-Fi thì gửi về trạm.\
> **Điểm nhấn:** đã chạy trọn một tuần trong máy giả lập. **Nhóm chưa ráp chiếc nào thật.**

| Tệp | Làm gì |
| --- | --- |
| `main.py` | Chương trình nạp vào bo, chạy bằng MicroPython |
| `may-ghi.txt` | Cài đặt của một máy: tên tổ, giờ ghi, Wi-Fi. Sửa bằng Notepad, chép vào thẻ nhớ |
| `gia_lap.py` | Bo, micro, thẻ và đồng hồ giả, để thử chương trình mà không cần phần cứng |

Mua gì, nối dây nào, nạp chương trình ra sao: [Máy ghi tự ráp](../docs/may_ghi_tu_rap.md).
