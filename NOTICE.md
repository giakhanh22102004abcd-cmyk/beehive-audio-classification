# Giấy phép và ghi công

Tệp này nói rõ phần nào của kho dùng giấy phép nào, bạn được làm gì với từng phần, và phải ghi công ai. Văn bản pháp lý của giấy phép MIT nằm nguyên vẹn trong [LICENSE](LICENSE); tệp này chỉ giải thích và bổ sung, không thay thế nó.

## 1. Tóm tắt

| Phần | Giấy phép | Dùng thương mại | Điều kiện |
| :--- | :--- | :--- | :--- |
| Mã nguồn (`src/`, `scripts/`, `web/`, `tests/`) | MIT | Được | Giữ dòng bản quyền và văn bản giấy phép |
| Mô hình đã huấn luyện (`models/nghe_to/`) | MIT | Được | Như trên, và ghi công NU-Hive (mục 3) |
| Tài liệu, báo cáo, bảng số và hình (`README.md`, `docs/`, `reports/`) | MIT | Được | Như mã nguồn |
| Bản ghi mẫu và nhật ký bốn tổ trên trang web (`web/static/samples/`, `web/static/data/`) | CC0 1.0 | Được | Không có |
| Bộ giao diện (`web/static/assets/`) | MIT, của tác giả khác | Được | Giữ tệp `LICENSE-tasteskill.txt` |
| Dữ liệu tải về khi chạy (`data/raw/`), trọng số học sẵn (`models/pretrained/`) | Của từng nguồn (mục 3) | Tuỳ nguồn | Không nằm trong kho |

## 2. Giấy phép MIT nói gì, bằng lời thường

Bạn được dùng, sao chép, sửa, gộp, phát hành, phân phối và bán phần mềm này, kể cả trong sản phẩm đóng. Đổi lại có một điều kiện: mọi bản sao hay phần đáng kể của phần mềm phải kèm dòng bản quyền và văn bản giấy phép trong tệp `LICENSE`.

Phần mềm được cung cấp nguyên trạng, không có bảo hành. Tác giả không chịu trách nhiệm về thiệt hại phát sinh từ việc dùng nó. Đoạn này là diễn giải; khi có khác biệt, văn bản tiếng Anh trong `LICENSE` là bản có hiệu lực.

## 3. Phần của bên thứ ba

Những phần dưới đây không thuộc giấy phép MIT của kho và giữ điều khoản riêng.

| Phần | Nguồn | Giấy phép | Có trong kho |
| :--- | :--- | :--- | :--- |
| Âm thanh, số đo cảm biến trong tổ và thời tiết dùng để huấn luyện | Anna Yang, *Smart Bee Colony Monitor: Clips of Beehive Sounds*, Kaggle, `annajyang/beehive-sounds` | CC0 1.0 | Chỉ 29 đoạn mẫu một phút, phổ âm và nhật ký bốn tổ |
| Âm thanh và nhãn tay, chỉ dùng cho bước "có nghe thấy ong hay không" | Inês Nolasco, Emmanouil Benetos, *To bee or not to bee: an annotated dataset for beehive sound recognition*, Zenodo, [doi:10.5281/zenodo.1321278](https://doi.org/10.5281/zenodo.1321278) | CC BY 4.0 | Không |
| Ba tổ ghi bằng máy ESP32 năm 2026, chỉ dùng để chấm điểm | Bộ dữ liệu của Bulić (2026) | Không ghi giấy phép | Không. Không dùng để huấn luyện, không phân phối lại |
| Đoạn 2 giây của NU-Hive và TBON (4 tổ OSBH), bảng chú thích `TBON.h5`, chỉ dùng trong các lần thử 11 đến 13 | Kho ghép *Bee Together* (Bricout và cộng sự, 2024), Kaggle `augustin23/beetogether` | Chưa kiểm được giấy phép của kho ghép; phần NU-Hive gốc là CC BY 4.0 | Không. Không vào mô hình phát hành, không phân phối lại |
| Trọng số CNN14, chỉ dùng trong các phép so sánh | Qiuqiang Kong và cộng sự, *PANNs: Large-Scale Pretrained Audio Neural Networks for Audio Pattern Recognition*, Zenodo, [doi:10.5281/zenodo.3987831](https://doi.org/10.5281/zenodo.3987831) | CC BY 4.0 | Không, tải về khi chạy |
| Trọng số ImageNet tải qua `timm`, chỉ dùng trong các phép so sánh | timm, Hugging Face | Theo từng trọng số | Không, tải về khi chạy |
| Bộ giao diện: CSS, JS, hiệu ứng | tasteskill (Leonxlnx) | MIT, xem [LICENSE-tasteskill.txt](web/static/assets/LICENSE-tasteskill.txt) | Có |
| Phông chữ Epilogue và JetBrains Mono | Etcetera Type Co; JetBrains | SIL Open Font License 1.1 | Không, tải từ Google Fonts khi mở trang |

Mô hình trong `models/nghe_to/` do kho mã này huấn luyện trên bộ Smart Bee Colony Monitor. Bước "có ong hay không" học thêm từ NU-Hive, nên khi phân phối lại mô hình cần ghi công NU-Hive như dòng thứ hai của bảng. Mô hình phát hành không chứa CNN14 hay trọng số ImageNet.

## 4. Cách ghi công khi dùng lại

Khi dùng mã hoặc mô hình, giữ tệp `LICENSE` và ghi:

> Nghe Tổ (beehive-audio-classification), giấy phép MIT.
> https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification

Khi dùng kết quả trong bài viết hay báo cáo, xin nêu thêm hai bộ dữ liệu Smart Bee Colony Monitor và NU-Hive với tên tác giả như ở mục 3.

## 5. Lưu ý khi sử dụng

Nghe Tổ là công cụ hỗ trợ theo dõi, không thay cho việc mở tổ kiểm tra. Độ tin đã đo và các giới hạn được ghi trong [README](README.md#nói-thẳng-về-giới-hạn); kết quả đo trên bốn tổ và một trại ngoài, chưa được kiểm chứng ở quy mô lớn.

## 6. Tác giả

Đồ án gốc: môn DPL302, Khoa Trí tuệ nhân tạo, Trường Đại học FPT, cơ sở Đà Nẵng (Dang Gia Khanh, Nguyen Thanh Truong Tuan, Tran Tien Thinh). Bản này viết lại toàn bộ mã và làm lại thí nghiệm trên dữ liệu mới.
