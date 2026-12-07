# Báo cáo dự án: phân loại âm thanh tổ ong bằng học sâu

Bản viết lại của đồ án DPL302 *A Comparative Analysis of End-to-End, Hybrid, and Ensemble Approaches for
Beehive Audio Classification* ([báo cáo gốc](DPL302_FinalReport_goc.pdf)). Mọi con số trong tài liệu này do kho
mã sinh ra và có trong [reports/results.md](../reports/results.md); số của báo cáo gốc luôn ghi rõ "báo cáo gốc".

## 1. Bối cảnh

Một đàn ong mất ong chúa mà không được phát hiện sẽ yếu dần: không còn trứng mới, ong thợ có thể đẻ trứng không
thụ tinh, đàn tàn trong vài tuần. Cách kiểm tra quen thuộc là mở thùng, nhấc từng cầu tìm ong chúa, trứng mới và
mũ chúa: tốn công, làm đàn xáo trộn, và người nuôi nhiều thùng không thể làm hằng ngày.

Âm thanh của tổ thay đổi khi đàn mất chúa. Nếu một mô hình nghe được sự khác đó từ một bản ghi vài phút, người
nuôi có thể biết **tổ nào nên mở trước**. Báo cáo gốc so sánh ba hướng học sâu cho bài toán ba lớp:

| Lớp | Ý nghĩa | Việc cần làm (trong ứng dụng) |
| :--- | :--- | :--- |
| `bee` | Có tiếng ong, tổ có ong chúa | Không cần mở tổ, theo dõi theo lịch |
| `noqueen` | Có tiếng ong, tổ đã mất ong chúa | Mở tổ trong 1-2 ngày: tìm ong chúa, trứng mới, mũ chúa |
| `nobee` | Không có tiếng ong rõ (tiếng ồn ngoài) | Kiểm tra micro và vị trí đặt; micro ổn thì kiểm tra tổ có bị bỏ không |

## 2. Mục tiêu của bản viết lại

1. Viết lại ba pipeline của báo cáo gốc (A: fine-tune, B: đặc trưng ResNet50 + học máy cổ điển, C: ghép mô
   hình) thành mã tái lập được, có kiểm thử.
2. Đo lại bằng **chính giao thức của báo cáo** (chia ngẫu nhiên 70/15/15 theo đoạn) để đối chiếu.
3. Đo thêm bằng **hai cách chia chặt hơn** mà báo cáo không làm (theo bản ghi, theo buổi ghi), vì người dùng thật
   sẽ đưa vào bản ghi của tổ và ngày mô hình chưa nghe.
4. Biến mô hình tốt nhất thành **ứng dụng web dùng được**: tải tệp lên, nhận kết luận và việc cần làm.

## 3. Dữ liệu

### 3.1. Vì sao phải dựng lại

Báo cáo gốc dùng bộ Kaggle *Beehive Buzz Anomalies* (13.792 đoạn 2 giây đã cắt sẵn). Khi viết lại, trang Kaggle
trả lỗi 404, nên kho mã dựng lại dữ liệu từ nguồn gốc: phần NU-Hive của bản ghi Zenodo 1321278 (Nolasco và
Benetos, 2018, CC BY 4.0). `scripts/download_data.py` tải 90 tệp có tên bắt đầu bằng `Hive` (55 tệp nhãn
`.lab`, 35 tệp âm thanh `.wav`; 20 tệp nhãn trên Zenodo không có âm thanh đi kèm) và kiểm tra MD5 từng tệp.

### 3.2. Gán nhãn

- Tên tệp cho biết tổ, ngày, giờ và tổ còn ong chúa hay không, ví dụ
  `Hive3_15_07_2017_NO_QueenBee_H3_audio___07_00_00.wav`.
- Tệp `.lab` chia bản ghi thành các khoảng `bee` (có tiếng ong) và `nobee` (không có tiếng ong) do người nghe
  gán tay.
- Bản ghi được đọc về 44,1 kHz mono và cắt thành các đoạn 2 giây liền nhau. Một đoạn được giữ khi **nằm trọn**
  trong một khoảng: khoảng `nobee` cho lớp `nobee`; khoảng `bee` cho lớp `bee` nếu tổ có ong chúa, `noqueen`
  nếu tổ mất ong chúa. Đoạn vắt qua ranh giới bị bỏ, đoạn cuối thiếu 2 giây bị bỏ.

### 3.3. Thống kê

| Buổi ghi (tổ, ngày) | Ong chúa | Số bản ghi 10 phút | Số đoạn 2 giây có nhãn |
| :--- | :--- | :--- | :--- |
| Tổ 1, 31/05/2018 | mất | 5 | 1.142 |
| Tổ 1, 12/06/2018 | có | 12 | 3.216 |
| Tổ 3, 12/07/2017 | mất | 10 | 2.670 |
| Tổ 3, 15/07/2017 | mất | 6 | 1.593 |
| Tổ 3, 20/07/2017 | có | 2 | 522 |
| **Tổng** | | **35** (5,76 giờ) | **9.143** |

Tỉ lệ lớp: tổ bình thường 31,1 %, nghi mất ong chúa 47,1 %, không nghe tiếng ong 21,9 % (báo cáo gốc: 39,7 % /
35,2 % / 25,1 % trên 13.792 đoạn). Chia ngẫu nhiên: 6.400 / 1.371 / 1.372 đoạn cho huấn luyện / validation / kiểm thử.

![Tỉ lệ lớp](../reports/figures/class_share.png)

![Phổ Log-Mel mẫu của ba lớp](../reports/figures/spectrogram_examples.png)

Hai điểm khác bộ Kaggle: ít đoạn hơn (9.143 so với 13.792) và lớp `noqueen` chiếm phần lớn hơn. Bộ Kaggle có thể
đã cắt chồng lấn hoặc giữ cả đoạn vắt qua ranh giới; báo cáo gốc không mô tả cách cắt nên không kiểm chứng được.

**Tình trạng ong chúa gắn với buổi ghi.** Năm buổi ghi (một tổ, một ngày) mỗi buổi chỉ có một tình trạng:

| Buổi ghi | Tình trạng | Số bản ghi |
| :--- | :--- | ---: |
| Tổ 1, 31/05/2018 | Mất ong chúa | 5 |
| Tổ 1, 12/06/2018 | Có ong chúa | 12 |
| Tổ 3, 12/07/2017 | Mất ong chúa | 10 |
| Tổ 3, 15/07/2017 | Mất ong chúa | 6 |
| Tổ 3, 20/07/2017 | Có ong chúa | 2 |

Vì vậy mô hình có thể học "đây là ngày nào, tổ nào" thay vì "tổ có ong chúa không". Mục 6 đo đúng điều này.

### 3.4. Ba cách chia dữ liệu

| Cách chia | Làm thế nào | Trả lời câu hỏi |
| :--- | :--- | :--- |
| **Ngẫu nhiên theo đoạn** (như báo cáo) | 70/15/15 phân tầng theo lớp, seed 42 | Mô hình có học được ba lớp trên chính những buổi ghi này không? Các đoạn của cùng một bản ghi nằm ở cả ba phần, nên con số này lạc quan |
| **Theo bản ghi** | Mỗi bản ghi chỉ nằm ở một phần, gần 70/15/15 | Với bản ghi chưa gặp (nhưng có thể cùng buổi ghi với bản ghi đã gặp)? |
| **Bỏ một buổi ghi** | Huấn luyện trên 4 buổi, chấm buổi thứ 5; lặp 5 lần | Với một tổ, một ngày hoàn toàn mới: đây là tình huống của người dùng thật |

## 4. Phương pháp

### 4.1. Đặc trưng âm thanh (theo mục III-A của báo cáo)

Đoạn 2 giây ở 44,1 kHz → phổ Mel (n_fft 2.048, hop 512, 128 dải Mel) → decibel so với giá trị lớn nhất của đoạn,
cắt ở 80 dB → ma trận 128 x 173 → co về 224 x 224, chép thành 3 kênh, chuẩn hóa theo ImageNet. Có hai bản cài
đặt: librosa (CPU) và torch (GPU, dùng khi huấn luyện); kiểm thử bảo đảm hai bản khớp nhau.

### 4.2. Pipeline A: fine-tune trọn mạng

Năm mạng: RegNetY-040, EfficientNet-B3, ViT-B/16, DenseNet121 (trọng số ImageNet từ `timm`) và một CNN 1D đơn
giản trên chuỗi 173 khung Mel. Tăng cường dữ liệu theo Bảng I của báo cáo, mỗi phép với xác suất 0,5: dịch thời
gian 50-100 ms, nhiễu trắng SNR 15-30 dB, đổi âm lượng ±3 dB, đổi tốc độ 0,95-1,05 lần, 1-2 dải che thời gian
(≤ 10 % khung) và tần số (≤ 15 % dải Mel). Báo cáo không ghi siêu tham số huấn luyện, nên bản viết lại dùng
chung cho mọi mạng: AdamW (tốc độ học 3e-4, riêng ViT 5e-5; weight decay 0,05), batch 32, 15 epoch, 1 epoch khởi
động rồi giảm theo cosin, tính toán nửa độ chính xác trên GPU. Giữ trọng số của epoch có macro F1 validation cao
nhất và chấm **một lần** trên tập kiểm thử.

### 4.3. Pipeline B: đặc trưng ResNet50 + học máy cổ điển

ResNet50 (`resnet50.tv_in1k`) đóng băng, bỏ lớp cuối → vector 2.048 chiều cho mỗi đoạn. Mỗi bộ phân loại là một
pipeline scikit-learn: chuẩn hóa → chọn k đặc trưng theo ANOVA F (k ∈ {256, 512, 1.024, 2.048}) → bộ phân loại.
Sáu bộ phân loại như báo cáo: Logistic Regression, KNN, SVM nhân RBF, Random Forest, XGBoost, LightGBM. k và
siêu tham số chọn theo macro F1 trên validation, rồi huấn luyện lại trên tập huấn luyện và chấm một lần trên
tập kiểm thử.

### 4.4. Pipeline C: ghép mô hình

Trung bình xác suất (soft vote) của hai mạng pipeline A có macro F1 validation cao nhất.

### 4.5. Thước đo

Accuracy và macro precision / recall / F1 (ba lớp có trọng số bằng nhau); khoảng tin cậy 95 % của macro F1 bằng
bootstrap 1.000 lần trên tập kiểm thử.

### 4.6. Mô hình cho ứng dụng web

Mô hình pipeline B có macro F1 validation cao nhất được đóng gói (`models/hive_classifier.joblib`). Cách chọn và
siêu tham số giữ nguyên như trên; bản đóng gói được huấn luyện lại trên **toàn bộ 9.143 đoạn** trước khi dùng.
Độ tin cậy của nó trên tổ và ngày mới là con số "bỏ một buổi ghi" ở mục 6, không phải con số chia ngẫu nhiên.

Ngưỡng "chắc chắn": mức xác suất thấp nhất mà các đoạn validation từ mức đó trở lên đúng ít nhất 90 %. Đoạn dưới
ngưỡng được tô nhạt trong ứng dụng.

## 5. Kết quả theo giao thức của báo cáo

Bảng đầy đủ (12 mô hình, khoảng tin cậy bootstrap) ở [reports/results.md](../reports/results.md).

| Pipeline | Mô hình | Accuracy | Macro F1 | Báo cáo gốc (Acc / F1) |
| :--- | :--- | :--- | :--- | :--- |
| A | RegNetY-040 | 0,8404 | 0,7960 | 0,8321 / 0,7930 |
| A | EfficientNet-B3 | 0,8382 | 0,8028 | 0,8220 / 0,7789 |
| A | ViT-Base/16 | 0,8397 | 0,7995 | 0,8224 / 0,7752 |
| A | DenseNet121 | 0,8375 | 0,7961 | không có |
| A | CNN 1D | 0,8258 | 0,7574 | không có |
| B | SVM (RBF) | 0,8185 | 0,7575 | 0,8253 / 0,7892 |
| B | LightGBM | 0,8141 | 0,7351 | 0,8393 / 0,8052 |
| C | RegNetY-040 + EfficientNet-B3 | 0,8491 | 0,8097 | 0,8379 / 0,8000 |

![So sánh với báo cáo gốc](../reports/figures/compare_report.png)

Nhận xét:

- Báo cáo gốc kết luận pipeline B với LightGBM tốt nhất. Trên dữ liệu dựng lại, B thấp hơn A và C; ghép hai mạng
  (C) cao nhất, hơn mạng đơn tốt nhất khoảng 0,007 macro F1, nằm trong khoảng tin cậy của nhau.
- Hai bộ dữ liệu khác nhau (9.143 so với 13.792 đoạn), nên chênh lệch với cột báo cáo gốc không quy được cho mã.

## 6. Độ tin cậy thật của mô hình web

| Mức kiểm tra | Kết quả | Script |
| :--- | :--- | :--- |
| Đoạn ngẫu nhiên | Độ đúng từng đoạn 0,8185, macro F1 0,7575 | `02_pipeline_b.py` |
| Chia theo bản ghi (một lần chia) | 0,7826 / 0,6351 | `02_pipeline_b.py` |
| Năm phần theo bản ghi | Từng đoạn 0,7538; bản ghi đúng 34/35 trên đoạn có nhãn, 33/35 qua đường xử lý của ứng dụng | `09_recording_folds.py`, `06_web_samples.py` |
| Ngày mới, xác nhận k bản ghi | k = 1: 87,8 % lượt bản ghi đúng; k = 2: 96,0 % | `10_calibration.py` |
| Bỏ hẳn một buổi ghi | Từng đoạn 0,0860; bản ghi đúng 0/35 | `02_pipeline_b.py` |
| Bỏ một buổi ghi, đặc trưng dải hẹp + chuẩn hoá theo bản ghi | Từng đoạn 0,270; bản ghi đúng 1/35 | `08_cross_session.py` |

![Mô hình web dưới ba cách chia](../reports/figures/trust_by_split.png)

Nguyên nhân: mỗi buổi ghi chỉ có một tình trạng ong chúa và mang dấu vết riêng (tổ 1 ghi ở 32 kHz, mức âm lượng,
dáng phổ). Đoán buổi ghi từ một đoạn 2 giây đúng 99,7 %; sau khi chuẩn hoá theo bản ghi còn khoảng 12 %, nhưng khi
đó khả năng nhận mất chúa cũng không còn. Với 2 tổ và 5 buổi, dữ liệu này không đủ để học tiếng mất chúa tách khỏi
tiếng của từng buổi ghi. Phân tích ứng dụng, tài liệu đối chiếu và các bài toán thực tế đem ra thử:
[04_bang_chung_ung_dung.md](04_bang_chung_ung_dung.md).

## 7. Tốc độ

Bản ghi 10 phút (300 đoạn): 4,1 giây trên RTX 3050 Ti Laptop, 18 giây trên CPU. Huấn luyện năm mạng của pipeline
A mất khoảng 1 giờ 30 phút trên cùng GPU.
