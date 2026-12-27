# Trang web

> **Mục tiêu:** một trang tĩnh nghe và kết luận ngay trong trình duyệt, không gửi âm thanh đi đâu.\
> **Điểm nhấn:** thư mục `static/` là cả trang: chép lên đâu cũng chạy, không cần máy chủ, không cần Node.

| Chỗ | Là gì |
| --- | --- |
| [`static/`](static/) | Trang như người dùng tải về. `index.html` và `sw.js` do máy ghi ra, đừng sửa tay |
| [`page/`](page/) | Khuôn của hai tệp đó; con số trong khuôn là tên, không phải số |
| `build_page.py` | Đổ số đã đo vào khuôn: `python web/build_page.py` |
| `build_summary.py` | Tờ A4 tóm tắt để in |
| `server.py` | Máy chủ, chỉ khi muốn có API, hay muốn trạm cho cả nhà cùng xem sổ |
| `mo_trang.ps1` | Phần chạy phía sau `mo-trang.cmd` trên Windows |
| [`scene/`](scene/README.md) | Thùng ong và trại 3D, cùng phim giới thiệu |
| [`vorbis/`](vorbis/) | Bộ đọc tệp OGG cho iPhone đời cũ |

Tệp nào trong `static/` làm việc gì, và sửa xong thì soi lại bằng lệnh nào: [Vận hành, mục 6](../docs/quan_ly_van_hanh.md#6-chạy-lại-từ-đầu).
