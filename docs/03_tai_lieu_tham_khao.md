# Tài liệu tham khảo

Mỗi mục ghi rõ nó được dùng vào việc gì trong kho mã này. Mục đánh dấu *(theo báo cáo gốc)* là tài liệu do
báo cáo gốc trích dẫn; bản viết lại không đọc lại toàn văn mà chỉ giữ để người đọc lần theo.

## 1. Dữ liệu

1. **I. Nolasco, E. Benetos.** *To bee or not to bee: an annotated dataset for beehive sound recognition.*
   Zenodo, 2018. doi:[10.5281/zenodo.1321278](https://doi.org/10.5281/zenodo.1321278). Giấy phép CC BY 4.0.
   Nguồn âm thanh và nhãn tay mà `scripts/download_data.py` tải về (phần NU-Hive: 55 tệp nhãn, 35 bản ghi 10 phút có âm thanh, 2 tổ, 5 buổi ghi);
   danh sách tệp và MD5 ở `src/beehive/zenodo_1321278_nuhive.json`.
2. **I. Nolasco, E. Benetos.** *To bee or not to bee: Investigating machine learning approaches for beehive
   sound recognition.* Proceedings of the DCASE 2018 Workshop, 2018. Bài báo đi kèm bộ dữ liệu: mô tả cách gán
   nhãn có ong / không có ong theo từng đoạn thời gian, là cơ sở của quy tắc gán nhãn cửa sổ 2 giây ở
   `src/beehive/dataset.py`.
3. **Y. Klymenko và cộng sự.** *Beehive Buzz Anomalies.* Kaggle, 2024. *(theo báo cáo gốc)* Bộ dữ liệu báo cáo
   gốc dùng (13.792 đoạn 2 giây đã cắt sẵn, ba lớp). Bản viết lại không dùng được bộ này vì trang Kaggle không
   còn truy cập được (lỗi 404 khi kiểm tra); dữ liệu được dựng lại từ nguồn gốc ở mục 1.
4. **I. Kulyk và cộng sự.** *To bee or not to bee: An annotated dataset for beehive sound recognition (v1.0.0).*
   Zenodo, 2021. doi:10.5281/zenodo.4839082. *(theo báo cáo gốc)*

## 2. Âm thanh tổ ong và ong chúa *(theo báo cáo gốc)*

5. T.-T.-H. Phan, H. T. Hoang. *Predicting bee swarming: Leveraging machine learning and audio feature
   extraction.* SOICT, Springer, 2024.
6. T.-T.-H. Phan và cộng sự. *Short-time Fourier transform for detecting the queen bee state.* ICIT, Springer, 2024.
7. H.-T. Ho, M.-T. Pham, Q.-H. Pham, T.-T.-H. Phan. *Evaluating audio feature extraction methods for identifying
   bee queen presence.* SOICT 2023, tr. 1-6.
8. T.-T.-H. Phan và cộng sự. *Investigation on new mel frequency cepstral coefficients features and
   hyper-parameters tuning technique for bee sound recognition.* Soft Computing, 27, tr. 5873-5892, 2023.
9. T.-T.-H. Phan. *Synergistic mel-frequency cepstral coefficients and short-time Fourier transform for enhanced
   bee states detection using machine learning.* ISDS, Springer, 2024.
10. F. Rustam và cộng sự. *Bee detection in bee hives using selective features from acoustic data.* Multimedia
    Tools and Applications, 83, tr. 23269-23296, 2024.
11. H. T. Nguyen, T.-T.-H. Phan. *Mel-PSLA: A novel approach for high-accuracy queenless detection in beehives.*
    ICIT, Springer, 2024.
12. N. Inamdar, M. Managuli, U. Patil. *Deep feature representation for automated plant species classification
    from leaf images.* IJECE, 15(4), tr. 3759-3768, 2025. Ý tưởng "trích đặc trưng bằng CNN, phân loại bằng học
    máy cổ điển" của pipeline B.

## 3. Mô hình

13. K. He, X. Zhang, S. Ren, J. Sun. *Deep Residual Learning for Image Recognition.* CVPR 2016. ResNet50, bộ trích
    đặc trưng 2.048 chiều của pipeline B và của ứng dụng web (`timm`: `resnet50.tv_in1k`).
14. I. Radosavovic và cộng sự. *Designing Network Design Spaces.* CVPR 2020. RegNetY-040 (pipeline A, C).
15. M. Tan, Q. V. Le. *EfficientNet: Rethinking Model Scaling for Convolutional Neural Networks.* ICML 2019.
    EfficientNet-B3 (pipeline A, C).
16. A. Dosovitskiy và cộng sự. *An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale.*
    ICLR 2021. ViT-B/16 (pipeline A).
17. G. Huang, Z. Liu, L. van der Maaten, K. Q. Weinberger. *Densely Connected Convolutional Networks.* CVPR 2017.
    DenseNet121 (pipeline A).
18. D. S. Park và cộng sự. *SpecAugment: A Simple Data Augmentation Method for Automatic Speech Recognition.*
    Interspeech 2019. Che dải thời gian và dải tần số khi huấn luyện pipeline A (`src/beehive/augment.py`).
19. H. Zhang, M. Cisse, Y. N. Dauphin, D. Lopez-Paz. *mixup: Beyond Empirical Risk Minimization.* ICLR 2018.
    Tùy chọn `--mixup` của pipeline A (tắt mặc định).
20. T. Chen, C. Guestrin. *XGBoost: A Scalable Tree Boosting System.* KDD 2016.
21. G. Ke và cộng sự. *LightGBM: A Highly Efficient Gradient Boosting Decision Tree.* NeurIPS 2017.

## 4. Đánh giá

22. B. Efron, R. J. Tibshirani. *An Introduction to the Bootstrap.* Chapman & Hall, 1993. Khoảng tin cậy 95 %
    của macro F1 (`src/beehive/evaluation.py`).
23. S. Kapoor, A. Narayanan. *Leakage and the reproducibility crisis in machine-learning-based science.*
    Patterns, 4(9), 2023. Lý do kho mã đo thêm theo bản ghi và theo buổi ghi: các đoạn 2 giây cắt từ cùng một
    bản ghi rơi vào cả tập huấn luyện lẫn tập kiểm thử khi chia ngẫu nhiên.

## 5. Khả năng dùng trên tổ chưa gặp và bối cảnh ngành (dùng trong `docs/04_bang_chung_ung_dung.md`)

24. I. Nolasco, A. Terenzi, S. Cecchi, S. Orcioni, H. L. Bear, E. Benetos. *Audio-based identification of beehive
    states.* ICASSP 2019, arXiv:1811.06330. Cùng bộ NU-Hive; kết quả trên tổ chưa gặp thấp hơn chia ngẫu nhiên ở
    mọi thí nghiệm.
25. M. Abdollahi, N. Coallier, M. Fraser Franco, T. H. Falk. arXiv:2609.37845, 2026. 5.129 bản ghi của 3.285 tổ ở
    47 trại; AUROC tốt nhất 0,81 trên tổ chưa gặp, 0,63 trên trại chưa gặp.
26. A. Terenzi, S. Cecchi, S. Spinsante. *On the Importance of the Sound Emitted by Honey Bee Hives.* Veterinary
    Sciences, 7(4), 168, 2020. Chỉ đọc phần tóm tắt.
27. *Bee Together* (Sensors, 2024, PMC11435449). Chỉ đọc phần tóm tắt.
28. Số liệu ngành nuôi ong 2025-2026 (Auburn University, Project Apis m., USDA, farmdoc daily; trungtamwto.vn,
    vneconomy.vn, vnbusiness.vn): lấy từ tóm tắt kết quả tìm kiếm, chưa đọc toàn văn; chỉ dùng làm bối cảnh.

## 6. Thư viện

PyTorch, torchvision, timm, librosa, soundfile, scikit-learn, XGBoost, LightGBM, FastAPI, Uvicorn, matplotlib;
phiên bản đã dùng ghim trong `requirements.txt`.
