# Ghi công và giấy phép bên thứ ba

Mã nguồn trong kho này dùng giấy phép MIT (tệp `LICENSE`). Những phần dưới đây **không** thuộc giấy phép MIT đó và giữ điều khoản riêng.

| Phần | Nguồn | Điều khoản |
|---|---|---|
| Âm thanh và nhãn tay NU-Hive (tải về `data/raw/`, không đưa vào kho) | Inês Nolasco, Emmanouil Benetos, *To bee or not to bee: an annotated dataset for beehive sound recognition*, Zenodo, doi:10.5281/zenodo.1321278 | CC BY 4.0 |
| Ba đoạn mẫu 1 phút `web/static/samples/*.ogg` và phổ âm trong `web/static/data/` | Cắt và tính từ bản ghi NU-Hive ở trên | CC BY 4.0, ghi nguồn như trên |
| Báo cáo gốc `docs/DPL302_FinalReport_goc.pdf` | Đồ án môn DPL302, FPT University Đà Nẵng: Dang Gia Khanh, Nguyen Thanh Truong Tuan, Tran Tien Thinh (tên như trong báo cáo) | Bản quyền của nhóm tác giả, chỉ để đối chiếu |
| Trọng số ImageNet của ResNet50, RegNetY-040, EfficientNet-B3, ViT-B/16, DenseNet121 (tải qua `timm` / Hugging Face khi chạy) | torchvision và timm | Theo giấy phép của từng trọng số |
| Bộ giao diện `web/static/assets/` (CSS, JS, hiệu ứng) | tasteskill (Leonxlnx) | MIT, xem `web/static/assets/LICENSE-tasteskill.txt` |
| Phông chữ Geist, Geist Mono (tải từ Google Fonts khi mở trang) | Vercel | SIL Open Font License 1.1 |

Ý tưởng ba pipeline (fine-tune, đặc trưng ResNet50 + bộ phân loại cổ điển, ghép mô hình) lấy từ báo cáo gốc; phần mã ở đây viết lại từ đầu.
