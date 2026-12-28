# Giấy phép và ghi công

> **Mục tiêu:** cho biết phần nào của kho dùng giấy phép nào, bạn được làm gì, và phải ghi công ai.\
> **Điểm nhấn:** mã, mô hình và tài liệu của nhóm theo MIT. Âm thanh mẫu là CC0. Khi phân phối lại mô hình, ghi công thêm NU-Hive.

Văn bản pháp lý của giấy phép MIT nằm nguyên vẹn trong [LICENSE](LICENSE); tệp này chỉ giải thích và bổ sung, không thay thế nó.

## 1. Tóm tắt

> **Mục tiêu:** tìm phần bạn định dùng, đọc đúng một dòng.\
> **Điểm nhấn:** mọi phần của nhóm trong kho đều dùng thương mại được.

| Phần | Giấy phép | Điều kiện |
| :--- | :--- | :--- |
| Mã nguồn (`src/`, `scripts/`, `web/`, `tests/`) | MIT | Giữ dòng bản quyền và văn bản giấy phép |
| Mô hình (`models/nghe_to/`, `web/static/model/`) | MIT | Như trên, và ghi công NU-Hive (mục 3) |
| Tài liệu, báo cáo, bảng số, hình (`README.md`, `docs/`, `reports/`) | MIT | Như mã nguồn. Riêng các bảng `round15_urban_*` và `round17_*` tính từ UrBAN: ghi công thêm UrBAN |
| Đặc trưng của bốn tổ (`data/features/`), điểm từng giờ (`reports/predictions/`) | MIT; tính từ dữ liệu CC0 1.0 | Như mã nguồn |
| Bản ghi mẫu và sổ bốn tổ trên trang web (`web/static/samples/`, `web/static/data/`) | CC0 1.0 | Không có. Riêng `new_farm.json` là điểm tính từ UrBAN: ghi công UrBAN |
| Thùng ong 3D (`web/scene/`, `web/static/hive/`) | MIT. Riêng `hive3d.js` gói kèm hai thư viện MIT của tác giả khác | Như mã nguồn, và giữ tệp `LICENSE-3d.txt` cạnh `hive3d.js` |
| Phông chữ (`web/static/fonts/`) | SIL Open Font License 1.1 | Giữ tệp giấy phép cạnh phông chữ, không bán riêng phông |
| Dữ liệu tải về khi chạy (`data/raw/`), trọng số học sẵn (`models/pretrained/`) | Của từng nguồn (mục 3) | Không nằm trong kho |

## 2. Giấy phép MIT nói gì, bằng lời thường

> **Mục tiêu:** hiểu trong ba câu.\
> **Điểm nhấn:** được dùng, sửa, bán; chỉ cần giữ dòng bản quyền.

Bạn được dùng, sao chép, sửa, gộp, phát hành, phân phối và bán phần mềm này, kể cả trong sản phẩm đóng. Đổi lại, mọi bản sao hay phần đáng kể của phần mềm phải kèm dòng bản quyền và văn bản giấy phép trong tệp `LICENSE`. Phần mềm được cung cấp nguyên trạng, không có bảo hành.

Đoạn này là diễn giải; khi có khác biệt, văn bản tiếng Anh trong `LICENSE` là bản có hiệu lực.

## 3. Phần của bên thứ ba

> **Mục tiêu:** ghi đúng nguồn của mọi thứ không do nhóm làm ra.\
> **Điểm nhấn:** hai nguồn không rõ giấy phép (Bulić, Bee Together) không vào mô hình và không được phân phối lại.

| Phần | Nguồn | Giấy phép | Có trong kho |
| :--- | :--- | :--- | :--- |
| Âm thanh, cảm biến trong tổ và thời tiết dùng để huấn luyện | Anna Yang, *Smart Bee Colony Monitor: Clips of Beehive Sounds*, Kaggle, [`annajyang/beehive-sounds`](https://www.kaggle.com/datasets/annajyang/beehive-sounds) | CC0 1.0 | 29 đoạn mẫu một phút, phổ âm, đặc trưng và sổ bốn tổ |
| Âm thanh và nhãn tay, chỉ dùng cho bước "có nghe thấy ong hay không" | Inês Nolasco, Emmanouil Benetos, *To bee or not to bee: an annotated dataset for beehive sound recognition*, Zenodo, [doi:10.5281/zenodo.1321278](https://doi.org/10.5281/zenodo.1321278) | CC BY 4.0 | Không |
| Một phút (giây 30 đến 90) của mỗi bản ghi và biên bản kiểm tra năm 2022 của tổ 6, 3690, 3693, chỉ dùng để chấm điểm | Mahsa Abdollahi, Yi Zhu, Heitor R. Guimarães, Nico Coallier, Ségolène Maucourt, Pierre Giovenazzo, Tiago H. Falk, *UrBAN: Urban Beehive Acoustics and PheNotyping Dataset*, Scientific Data 12 (2025), [doi:10.1038/s41597-025-04869-1](https://doi.org/10.1038/s41597-025-04869-1); dữ liệu: [doi:10.20383/103.0972](https://doi.org/10.20383/103.0972) | CC BY 4.0 | Không có âm thanh. Chỉ có điểm số nhóm tính ra |
| Ba tổ ghi bằng máy ESP32 năm 2026, chỉ dùng để chấm điểm | [Bộ dữ liệu của Bulić (2026)](https://github.com/bulicp/beehive_dataset) | Không ghi giấy phép | Không. Không dùng để huấn luyện, không phân phối lại |
| Đoạn 2 giây của NU-Hive và TBON (4 tổ OSBH), chỉ dùng trong các vòng thử 11 đến 13 | Kho ghép *Bee Together* (Bricout và cộng sự, 2024), Kaggle `augustin23/beetogether` | Chưa kiểm được giấy phép của kho ghép; phần NU-Hive gốc là CC BY 4.0 | Không. Không vào mô hình phát hành, không phân phối lại |
| Trọng số CNN14, chỉ dùng trong các phép so sánh | Qiuqiang Kong và cộng sự, *PANNs: Large-Scale Pretrained Audio Neural Networks for Audio Pattern Recognition*, [doi:10.1109/TASLP.2020.3030497](https://doi.org/10.1109/TASLP.2020.3030497); trọng số: [doi:10.5281/zenodo.3987831](https://doi.org/10.5281/zenodo.3987831) | CC BY 4.0 | Không, tải về khi chạy |
| Trọng số ImageNet tải qua `timm`, chỉ dùng trong các phép so sánh | timm, Hugging Face | Theo từng trọng số | Không, tải về khi chạy |
| Vài biến màu và khoảng cách trong `web/static/css/base.css` (phần giao diện còn lại do nhóm viết) | tasteskill (Leonxlnx) | MIT, xem [LICENSE-tasteskill.txt](web/static/css/LICENSE-tasteskill.txt) | Có |
| Thư viện vẽ 3D trong `hive3d.js` | [three.js](https://threejs.org), three.js authors; bộ giải nén của [meshoptimizer](https://github.com/zeux/meshoptimizer), Arseny Kapoulkine | MIT, xem [LICENSE-3d.txt](web/static/hive/LICENSE-3d.txt) | Có |
| Bàn tay trong `hands.glb`: hình bàn tay trần `web/scene/model/hand/`, nhóm phủ da găng và tay áo lên | [WebXR Input Profiles](https://github.com/immersive-web/webxr-input-profiles), Amazon | MIT, xem [LICENSE-3d.txt](web/static/hive/LICENSE-3d.txt) | Có |
| Bộ đọc tệp OGG cho iPhone cũ, `web/static/vorbis.wasm` | [stb_vorbis](https://github.com/nothings/stb), Sean Barrett | MIT, xem [LICENSE-vorbis.txt](web/static/LICENSE-vorbis.txt) | Có |
| Phông chữ Epilogue và JetBrains Mono | Etcetera Type Co; JetBrains | SIL Open Font License 1.1, tệp giấy phép nằm cạnh phông chữ | Có |

Mô hình trong `models/nghe_to/` do kho mã này huấn luyện trên bộ Smart Bee Colony Monitor. Bước "có ong hay không" học thêm từ NU-Hive, nên khi phân phối lại mô hình cần ghi công NU-Hive như dòng thứ hai của bảng. Mô hình phát hành không chứa CNN14 hay trọng số ImageNet, và không học từ UrBAN, Bulić hay Bee Together.

## 4. Cách ghi công khi dùng lại

> **Mục tiêu:** chép một đoạn là đủ.\
> **Điểm nhấn:** dùng trong bài viết thì trích dẫn thêm các bộ dữ liệu; mẫu có sẵn trong [CITATION.cff](CITATION.cff).

Khi dùng mã hoặc mô hình, giữ tệp `LICENSE` và ghi:

> Nghe Tổ (beehive-audio-classification), giấy phép MIT.
> <https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification>
> Bước nhận ra tiếng ong học từ NU-Hive, Nolasco và Benetos, CC BY 4.0, doi:10.5281/zenodo.1321278.

Khi dùng kết quả trong bài viết hay báo cáo, xin nêu thêm hai bộ dữ liệu Smart Bee Colony Monitor và UrBAN với tên tác giả như ở mục 3.

## 5. Lưu ý khi sử dụng

> **Mục tiêu:** dùng an toàn cho đàn ong.\
> **Điểm nhấn:** Nghe Tổ hỗ trợ theo dõi, không thay cho việc mở tổ kiểm tra.

Kết quả đo trên bốn tổ ở California và ba tổ ở Montréal, chưa được kiểm chứng ở quy mô lớn. Độ tin đã đo và các giới hạn: [README](README.md#giới-hạn) và [thẻ mô hình](models/nghe_to/README.md).

## 6. Tác giả

> **Mục tiêu:** ghi đúng người làm.\
> **Điểm nhấn:** đồ án môn DPL302, Đại học FPT Đà Nẵng.

Đồ án gốc: môn DPL302, Khoa Trí tuệ nhân tạo, Trường Đại học FPT, cơ sở Đà Nẵng (Dang Gia Khanh, Nguyen Thanh Truong Tuan, Tran Tien Thinh). Bản này viết lại toàn bộ mã và làm lại thí nghiệm trên dữ liệu mới.
