# Lệnh chạy

> **Mục tiêu:** từ âm thanh gốc tới trang web, mỗi bước một lệnh, chạy theo số.\
> **Điểm nhấn:** muốn tự kiểm các con số đã công bố thì chỉ cần `python scripts/check_report.py`: 5 giây, không cần cài gì, không cần âm thanh.

**Làm lại từ đầu, theo thứ tự.** Cần âm thanh gốc và vài giờ máy; đủ điều kiện và thời gian từng bước ở [Vận hành, mục 6](../docs/quan_ly_van_hanh.md#6-chạy-lại-từ-đầu).

| Lệnh | Làm gì |
| --- | --- |
| `download_kaggle.py`, `download_nuhive.py` | Tải hai bộ âm thanh gốc, tải tiếp được khi đứt mạng |
| `01_build_store.py` | Dồn mọi bản ghi về một kho nhỏ, 8 kHz |
| `02_features.py` | Đo 322 đặc trưng cho từng đoạn 5 giây, thêm hai bộ mã hóa có sẵn để so |
| `03_ml.py`, `04_deep.py` | Thử các mô hình máy học và mạng học sâu, tổ đem chấm luôn được giấu |
| `05_analysis.py` | Từ dự đoán ra các con số được công bố |
| `06_export.py` | Học trên toàn bộ dữ liệu, ghi ra mô hình phát hành |
| `07_web_data.py`, `09_web_model.py` | Dữ liệu và mô hình cho trang web |
| `08_figures.py` | Vẽ lại mọi hình trong báo cáo |
| `10_why.py` | Máy dựa vào dải tiếng nào, lý do ấy đáng tin tới đâu |

**Kiểm lại**

| Lệnh | Làm gì |
| --- | --- |
| `check_report.py` | Tính lại mọi con số chính từ điểm từng giờ |
| `check_training.py` | Học lại ở cả ba phép thử khó rồi so với báo cáo; không cần âm thanh |
| `summarize_auroc.py` | Đọc nhanh kết quả ba cách chia, không cần thư viện |
| `thu_tron_duong.py` | Cả đường từ micro tới tin nhắn trên một máy tính, không cần phần cứng |

**Dùng ở trại**

| Lệnh | Làm gì |
| --- | --- |
| `mo_tram.py` | Đặt trạm bằng ba câu hỏi rồi chạy. Trên Windows thì bấm đúp `mo-tram.cmd` |
| `tram.py` | [Trạm ở trại](../docs/tram_o_trai.md): nghe mọi tổ, tự nhắn điện thoại |
| `ghi_tieng.py` | Ghi tiếng từ các micro cắm vào chính máy này |
| `field_report.py` | [Chấm đèn ở một trại thật](../docs/thu_o_trai.md) theo luật viết sẵn |
| `trace_report.py` | Đọc nhật ký suy luận: số cần theo dõi, hay một lần phân tích theo mã |

[`experiments/`](experiments/) giữ các phép thử, mỗi vòng một tệp `roundN_….py` với luật nhận hay bỏ viết ở đầu tệp. Vòng nào hỏi gì, ra sao: [nhật ký từng vòng](../reports/chung_cat/nhat_ky_chung_cat.md). `_bootstrap.py` chỉ giúp các lệnh trên tìm thấy thư mục `src/`.
