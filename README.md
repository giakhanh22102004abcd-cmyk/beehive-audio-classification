# Nghe Tổ: phân loại âm thanh tổ ong (bình thường, mất ong chúa, không có ong)

Từ một bản ghi âm đặt ở tổ ong, hệ thống chấm **từng đoạn 2 giây** vào một trong ba lớp (tổ có ong chúa, tổ mất
ong chúa, không có tiếng ong) rồi gộp lại thành **một kết luận cho cả bản ghi** kèm việc cần làm. Kho mã gồm ba
pipeline học sâu tái lập được bằng vài lệnh, bộ kiểm thử tự động và một ứng dụng web dùng được ngay.

> Đây là bản viết lại của đồ án môn DPL302 (Khoa Trí tuệ nhân tạo, Trường Đại học FPT, cơ sở Đà Nẵng).
> Toàn bộ mã ở đây được viết lại từ [báo cáo gốc](docs/DPL302_FinalReport_goc.pdf); bộ dữ liệu Kaggle mà báo cáo
> dùng không còn tải được, nên dữ liệu được **dựng lại từ nguồn gốc NU-Hive** trên Zenodo. Mọi con số bên dưới
> do chính kho mã này sinh ra.

## Tóm tắt

| | |
| :--- | :--- |
| **Việc làm tay** | Người nuôi ong phải mở từng thùng, nhấc từng cầu để tìm ong chúa, trứng mới, mũ chúa. Tổ mất chúa phát hiện muộn vài ngày là đàn yếu hẳn. |
| **Đầu vào** | Tệp ghi âm ở tổ (WAV, FLAC, OGG, MP3; 1 giây đến 30 phút; mọi tần số lấy mẫu, mono hoặc stereo). |
| **Đầu ra** | Nhãn và xác suất của từng đoạn 2 giây; kết luận cả bản ghi (bình thường / nghi mất ong chúa / không có ong) kèm việc cần làm; tệp CSV từng đoạn. |
| **Cách dùng** | `python web/server.py`, mở `http://127.0.0.1:8000`, bấm "Thu âm" để thu từ micro rồi phân tích ngay, hoặc "Tải tệp lên". Trang cũng mở được như trang tĩnh để xem 38 kết quả có sẵn trên bản ghi thật. |
| **Kết quả** | Chia ngẫu nhiên như báo cáo gốc: ghép RegNetY-040 + EfficientNet-B3 đạt accuracy 0,8491, macro F1 0,8097 (báo cáo gốc: 0,80). Mô hình của web (ResNet50 + SVM): 0,8185 / 0,7575. Bản ghi chưa nghe của tổ đã có dữ liệu: kết luận khớp thực tế 33/35 bản ghi, 25/25 khi không gắn "Chưa chắc". Tổ và ngày chưa nghe: 0/35, nên ứng dụng cần hiệu chỉnh theo tổ. Bản ghi 10 phút: 4,1 giây (GPU laptop), 18 giây (CPU). |
| **Nguồn** | Dữ liệu NU-Hive (Nolasco và Benetos, Zenodo [10.5281/zenodo.1321278](https://doi.org/10.5281/zenodo.1321278), CC BY 4.0); số liệu: [reports/results.md](reports/results.md); báo cáo gốc: [docs/DPL302_FinalReport_goc.pdf](docs/DPL302_FinalReport_goc.pdf). |

## Kết quả chính

![Ứng dụng web Nghe Tổ](docs/screens/ung_dung.png)

**1. Theo giao thức của báo cáo gốc** (chia ngẫu nhiên 70/15/15 theo đoạn 2 giây, 1.372 đoạn kiểm thử):

| Pipeline | Mô hình tốt nhất | Accuracy | Macro F1 | Báo cáo gốc (F1) |
| :--- | :--- | :--- | :--- | :--- |
| A. Fine-tune | EfficientNet-B3 | 0,8382 | 0,8028 | 0,7789 |
| B. ResNet50 + học máy | SVM (RBF), mô hình của web | 0,8185 | 0,7575 | 0,7892 |
| C. Ghép | RegNetY-040 + EfficientNet-B3 | 0,8491 | 0,8097 | 0,8000 |

Dữ liệu dựng lại từ nguồn gốc (9.143 đoạn) khác bộ Kaggle của báo cáo (13.792 đoạn), nên hai cột không so trực tiếp
được. Thứ tự giữa các pipeline cũng khác báo cáo gốc: ở đây pipeline B thấp hơn A và C.

**2. Mô hình của web dưới bốn mức kiểm tra, từ dễ đến khó:**

| Mức kiểm tra | Mô hình đã nghe gì của tổ đem ra chấm | Kết quả |
| :--- | :--- | :--- |
| Đoạn ngẫu nhiên (như báo cáo gốc) | Đoạn liền kề trong cùng bản ghi | Độ đúng từng đoạn 0,8185 |
| Bản ghi chưa nghe (số của trang web) | Bản ghi khác của cùng tổ, cùng ngày | Từng đoạn 0,7538; kết luận cả bản ghi khớp thực tế **33/35**; **25/25** khi không gắn "Chưa chắc" |
| Ngày mới, có k bản ghi đã xác nhận | k bản ghi của ngày đó | k = 1: 151/172 lượt bản ghi đúng (87,8 %); k = 2: 144/150 (96,0 %) |
| Tổ và ngày chưa nghe | Không gì cả | Từng đoạn 0,0860; bản ghi đúng **0/35** |

**3. Vì sao mức cuối sụp đổ.** Một bộ phân loại tuyến tính đoán đúng "đoạn này thuộc buổi ghi nào" 99,7 % số lần.
Mỗi buổi ghi chỉ có một tình trạng ong chúa, nên mô hình học được dấu vết buổi ghi thay vì tiếng mất chúa. Thử bỏ
dấu vết đó (dải dưới 4 kHz, chuẩn hoá theo bản ghi) chỉ nâng lên 1/35. Các nghiên cứu lớn hơn thấy cùng hiện tượng
(AUROC 0,81 trên tổ chưa gặp, 0,63 trên trại chưa gặp với 3.285 tổ). Chi tiết, tài liệu và quy trình thí điểm cho
doanh nghiệp: [docs/04_bang_chung_ung_dung.md](docs/04_bang_chung_ung_dung.md).

## Quy trình

```mermaid
flowchart LR
    A["Zenodo NU-Hive<br/>35 bản ghi 10 phút<br/>+ nhãn tay"] --> B["Cắt đoạn 2 giây<br/>gán nhãn theo .lab<br/>9.143 đoạn"]
    B --> C["Log-Mel 128 dải<br/>224 x 224, 3 kênh"]
    C --> D["A: fine-tune<br/>5 mạng (timm)"]
    C --> E["B: ResNet50 đóng băng<br/>→ 2.048 đặc trưng<br/>→ 6 bộ phân loại"]
    D --> F["C: ghép 2 mạng<br/>tốt nhất (soft vote)"]
    E --> G["Đánh giá: chia ngẫu nhiên,<br/>theo bản ghi, theo buổi ghi"]
    D --> G
    F --> G
    E --> H["Mô hình cho ứng dụng web"]
```

| Giai đoạn | Nội dung | Mã |
| :--- | :--- | :--- |
| 1. Dữ liệu | Tải 90 tệp NU-Hive từ Zenodo, kiểm tra MD5; đọc nhãn tay `.lab` (khoảng có ong / không có ong); cắt đoạn 2 giây nằm trọn trong một khoảng; lớp lấy từ nhãn tay và tên tệp (`QueenBee` / `NO_QueenBee`) | `download.py`, `dataset.py`, `store.py` |
| 2. Đặc trưng | 44,1 kHz mono → Log-Mel (n_fft 2.048, hop 512, 128 dải, top_db 80) → 128 x 173 → ảnh 3 kênh 224 x 224 chuẩn hóa ImageNet; theo đúng mục III-A của báo cáo | `features.py` |
| 3. Pipeline A | Fine-tune RegNetY-040, EfficientNet-B3, ViT-B/16, DenseNet121 (trọng số ImageNet) và một CNN 1D trên dạng sóng; tăng cường dữ liệu như Bảng I của báo cáo (dịch thời gian, nhiễu, đổi âm lượng, đổi tốc độ, che dải thời gian và tần số); 15 epoch, giữ epoch có macro F1 validation cao nhất | `models.py`, `augment.py`, `training.py` |
| 4. Pipeline B | ResNet50 đóng băng → đặc trưng 2.048 chiều → chuẩn hóa → chọn k đặc trưng (ANOVA) → Logistic Regression, KNN, SVM (RBF), Random Forest, XGBoost, LightGBM; k và siêu tham số chọn trên validation | `hybrid.py` |
| 5. Pipeline C | Trung bình xác suất của hai mạng pipeline A có macro F1 validation cao nhất | `scripts/04_pipeline_c.py` |
| 6. Đánh giá | Accuracy, macro precision / recall / F1, khoảng tin cậy bootstrap 95 %; ba cách chia dữ liệu (mục Kết quả chính) | `evaluation.py` |
| 7. Ứng dụng | FastAPI + trang web không cần thư viện: tải tệp lên, kết luận, dải màu 2 giây, nhãn tay để đối chiếu, xuất CSV | `inference.py`, `web/` |

## Dữ liệu

Báo cáo gốc dùng bộ Kaggle *Beehive Buzz Anomalies* (13.792 đoạn 2 giây, ba lớp). Bộ này không còn tải được, nên
kho mã dựng lại dữ liệu từ nguồn mà bộ Kaggle lấy ra: phần **NU-Hive** của bản ghi Zenodo 1321278.

| | Bản dựng lại | Báo cáo gốc |
| :--- | ---: | ---: |
| Bản ghi có âm thanh | 35 (mỗi bản khoảng 10 phút) | không ghi |
| Buổi ghi (một tổ, một ngày) | 5 (2 tổ) | không ghi |
| Tổng thời lượng | 5,76 giờ | không ghi |
| Số đoạn 2 giây | **9.143** | 13.792 |
| Tỉ lệ tổ có ong chúa / mất chúa / không có ong | 31,1 % / 47,1 % / 21,9 % | 39,7 % / 35,2 % / 25,1 % |

Quy tắc gán nhãn: một đoạn 2 giây được giữ khi nằm trọn trong một khoảng của tệp `.lab`; khoảng `nobee` cho lớp
"không có ong", khoảng `bee` cho lớp "có ong chúa" hoặc "mất ong chúa" theo tên tệp. Đoạn vắt qua ranh giới hai
khoảng bị bỏ. Chi tiết: [docs/01_bao_cao_du_an.md](docs/01_bao_cao_du_an.md), mục 3.

## Cài đặt và chạy

Yêu cầu: Python 3.11; khoảng 4 GB đĩa nếu chạy lại toàn bộ (3,2 GB âm thanh). GPU không bắt buộc.

```bash
git clone https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification.git
cd beehive-audio-classification

python -m venv .venv
.venv\Scripts\activate            # Windows;  Linux / macOS: source .venv/bin/activate
pip install -r requirements.txt   # máy không có GPU: cài torch bản CPU trước, xem đầu tệp requirements.txt
```

**Chạy ứng dụng web** (dùng được ngay: kho mã có sẵn mô hình và 38 kết quả mẫu; lần đầu tải trọng số ResNet50
khoảng 100 MB):

```bash
python web/server.py              # mở http://127.0.0.1:8000
```

Không chạy máy chủ thì mở `web/static/` bằng một máy chủ tĩnh bất kỳ (hoặc GitHub Pages) để xem 38 kết quả có sẵn.

**Chạy lại toàn bộ thí nghiệm:**

```bash
python scripts/download_data.py      # 90 tệp NU-Hive từ Zenodo (3,2 GB), kiểm tra MD5
python scripts/01_build_dataset.py   # cắt 9.143 đoạn 2 giây, chia dữ liệu
python scripts/02_pipeline_b.py      # ResNet50 + 6 bộ phân loại, kiểm tra theo bản ghi và theo buổi ghi, mô hình web
python scripts/03_pipeline_a.py      # fine-tune 5 mạng (khoảng 1 giờ 30 phút trên RTX 3050 Ti Laptop 4 GB)
python scripts/04_pipeline_c.py      # ghép 2 mạng tốt nhất
python scripts/05_report.py --speed  # bảng, hình, reports/results.md, đo tốc độ
python scripts/07_session_check.py   # dấu vết buổi ghi: vì sao buổi mới khó
python scripts/08_cross_session.py   # thử chữa cho buổi ghi mới (đặc trưng dải hẹp, chuẩn hoá theo bản ghi)
python scripts/09_recording_folds.py # mô hình web trên bản ghi chưa nghe, luật "Chưa chắc"
python scripts/10_calibration.py     # cần xác nhận mấy bản ghi của một ngày mới
python scripts/11_business_cases.py  # bốn bài toán thực tế: bản ghi ngắn, nhiễu, micro không thu được ong, số tổ mỗi giờ
python scripts/05_report.py          # chạy lại để gộp các bảng mới vào reports/results.md
python scripts/06_web_samples.py     # 38 kết quả mẫu cho trang web
python web/build_page.py             # điền số liệu vào trang web
```

**Chạy kiểm thử** (dữ liệu giả lập, không cần tải NU-Hive):

```bash
python -m pytest
```

| Tệp | Kiểm tra gì |
| :--- | :--- |
| `test_dataset.py` | Đọc tên tệp NU-Hive (tổ, ngày, có ong chúa), đọc nhãn `.lab`; chỉ giữ đoạn nằm trọn trong một khoảng; tiếng ong của tổ mất chúa thành lớp "mất chúa"; bỏ tệp nhãn không có âm thanh; đổi tần số lấy mẫu về 44,1 kHz mono; chia ngẫu nhiên giữ tỉ lệ lớp, lặp lại được; chia theo bản ghi không để bản ghi nào nằm ở hai phần |
| `test_download.py` | Danh sách tệp Zenodo, kiểm tra MD5, không tải lại tệp đã đúng, thử lại rồi báo lỗi khi MD5 sai, tên tệp có dấu cách, không ghi ra ngoài thư mục đích |
| `test_features.py` | Log-Mel đúng kích thước và khoảng giá trị của báo cáo; bản GPU (torch) khớp bản librosa; ảnh 3 kênh chuẩn hóa ImageNet |
| `test_augment_eval.py` | Tăng cường dữ liệu: tắt thì giữ nguyên, nhiễu đúng SNR, vùng che trong giới hạn của báo cáo, mixup giữ tổng nhãn; thước đo khớp ví dụ tính tay; ghép mô hình là trung bình xác suất; khoảng tin cậy bootstrap |
| `test_models_training.py` | CNN 1D, tên mô hình lạ bị từ chối, bộ trích ResNet50 đóng băng cho 2.048 đặc trưng, tìm k trên validation, SVM cho xác suất, một vòng huấn luyện ghi trọng số, lịch sử và dự đoán |
| `test_bandfeat.py` | Đặc trưng dải hẹp: đúng kích thước, đổi âm lượng chỉ đổi mức, bỏ qua phần trên dải; chuẩn hoá theo bản ghi |
| `test_inference.py` | Luật "Chưa chắc" của kết luận; cắt đoạn 2 giây (đoạn cuối từ 1 giây được đệm), quy tắc kết luận, từ chối tệp rỗng, tệp không phải âm thanh, bản ghi quá ngắn hoặc quá dài; stereo thành mono; im lặng là "không có ong"; từ chối mô hình khác phiên bản |
| `test_web.py` | Máy chủ web: `/api/health`, thẻ mô hình nạp một lần, phân tích một tệp WAV thật, từ chối tệp sai định dạng và tệp hỏng |

## Cấu trúc thư mục

```
├── src/beehive/                Gói Python của dự án
│   ├── config.py               Hằng số âm thanh, ba lớp, số liệu của báo cáo gốc để đối chiếu
│   ├── download.py             Tải Zenodo, kiểm tra MD5, tải tiếp khi đứt mạng
│   ├── dataset.py              Đọc tên tệp và nhãn .lab, cắt đoạn 2 giây, chia dữ liệu ba cách
│   ├── store.py                Kho đoạn âm thanh (int16, đọc theo chỉ số)
│   ├── features.py             Log-Mel, ảnh 3 kênh 224 x 224 (CPU và GPU)
│   ├── augment.py              Tăng cường dữ liệu trên GPU (Bảng I của báo cáo)
│   ├── models.py               Mạng timm và CNN 1D
│   ├── training.py             Huấn luyện pipeline A, dừng sớm, lưu lịch sử
│   ├── hybrid.py               Pipeline B: trích đặc trưng ResNet50, tìm k và siêu tham số
│   ├── evaluation.py           Thước đo, khoảng tin cậy bootstrap, độ đúng theo mức xác suất
│   └── inference.py            Đọc tệp âm thanh, chấm từng đoạn, kết luận cả bản ghi
├── scripts/                    Các bước chạy (download_data.py, 01 - 06)
├── web/
│   ├── server.py               Máy chủ FastAPI: /api/health, /api/model, /api/analyze
│   ├── page/                   Khung trang (số liệu dạng @@TÊN@@)
│   ├── build_page.py           Điền số liệu từ reports/results.json vào trang
│   └── static/                 Trang web: index.html, app.js, 38 kết quả mẫu, 3 đoạn âm thanh mẫu
├── tests/                      Kiểm thử tự động (pytest)
├── reports/                    results.md, results.json, tables/ (CSV), figures/ (PNG), predictions/
├── models/                     hive_classifier.joblib: mô hình của ứng dụng web
├── docs/                       Báo cáo dự án, thiết kế web, tài liệu tham khảo, báo cáo gốc (PDF)
├── requirements.txt            Phiên bản thư viện đã dùng
├── LICENSE                     Giấy phép MIT cho mã nguồn
└── NOTICE.md                   Ghi công và điều khoản của dữ liệu, trọng số, bộ giao diện
```

## Tài liệu

| Tài liệu | Nội dung |
| :--- | :--- |
| [docs/01_bao_cao_du_an.md](docs/01_bao_cao_du_an.md) | Báo cáo đầy đủ: bối cảnh, dữ liệu dựng lại, phương pháp, kết quả ba pipeline, ba cách kiểm tra, đối chiếu với báo cáo gốc |
| [docs/02_thiet_ke_giao_dien_web.md](docs/02_thiet_ke_giao_dien_web.md) | Thiết kế ứng dụng web: người dùng, nguyên tắc, bố cục, màn hình phân tích, khả năng tiếp cận |
| [docs/03_tai_lieu_tham_khao.md](docs/03_tai_lieu_tham_khao.md) | Tài liệu tham khảo có ghi chú dùng vào việc gì |
| [docs/04_bang_chung_ung_dung.md](docs/04_bang_chung_ung_dung.md) | Bằng chứng ứng dụng cho doanh nghiệp: tài liệu nghiên cứu, bốn mức kiểm tra, bài toán thực tế đem ra thử, quy trình thí điểm |
| [reports/results.md](reports/results.md) | Toàn bộ bảng số liệu của lần chạy gần nhất |

## Hạn chế

- **Chưa dùng được cho tổ chưa hiệu chỉnh.** Trên tổ và ngày chưa nghe, kết luận đúng 0/35 bản ghi. Số 33/35 của
  trang web là với bản ghi mới của tổ, ngày mô hình đã có bản ghi khác.
- **Dữ liệu nhỏ:** 2 tổ, 5 buổi ghi, 35 bản ghi; mỗi buổi chỉ có một tình trạng ong chúa. Khoảng tin cậy trên 35
  bản ghi rộng (33/35: 81 % đến 99 %), và các bản ghi cùng ngày không độc lập.
- **Phát hiện "không có ong" yếu:** với bản ghi chưa nghe, chỉ 29 % đoạn vắng tiếng ong được nhận ra.
- **Tiếng ồn phủ cả dải tần làm hỏng kết quả:** trộn tiếng ồn trắng ở mức 20 dB, kết luận chỉ còn đúng 20/35 bản ghi (tiếng ù trầm ở cùng mức: 34/35). Khi đó ứng dụng gắn "Chưa chắc" cho hầu hết kết luận.
- **Không so trực tiếp được với báo cáo gốc:** bộ Kaggle không còn tải được, dữ liệu dựng lại từ Zenodo ít hơn.
- **Chưa đo với micro điện thoại và giống ong ở Việt Nam;** NU-Hive ghi bằng micro đặt trong thùng ở châu Âu.
- **Hiệu chỉnh theo tổ còn phải chạy script,** chưa có nút trong ứng dụng.

Đây là sản phẩm học thuật, **không thay thế việc mở tổ kiểm tra**: ứng dụng chỉ giúp chọn tổ nào mở trước.

## Nguồn gốc và ghi công

- **Báo cáo gốc**: *A Comparative Analysis of End-to-End, Hybrid, and Ensemble Approaches for Beehive Audio
  Classification* - Dang Gia Khanh, Nguyen Thanh Truong Tuan, Tran Tien Thinh; Khoa Trí tuệ nhân tạo, Trường Đại
  học FPT, cơ sở Đà Nẵng (đồ án môn DPL302).
- **Bộ dữ liệu**: Inês Nolasco, Emmanouil Benetos, *To bee or not to bee: an annotated dataset for beehive sound
  recognition*, Zenodo, 2018. DOI [10.5281/zenodo.1321278](https://doi.org/10.5281/zenodo.1321278), giấy phép
  CC BY 4.0. Ba đoạn âm thanh mẫu trong `web/static/samples/` cắt từ bộ này.
- **Thư viện**: PyTorch, timm, librosa, scikit-learn, XGBoost, LightGBM, FastAPI (phiên bản ở `requirements.txt`).
- **Giao diện web**: dựng bằng bộ tasteskill (MIT); chi tiết ở [NOTICE.md](NOTICE.md).

## Giấy phép

- **Mã nguồn**: giấy phép MIT, xem [LICENSE](LICENSE).
- **Âm thanh mẫu, phổ âm và kết quả mẫu** trong `web/static/samples/` và `web/static/data/`: tính từ bộ dữ liệu
  NU-Hive, giấy phép CC BY 4.0.
- **Báo cáo gốc** (`docs/DPL302_FinalReport_goc.pdf`): thuộc về các tác giả của báo cáo, không nằm trong phạm vi
  giấy phép MIT.
