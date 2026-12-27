# Dữ liệu

> **Mục tiêu:** đủ để tính lại kết quả ngay sau khi tải kho về, mà không phải tải 24 GB âm thanh.\
> **Điểm nhấn:** trong kho chỉ có đặc trưng đã đo của bốn tổ, không có âm thanh gốc.

| Chỗ | Có sẵn trong kho | Là gì |
| --- | --- | --- |
| `features/sbcm_recordings.csv` | Có | Mỗi bản ghi một dòng: tổ nào, giờ nào, chúa ra sao, cảm biến |
| `features/sbcm_clips_motion.npz` | Có | Đặc trưng của từng phút; `python scripts/check_training.py` học lại từ đây |
| `raw/`, `processed/`, `tmp/`, `traces/` | Không | Âm thanh tải về, kho nén gọn, tệp tạm, nhật ký suy luận: các lệnh tự tạo khi cần |

Âm thanh gốc của ai, giấy phép gì, ghi công thế nào: [NOTICE.md](../NOTICE.md). Tải về bằng lệnh nào: [Lệnh chạy](../scripts/README.md).
