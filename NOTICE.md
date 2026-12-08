# Ghi công và giấy phép bên thứ ba

Mã nguồn trong kho này dùng giấy phép MIT (tệp `LICENSE`). Những phần dưới đây **không** thuộc giấy phép MIT đó và giữ điều khoản riêng.

| Phần | Nguồn | Điều khoản |
|---|---|---|
| Âm thanh, số đo cảm biến trong tổ và thời tiết của bộ Smart Bee Colony Monitor (tải về `data/raw/`, không đưa vào kho) | Anna Yang, *Smart Bee Colony Monitor: Clips of Beehive Sounds*, Kaggle, `annajyang/beehive-sounds` | CC0 1.0 (phạm vi công cộng) |
| 29 đoạn mẫu một phút `web/static/samples/*.ogg`, phổ âm và nhật ký bốn tổ trong `web/static/data/` | Cắt và tính từ bộ Smart Bee Colony Monitor ở trên | CC0 1.0 |
| Âm thanh và nhãn tay NU-Hive (tải về `data/raw/`, không đưa vào kho; chỉ dùng để dạy bước "có nghe thấy ong hay không") | Inês Nolasco, Emmanouil Benetos, *To bee or not to bee: an annotated dataset for beehive sound recognition*, Zenodo, doi:10.5281/zenodo.1321278 | CC BY 4.0 |
| Trọng số CNN14 của PANNs (tải về `models/pretrained/` khi chạy, không đưa vào kho; chỉ dùng trong phép so sánh, không nằm trong mô hình của ứng dụng) | Qiuqiang Kong và cộng sự, *PANNs: Large-Scale Pretrained Audio Neural Networks for Audio Pattern Recognition*, Zenodo, doi:10.5281/zenodo.3987831 | CC BY 4.0 |
| Trọng số ImageNet của các mạng tải qua `timm` khi chạy (chỉ dùng trong phép so sánh) | timm, Hugging Face | Theo giấy phép của từng trọng số |
| Bộ giao diện `web/static/assets/` (CSS, JS, hiệu ứng) | tasteskill (Leonxlnx) | MIT, xem `web/static/assets/LICENSE-tasteskill.txt` |
| Phông chữ Epilogue và JetBrains Mono (tải từ Google Fonts khi mở trang) | Etcetera Type Co; JetBrains | SIL Open Font License 1.1 |

Mô hình trong `models/nghe_to/` do kho mã này huấn luyện trên bộ Smart Bee Colony Monitor (bước "có ong hay không" dùng thêm NU-Hive, ghi nguồn như trên).

Đồ án gốc: môn DPL302, Trường Đại học FPT, cơ sở Đà Nẵng (Dang Gia Khanh, Nguyen Thanh Truong Tuan, Tran Tien Thinh). Bản này viết lại toàn bộ mã và làm lại thí nghiệm trên dữ liệu mới.
