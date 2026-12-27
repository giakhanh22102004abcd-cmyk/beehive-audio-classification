# Phần lõi: gói `beehive`

> **Mục tiêu:** mọi phép tính của dự án nằm một chỗ, để trang, trạm, máy chủ và các phép thử cùng dùng.\
> **Điểm nhấn:** trạm và máy chủ chỉ cần `light.py` với numpy. Torch, scikit-learn và LightGBM chỉ cần khi học lại.

**Nghe và kết luận**

| Tệp | Làm gì |
| --- | --- |
| `audio.py` | Đọc tệp âm thanh, đưa về 8 kHz một kênh |
| `features.py`, `env.py` | Đặc trưng của một đoạn 5 giây; của cảm biến và thời tiết |
| `inference.py` | Phân tích một bản ghi: từng đoạn, cả bản, rồi việc nên làm |
| `light.py` | Mô hình phát hành chạy bằng riêng numpy |
| `explain.py` | Vì sao đèn đổi màu: dải tiếng nào, năm giây nào |
| `hush.py` | Tổ gần như im tiếng: so độ to với chính tổ đó lúc khỏe |
| `misleads.py` | Cái gì làm đèn sai, cái gì không; hình và trang cùng lấy từ đây |

**Ở trại**

| Tệp | Làm gì |
| --- | --- |
| `station.py` | Trạm: nghe mọi tổ, biết lúc nào nhắn, lúc nào im |
| `keeper.py` | Lời nói với người nuôi; trang và tin nhắn cùng lấy chữ từ đây |
| `ways.py` | Đường tới điện thoại: ntfy, Telegram, Zalo |
| `openings.py` | Mở tổ thấy gì, ngày hẹn xem lại |
| `door.py` | Mã số vào sổ của trại |
| `micro.py`, `awake.py`, `alone.py` | Thu tiếng từ micro cắm vào máy; giữ cho máy đừng ngủ; mỗi trại chỉ một trạm |
| `trace.py` | Mỗi lần phân tích một dòng nhật ký, để tìm lại được |

**Học và chấm**

| Tệp | Làm gì |
| --- | --- |
| `config.py` | Đường dẫn và hằng số chung |
| `datasets.py`, `store.py`, `download.py` | Bảng bản ghi, kho âm thanh nén gọn, tải và kiểm tệp gốc |
| `protocols.py` | Năm cách chia dữ liệu, từ dễ tới khó |
| `ml.py`, `deep.py`, `embed.py` | Mô hình máy học, mạng học sâu, bộ mã hóa có sẵn |
| `evaluation.py`, `experiment.py` | Thước đo, khoảng tin cậy, chấm lại từng giờ; phần dùng chung của các phép thử |
