# Sổ cải tiến Nghe Tổ

Mỗi ngày làm việc ghi một mục: hôm đó thử gì, đo được gì, sản phẩm đổi gì. Lần thử thua cũng ghi, vì nó cho biết hướng nào đã đóng. Số trong ngoặc là số thứ tự trong [nhật ký 33 lần thử](reports/nhat_ky_huan_luyen.md), nơi có đủ con số và lý do.

Thước đo dùng xuyên suốt là AUROC trên tổ và máy ghi mà mô hình chưa từng nghe; 0,5 là đoán mò. Mô hình đang phát hành: 2.0.0.

## 14/12/2026

**Sản phẩm: truy vết được từng lần phân tích.**

- Mỗi lần phân tích để lại một dòng ghi mô hình nào trả lời, nhận gì, từng bước mất bao lâu, kết luận gì và vì sao chưa chắc. Người dùng nhận một mã truy vết để tìm lại đúng lần đó. Không lưu âm thanh hay tên tệp. Mã nguồn: [trace.py](src/beehive/trace.py).
- Thêm trang số theo dõi (`/api/stats`) và công cụ đọc log [trace_report.py](scripts/trace_report.py). Bộ kiểm thử từ 74 lên 76.
- Viết [quy trình quản lý và vận hành](docs/quan_ly_van_hanh.md): sáu quy trình, giới hạn công cụ, điều kiện nhận một thay đổi, cách gỡ lỗi, quản lý log.
- Viết lại phần giấy phép cho rõ: [NOTICE.md](NOTICE.md) nói phần nào dùng giấy phép nào, được làm gì, ghi công ai; README có bảng tóm tắt.
- Cập nhật README theo kết quả mới: bảng bốn vòng thử gần nhất, giới hạn ở trại lạ, mục truy vết.

**Mô hình: bốn hướng mới, chưa hướng nào đủ điều kiện thay mô hình.**

- Chưng cất mô hình với 8 cách dạy trò (30): cách tốt nhất đạt 0,581, công thức đang dùng 0,605.
- Ghép 5 mô hình (31): hơn trên bộ gốc (0,677) nhưng ở trại ngoài chỉ 0,519 so với 0,660. Phép thử ở trại ngoài đã chặn một lần đổi sai.
- Độ to của tổ làm dấu hiệu mất chúa (32), ý từ một bài báo trên 3.285 tổ: không lặp lại được, 0,505.
- Cho mô hình nghe qua máy ghi giả lập (33): kết quả gần nhất từ trước tới nay, 0,700 so với 0,605, qua 4 trong 5 điều kiện đặt trước. Dừng ở điều kiện thứ năm (82 % so với 90 % cần có), nên chưa nhận. Sẽ chạy lại đúng luật này khi có thêm tổ.
- Lưu lại [ghi chú 15 nhóm tài liệu](reports/chung_cat/tai_lieu.md) và [33 quy tắc không được làm](reports/chung_cat/quy_tac.md) rút từ các lần thua.

## 09/12/2026

- Tìm được bộ dữ liệu mới nhất có nhãn ong chúa (Bulić 2026, máy ESP32) và đem mô hình ra chấm ở trại hoàn toàn mới này (18, 19): trong từng tổ đạt 0,66. Từ đây mọi thay đổi phải qua thêm phép thử ở trại ngoài.
- Thử thêm tổ từ bộ NU-Hive, đổi tiền xử lý, phổ điều biến, chuẩn hoá trong tổ, đổi mục tiêu học, đổi cách gộp điểm (20 đến 28): không cách nào hơn, giữ mô hình.
- Học trực tiếp độ lệch khỏi mốc của chính tổ (29): không vượt ngưỡng, giữ mô hình.

## 08/12/2026

- **Phát hành bản 2.** Bộ dữ liệu mới 118 giờ của 4 tổ, đặc trưng "độ dao động" bền với máy ghi lạ, mốc riêng của từng tổ. Điểm trên tổ chưa nghe từ 0,53 lên 0,78 khi dùng mốc của tổ (7).
- Phát hiện đặc trưng môi trường (nhiệt độ, độ ẩm) cho điểm 1,00 khi chia ngẫu nhiên nhưng 0,38 trên tổ chưa nghe, nên loại khỏi mô hình (3).
- **Ra mắt trang web Nghe Tổ** cho người nuôi ong: tải bản ghi, xem kết luận theo từng đoạn, sổ theo dõi hằng ngày của tổ.
- Vòng tìm kiếm thứ hai, 41 phương án (12): điểm chung tăng nhưng câu mất chúa tụt, nên không đổi.

## 07/12/2026

- Làm lại đồ án từ đầu. Bản 1 đạt độ đúng 0,82 khi chia ngẫu nhiên, nhưng 0 trên 35 khi để riêng phiên ghi (1). Đổi toàn bộ cách chấm sang tổ và máy ghi chưa từng nghe.
