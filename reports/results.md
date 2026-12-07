# Kết quả (sinh tự động bởi `scripts/05_report.py`)

Mọi số dưới đây đọc từ tệp do các script sinh ra. Cột "Báo cáo gốc" chép từ Bảng II–IV của báo cáo DPL302.

## Dữ liệu

- 35 bản ghi NU-Hive, 5 buổi ghi (một tổ trong một ngày), 5.76 giờ âm thanh.
- 9,143 đoạn 2 giây có nhãn (báo cáo gốc: 13,792 đoạn từ bản Kaggle).
- Tỉ lệ lớp: Tổ bình thường 31.1%, Nghi mất ong chúa 47.1%, Không nghe tiếng ong 21.9% (báo cáo gốc: 39,7 % / 35,2 % / 25,1 %).

## Ba pipeline, chia ngẫu nhiên 70/15/15 như báo cáo

| Pipeline | Mô hình | Accuracy | Macro F1 | KTC 95 % F1 | Báo cáo gốc (Acc / F1) |
|---|---|---|---|---|---|
| A | RegNetY-040 | 0.8404 | 0.7960 | ––– | 0.8321 / 0.7930 |
| A | EfficientNet-B3 | 0.8382 | 0.8028 | ––– | 0.8220 / 0.7789 |
| A | ViT-Base/16 | 0.8397 | 0.7995 | ––– | 0.8224 / 0.7752 |
| A | DenseNet121 | 0.8375 | 0.7961 | ––– | không có |
| A | 1D-CNN (mốc dưới) | 0.8258 | 0.7574 | ––– | không có |
| B | Logistic Regression | 0.7704 | 0.7071 | 0.682–0.731 | 0.8210 / 0.7831 |
| B | KNN | 0.7799 | 0.6794 | 0.653–0.704 | 0.8105 / 0.7650 |
| B | SVM (RBF) | 0.8185 | 0.7575 | 0.734–0.782 | 0.8253 / 0.7892 |
| B | Random Forest | 0.8069 | 0.7087 | 0.683–0.734 | 0.8301 / 0.7955 |
| B | XGBoost | 0.8098 | 0.7220 | 0.697–0.747 | 0.8350 / 0.8014 |
| B | LightGBM | 0.8141 | 0.7351 | 0.711–0.760 | 0.8393 / 0.8052 |
| C | regnety_040+efficientnet_b3 | 0.8491 | 0.8097 | 0.789–0.832 | 0.8379 / 0.8000 |

## Pipeline B, chia theo bản ghi (không bản ghi nào nằm ở hai phần)

| Mô hình | Accuracy | Macro F1 |
|---|---|---|
| Logistic Regression | 0.7638 | 0.6455 |
| KNN | 0.7901 | 0.5985 |
| SVM (RBF) | 0.7826 | 0.6351 |
| Random Forest | 0.8097 | 0.6200 |
| XGBoost | 0.8041 | 0.6340 |
| LightGBM | 0.7994 | 0.6377 |

## Mô hình của web, bỏ hẳn một buổi ghi khi huấn luyện

| Buổi ghi | Số đoạn | Độ đúng từng đoạn |
|---|---|---|
| H1_2018-05-31 | 1142 | 0.1077 |
| H1_2018-06-12 | 3216 | 0.0255 |
| H3_2017-07-12 | 2670 | 0.1109 |
| H3_2017-07-15 | 1593 | 0.1551 |
| H3_2017-07-20 | 522 | 0.0728 |

Kết luận cả bản ghi (10 phút) đúng 0/35 bản ghi.

## Mô hình của web, bản ghi chưa nghe nhưng tổ và ngày đã nghe (`scripts/09_recording_folds.py`)

Năm phần chia theo bản ghi. Độ đúng từng đoạn 0.7538; kết luận cả bản ghi đúng 34/35. Luật "chưa chắc" đánh dấu 9 bản ghi; 26 kết luận còn lại đúng 26. Đây là số của trang web: mỗi bản ghi mẫu được chấm bởi mô hình chưa nghe bản ghi đó. Mô hình đã nghe bản ghi khác của cùng tổ cùng ngày, nên số này không nói gì về tổ lạ.

## Thử chữa cho buổi ghi mới (`scripts/08_cross_session.py`)

Đặc trưng chỉ nhìn dải dưới 4 hoặc 8 kHz, chuẩn hoá trong từng bản ghi, hồi quy logistic; cấu hình được chọn mà không dùng buổi đem ra chấm.

| Buổi ghi chưa gặp | Cấu hình được chọn | Độ đúng từng đoạn | Có tiếng ong hay không | Ong chúa (đoạn có tiếng ong) | Bản ghi đúng |
|---|---|---|---|---|---|
| H1_2018-05-31 | 4k|recording|0.01 | 0.3012 | 0.7119 | 0.4056 | 0/5 |
| H1_2018-06-12 | 8k+level|two-step|1.0 | 0.1197 | 0.6676 | 0.0000 | 0/12 |
| H3_2017-07-12 | 4k|recording|0.01 | 0.3461 | 0.6749 | 0.4756 | 1/10 |
| H3_2017-07-15 | 4k|recording|0.01 | 0.3879 | 0.7828 | 0.4683 | 0/6 |
| H3_2017-07-20 | 4k|recording|0.01 | 0.3812 | 0.7203 | 0.3344 | 0/2 |

Đoán buổi ghi từ một đoạn 2 giây bằng chính các đặc trưng này:

| Đặc trưng | Chuẩn hoá | Đoán đúng buổi | Đoán theo buổi lớn nhất |
|---|---|---|---|
| 4k | none | 0.9970 | 0.3608 |
| 4k | recording | 0.1166 | 0.3608 |
| 8k | none | 0.9978 | 0.3608 |
| 8k | recording | 0.1188 | 0.3608 |
| 8k+level | none | 0.9993 | 0.3608 |
| 8k+level | recording | 0.1188 | 0.3608 |
| 22k | none | 0.9993 | 0.3608 |
| 22k | recording | 0.1277 | 0.3608 |

## Vì sao buổi ghi mới khó (`scripts/07_session_check.py`)

- Đoán buổi ghi từ một đoạn 2 giây (hồi quy logistic trên đặc trưng ResNet50, chia ngẫu nhiên 70/30): 0.9970 (đoán theo buổi lớn nhất: 0.3608).

| Buổi ghi | Ong chúa | Tần số lấy mẫu gốc | Giờ ghi | Năng lượng trên 16,5 kHz (trung vị) | Có tiếng ong hay không, buổi chưa gặp |
|---|---|---|---|---|---|
| H1_2018-05-31 | mất | 32 kHz | 15:00–15:40 | 3.4e-06 | 0.5998 |
| H1_2018-06-12 | có | 32 kHz | 15:00–17:00 | 2.0e-06 | 0.7052 |
| H3_2017-07-12 | mất | 44.1 kHz | 15:00–17:00 | 1.4e-04 | 0.6816 |
| H3_2017-07-15 | mất | 44.1 kHz | 06:10–07:00 | 4.6e-04 | 0.4777 |
| H3_2017-07-20 | có | 44.1 kHz | 06:10–06:20 | 2.2e-04 | 0.6513 |

## Mô hình dùng trong web

- SVM (RBF) trên đặc trưng resnet50.tv_in1k (giữ 1024 chiều), chọn theo macro F1 validation.
- Tập test chia ngẫu nhiên: accuracy 0.8185, macro F1 0.7575.
- Ngưỡng "chắc chắn": xác suất ≥ 0.8 (đoạn validation trên ngưỡng đúng ≥ 90 %).
- Bản trong web được huấn luyện lại trên cả 9143 đoạn sau khi chọn mô hình.

## Tốc độ phân tích một bản ghi 10 phút

- CUDA (NVIDIA GeForce RTX 3050 Ti Laptop GPU): 4.1 giây
- CPU: 18.0 giây

## Hình

- `figures/class_share.png`, `figures/spectrogram_examples.png`, `figures/pipeline_a_curves.png`
- `figures/compare_report.png`, `figures/confusion_web_model.png`, `figures/trust_by_split.png`
