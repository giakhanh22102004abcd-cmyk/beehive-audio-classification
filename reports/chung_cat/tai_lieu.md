# Ghi chú tài liệu

> **Mục tiêu:** giữ lại cách người khác đã làm, để không phải tìm lại và không lặp lại lỗi của họ.\
> **Điểm nhấn:** ở trại chưa nghe, con số tốt nhất tìm được là **0,63**. Gần như mọi con số trên 0,95 đến từ cách chia dữ liệu.

Nội dung ghi theo phần tóm tắt và các đoạn liên quan của từng bài, không phải bản đọc toàn văn, trừ khi mục đó ghi rõ. Bảng so sánh đầy đủ nằm ở [so với các kết quả đã công bố](moc_cong_bo.md); các lần thử dựa trên những ý này nằm ở [nhật ký từng vòng](nhat_ky_chung_cat.md).

## Đọc nhanh: 29 mục, mỗi mục một câu

> **Mục tiêu:** tìm đúng mục cần đọc.\
> **Điểm nhấn:** đọc mục 12, 19 và 21 trước.

| Mục | Về gì | Điểm nhấn cho Nghe Tổ |
| --- | --- | --- |
| [1](#1-hinton-vinyals-dean-2015-nhãn-mềm-và-nhiệt-độ) | Nhãn mềm và nhiệt độ | Trộn nửa nhãn mềm, nửa nhãn cứng |
| [2](#2-bucilă-caruana-niculescu-mizil-2006-nén-một-tập-hợp-mô-hình) | Nén một tập hợp mô hình | Ý "ghép năm mô hình" thử ở vòng 8, không xác nhận |
| [3](#3-lopez-paz-bottou-schölkopf-vapnik-2016-thầy-có-thông-tin-ưu-tiên) | Thầy có thông tin ưu tiên | Thầy của Nghe Tổ biết cả ngày, trò chỉ nghe một phút |
| [4](#4-furlanello-và-cộng-sự-2018-tự-chưng-cất) | Tự chưng cất | Thầy là chính công thức đang phát hành |
| [5](#5-yuan-và-cộng-sự-2020-chưng-cất-gần-với-làm-mềm-nhãn) | Chưng cất gần với làm mềm nhãn | Lợi ích có thể chỉ là điều chuẩn |
| [6](#6-stanton-và-cộng-sự-2021-trò-giống-thầy-chưa-chắc-trò-giỏi) | Trò giống thầy chưa chắc trò giỏi | Phải đo cả hai thứ |
| [7](#7-dcase-task-1-nhóm-cp-jku-và-các-đội-khác-2022-đến-2025-chưng-cất-để-chịu-được-máy-ghi-lạ) | DCASE: chịu máy ghi lạ | Máy ghi giả lập, kết quả gần nhất (vòng 10) |
| [8](#8-birdclef-2025-và-2026-học-trò-ồn-noisy-student-trên-bản-ghi-không-nhãn) | BirdCLEF: học trò ồn | Không đạt ở vòng 11 |
| [9](#9-notela-google-2023-thích-nghi-không-cần-dữ-liệu-nguồn-trên-âm-thanh-sinh-vật) | NOTELA | Tự học trên nơi mới dễ tự khẳng định cái sai |
| [10](#10-pocket-foundation-models-2026-chưng-cất-vào-mô-hình-cây-trên-dữ-liệu-bảng) | Chưng cất vào mô hình cây | Nhãn của thầy phải lấy ngoài phần thầy đã học |
| [11](#11-các-bài-về-tổ-ong) | Các bài về tổ ong | Số 99% bằng cảm biến sụp trên tổ lạ |
| [12](#12-abdollahi-và-cộng-sự-2026-nectar-3285-tổ-chấm-trên-tổ-và-trại-chưa-nghe-tìm-thêm-ngày-1412) | Abdollahi 2026: 3.285 tổ | **Mốc quan trọng nhất: 0,63 ở trại chưa nghe** |
| [13](#13-kho-acousticpinn-mikhaylov-ba-cách-chia-trên-nu-hive-và-osbh) | Kho Mikhaylov | Chia ngẫu nhiên 0,9999, để riêng phiên 0,054 |
| [14](#14-beeve-2026-tìm-trạng-thái-âm-thanh-không-cần-nhãn) | BeeVe | Không chấm trên tổ lạ, không dựa vào |
| [15](#15-dữ-liệu-đã-kiểm-thêm-ngày-1412) | Dữ liệu đã kiểm | Không bộ nào dùng được |
| [16](#16-các-hệ-thống-dcase-2025-cho-thiết-bị-chưa-nghe-tìm-thêm-chiều-1412) | DCASE 2025 | Khuôn chung không đổi |
| [17](#17-urban-10-tổ-ở-montréal-hơn-2000-giờ) | UrBAN | Nguồn duy nhất đủ điều kiện làm trọng tài |
| [18](#18-tự-học-khi-nguồn-mới-khác-nguồn-cũ-chỉ-có-ích-khi-thầy-đã-đúng-trên-nguồn-mới-tìm-thêm-tối-1412) | Tự học khi nguồn mới khác nguồn cũ | Chỉ có ích khi thầy đã đúng trên nguồn mới |
| [19](#19-bricout-và-cộng-sự-2024-bee-together-cùng-4-tổ-sbcm-ba-cách-chia) | Bricout 2024: cùng bốn tổ | Để riêng tổ 34 đến 80%, chia ngẫu nhiên 99% |
| [20](#20-nolasco-và-cộng-sự-2019-biome-2026-con-số-tổ-chưa-nghe-cao-nhất-là-trên-2-tổ-nu-hive) | Nolasco 2019, BioME 2026 | 0,91 đến 0,94 nhưng trên 2 tổ, 4 ngày |
| [21](#21-tổng-quát-hóa-khi-chỉ-có-vài-miền-các-bộ-chuẩn-lớn-nói-gì) | Tổng quát hóa khi ít miền | Không phương pháp nào hơn cách học thông thường quá 1 đến 2 điểm |
| [22](#22-các-kết-quả-2024-đến-2026-khác-xếp-theo-cách-chia) | Các kết quả 2024 đến 2026 khác | Không có AUROC nào ở trại lạ cao hơn 0,63 |
| [23](#23-urban-kiểm-lại-ngày-1412-sau-bản-2-11122026) | UrBAN, kiểm lại | Đã chấm: 0,56 |
| [24](#24-tiếng-ong-khi-mất-chúa-và-khi-sắp-chia-đàn-kanelis-2023-ramsey-2020) | Tiếng ong khi mất chúa, khi sắp chia đàn | Vì sao mất chúa làm tiếng ong đổi, và vì sao một lát cắt không đủ |
| [25](#25-mở-tổ-nhìn-gì-tài-liệu-cho-người-nuôi-và-thú-y) | Mở tổ nhìn gì: tài liệu cho người nuôi và thú y | Bốn chỗ cần nhìn, thấy gì thì làm gì; bệnh thì nhìn bằng mắt |
| [26](#26-bộ-smart-bee-colony-monitor-được-ghi-thế-nào) | Bộ dữ liệu chính được ghi thế nào | Hai máy ghi cùng kiểu; tổ bị mở mỗi ngày lúc chờ nhận chúa |
| [27](#27-micro-trong-tổ-máy-ngoài-vách-keo-ong-pin-và-thẻ-nhớ) | Lắp máy ghi ở tổ thật | Micro bọc lưới trong khung, máy ngoài vách; ba viên AA được chừng ba tháng |
| [28](#28-máy-ghi-tự-chỉnh-âm-lượng-bảng-thông-số-của-max9814) | Máy ghi tự chỉnh âm lượng | Ép nhiều nhất 20 dB rồi thả dần; dựng lại bằng máy tính ở vòng 25 |
| [29](#29-ong-nội-nhịp-cánh-bệnh-bốc-bay-ong-bắp-cày) | Ong nội | Tiếng cao hơn chừng 1,3 lần; bệnh và cách ứng xử khác ong ngoại, nên có dòng riêng trên phiếu việc |

## Chưng cất là gì, nói gọn

> **Mục tiêu:** hiểu khái niệm trước khi đọc các bài.\
> **Điểm nhấn:** chưng cất không tạo ra thông tin mới, chỉ chuyển thứ thầy biết sang trò.

Một mô hình "thầy" chấm cho mỗi mẫu huấn luyện một xác suất (nhãn mềm, ví dụ 0,7) thay cho nhãn cứng 0 hoặc 1. Mô hình "trò" học theo nhãn mềm đó, thường trộn với nhãn cứng. Trò có thể nhỏ hơn thầy (nén mô hình), bằng thầy (tự chưng cất), hoặc nghe ít thông tin hơn thầy (thầy có thông tin ưu tiên).

Chưng cất không tạo ra thông tin mới. Nó chỉ chuyển thứ thầy biết sang trò. Muốn trò giỏi hơn mô hình đang dùng thì thầy phải biết điều mà nhãn cứng không nói được.

## Các bài và cách họ làm

> **Mục tiêu:** với mỗi bài: họ làm gì, ra số nào, dùng được gì.\
> **Điểm nhấn:** dòng "Với Nghe Tổ" ở cuối mỗi mục là phần áp dụng.

### 1. Hinton, Vinyals, Dean (2015): nhãn mềm và nhiệt độ

[arXiv 1503.02531](https://arxiv.org/abs/1503.02531)

- Cách làm: chia logit của thầy cho nhiệt độ T lớn hơn 1 để xác suất bớt gắt, trò học cùng nhiệt độ đó. Hàm mất mát là tổng có trọng số của phần theo thầy và phần theo nhãn cứng.
- Vì sao có tác dụng: nhãn mềm cho biết mẫu nào "gần giống" lớp khác, là thông tin nhãn cứng không có.
- Với Nghe Tổ: dùng trọng số 0,5 thầy và 0,5 nhãn cứng. Thầy là rừng cây và hồi quy logistic nên xác suất vốn đã mềm, không cần nhiệt độ.

### 2. Bucilă, Caruana, Niculescu-Mizil (2006): nén một tập hợp mô hình

[Bài gốc KDD 2006](https://doi.org/10.1145/1150402.1150464)

- Cách làm: cho một tập hợp lớn nhiều mô hình chấm nhãn cho dữ liệu không nhãn, rồi huấn luyện một mô hình nhỏ trên nhãn đó. Khi không có dữ liệu không nhãn, họ tự sinh mẫu giả cho dữ liệu dạng bảng bằng cách trộn và làm nhiễu mẫu thật (MUNGE).
- Điều kiện: mẫu dùng để chưng cất phải phủ vùng mà mô hình sẽ gặp khi dùng thật.
- Với Nghe Tổ: thầy `big` là tập hợp năm mô hình. Ý "chấm nhãn cho dữ liệu không nhãn của tổ khác" đã thử ở vòng 11, không đạt.

### 3. Lopez-Paz, Bottou, Schölkopf, Vapnik (2016): thầy có thông tin ưu tiên

[arXiv 1511.03643](https://arxiv.org/abs/1511.03643), phản biện năm 2024: [arXiv 2408.14319](https://arxiv.org/pdf/2408.14319)

- Cách làm: thầy học trên thông tin chỉ có lúc huấn luyện (x*), trò chỉ thấy thông tin có lúc dùng thật (x). Trò học theo nhãn mềm của thầy, trộn với nhãn cứng bằng hệ số bắt chước λ.
- Bài phản biện 2024 xem lại và thấy lợi ích chủ yếu xuất hiện khi dữ liệu rất ít và ví dụ được dựng sẵn; các ứng dụng thật báo cáo mức tăng nhỏ.
- Với Nghe Tổ: thông tin ưu tiên của thầy là **cả một ngày ngữ cảnh**. Điểm của sản phẩm (trừ mốc 12 giờ đầu, trung bình 24 giờ) đạt 0,81 trong khi một đoạn 1 phút lẻ chỉ 0,57. Nhãn mềm kiểu `ctx` là điểm đó, trò là mô hình nghe từng đoạn.

### 4. Furlanello và cộng sự (2018): tự chưng cất

[arXiv 1805.04770](https://arxiv.org/abs/1805.04770)

- Cách làm: trò có cùng kiến trúc với thầy, học theo đầu ra của thầy, đôi khi lặp vài thế hệ.
- Với Nghe Tổ: thầy `self` là chính công thức đang xuất.

### 5. Yuan và cộng sự (2020): chưng cất gần với làm mềm nhãn

[arXiv 1909.11723](https://arxiv.org/abs/1909.11723)

- Ý chính: một phần lớn lợi ích của chưng cất đến từ việc nhãn bớt gắt (một dạng điều chuẩn), không chỉ từ kiến thức của thầy.
- Với Nghe Tổ: nhãn cứng đổi tức thì tại giờ bắt chúa, còn tiếng tổ đổi dần. Nhãn mềm có thể giảm nhiễu nhãn ở vùng chuyển tiếp. Nếu mọi kiểu nhãn mềm cho kết quả như nhau thì lợi ích chỉ là điều chuẩn.

### 6. Stanton và cộng sự (2021): trò giống thầy chưa chắc trò giỏi

[arXiv 2106.05945](https://arxiv.org/abs/2106.05945)

- Ý chính: tách hai thứ. Độ trung thành là trò giống thầy đến đâu. Độ tổng quát là trò đúng đến đâu trên dữ liệu mới. Hai thứ không đi cùng nhau; bộ dữ liệu dùng để chưng cất ảnh hưởng lớn.
- Với Nghe Tổ: bảng kết quả ghi cả cột "trò theo thầy đến đâu" trên tổ chưa nghe, để biết khi thua thì thua vì trò không theo được thầy hay vì thầy không hơn.

### 7. DCASE Task 1, nhóm CP-JKU và các đội khác (2022 đến 2025): chưng cất để chịu được máy ghi lạ

[Morocutti và cộng sự 2023, arXiv 2305.07499](https://arxiv.org/abs/2305.07499), [báo cáo 2024, arXiv 2409.11964](https://arxiv.org/pdf/2409.11964), [báo cáo 2025, arXiv 2507.19557](https://arxiv.org/html/2507.19557v1)

- Bài toán của họ giống điểm yếu nhất của Nghe Tổ: phân loại âm thanh trên thiết bị ghi chưa từng nghe.
- Cách làm: (a) nhân chập âm thanh huấn luyện với đáp ứng xung của nhiều micro khác nhau (DIR, 66 micro cũ) để giả lập máy ghi lạ; (b) Freq-MixStyle: trộn thống kê theo dải tần giữa các mẫu; (c) huấn luyện vài thầy lớn với các phép tăng cường đó rồi chưng cất cả nhóm vào một trò nhỏ. Bài 2023 báo hai phép (a) và (b) bổ sung cho nhau.
- Với Nghe Tổ: đặc trưng độ dao động không đổi khi đáp tuyến micro đổi, nên ý này chỉ có ích với phần còn lại: nhiễu nền và cắt đỉnh. Đã thử ở vòng 10: tín hiệu tốt nhất từ trước tới nay, qua 4 trong 5 điều kiện.

### 8. BirdCLEF 2025 và 2026: học trò ồn (noisy student) trên bản ghi không nhãn

[Xie và cộng sự 2020, arXiv 1911.04252](https://arxiv.org/abs/1911.04252), [BirdCLEF 2026 bài 340](https://ceur-ws.org/Vol-4283/paper340.pdf), [bài 330](https://ceur-ws.org/Vol-4283/paper330.pdf), [BirdCLEF+ 2025](https://ceur-ws.org/Vol-4038/paper_256.pdf) (chưa mở được toàn văn, không dựa vào)

- Cách làm: thầy chấm nhãn mềm cho bản ghi không nhãn của miền đích, làm sắc nhãn, trộn với dữ liệu có nhãn để dạy trò, trò thành thầy mới và lặp lại.
- Điều họ ghi lại: lặp nhiều vòng trong cùng một họ mô hình thì hết tác dụng, phải đổi sang thầy khác họ; nhãn giả bị nhị phân hóa làm mô hình quá tự tin.
- Với Nghe Tổ: miền đích là tổ của người dùng. Đã thử ở vòng 11, không đạt.

### 9. NOTELA, Google (2023): thích nghi không cần dữ liệu nguồn trên âm thanh sinh vật

[arXiv 2302.06658](https://arxiv.org/pdf/2302.06658v2.pdf)

- Điều họ thấy: phần lớn phương pháp thích nghi quen thuộc (nhãn giả, Tent, SHOT) **không** hơn được mô hình gốc trên dịch chuyển miền thật của âm thanh sinh vật. Biến thể học trò ồn có thêm ràng buộc "điểm gần nhau trong không gian đặc trưng thì nhãn giả giống nhau" là ngoại lệ.
- Với Nghe Tổ: cảnh báo rằng tự huấn luyện trên tổ mới dễ tự khẳng định cái sai. Chỉ thử khi có cách chấm ở trại ngoài.

### 10. Pocket Foundation Models (2026): chưng cất vào mô hình cây trên dữ liệu bảng

[arXiv 2605.18654](https://arxiv.org/pdf/2605.18654)

- Cách làm: trò là cây tăng cường học theo nhãn mềm của thầy lớn.
- Hai điều họ ghi lại, áp dụng thẳng cho mình: nhãn của thầy phải lấy **ngoài phần thầy đã học** (out-of-fold); nếu đầu ra của thầy gần như 0 hoặc 1 thì trò không học thêm gì so với nhãn cứng.
- Với Nghe Tổ: đây là lý do có kiểu nhãn `oof` (thầy chấm tổ mà thầy chưa nghe) đặt cạnh kiểu `in` (thầy chấm lại đúng thứ đã học).

### 11. Các bài về tổ ong

- [Tối ưu CNN cho âm thanh tổ ong, arXiv 2509.17800](https://arxiv.org/pdf/2509.17800): cắt tỉa, lượng tử hóa và chưng cất để mô hình nhỏ và nhanh hơn. Mục tiêu là kích thước, không phải độ đúng.
- [BioME, arXiv 2602.09970](https://arxiv.org/pdf/2602.09970): bộ mã hóa âm thanh sinh vật được chưng cất từng lớp từ thầy lớn, giảm 75% tham số; có bài kiểm "có ong chúa hay không". Ứng viên làm thầy khác họ cho lần sau.
- [Phát hiện ong chúa bằng cảm biến môi trường, arXiv 2509.14061](https://arxiv.org/pdf/2509.14061): báo trên 99% chỉ bằng nhiệt độ, độ ẩm. Nhật ký lần 3 của mình cho thấy con số kiểu này sụp về 0,38 đến 0,46 khi chấm trên tổ và đợt chưa nghe, vì cảm biến đi theo lịch thí nghiệm. Không lấy làm căn cứ.
- Không tìm thấy bài nào chưng cất riêng cho việc phát hiện mất chúa bằng âm thanh và chấm trên tổ chưa nghe.

### 12. Abdollahi và cộng sự (2026), Nectar: 3.285 tổ, chấm trên tổ và trại chưa nghe (tìm thêm ngày 14/12)

[arXiv 2609.37845](https://arxiv.org/html/2609.37845v1)

- Dữ liệu: 5.129 bản ghi 15 giây từ 3.285 tổ, 47 trại, máy cầm tay, 10/2024 đến 8/2026; 10,9% mất chúa. Dữ liệu là kho riêng của công ty, không công khai.
- Cách làm tốt nhất: phổ điều biến trên 128 dải mel (đến 4 kHz), chuẩn hóa bằng thống kê của tập huấn luyện, mạng MobileNetV1 rút gọn. Mỗi bản ghi được chấm riêng, không có mốc của tổ, không gộp theo thời gian.
- Số của họ (AUROC): tổ chưa nghe 0,81; **trại chưa nghe 0,63**. MFCC 0,70 và 0,56. Mô hình học sẵn (AST 0,67 và 0,52; MSM-MAE 0,79 và 0,57) không có lợi thế.
- Quan sát vật lý: trong 160 cặp ghép theo ngày, giờ và cỡ đàn, tổ mất chúa to hơn ở mọi dải mel, khoảng 3 dB dưới 150 Hz và 1 dB ở đỉnh vỗ cánh.
- Với Nghe Tổ: (a) đây là mốc có ý nghĩa nhất cho "trại chưa nghe". Chấm cùng kiểu từng bản ghi, không mốc, Nghe Tổ được 0,60 khi giữ riêng tổ, 0,48 khi giữ riêng cả đợt và 0,50 ở trại UrBAN (vòng 15); (b) họ cũng thấy biểu diễn học sẵn không giúp, khớp vòng 8 và 17; (c) ý "to hơn" đã thử ở vòng 9 và không lặp lại được trên bốn tổ SBCM.
- Cần nhớ khi so: bài cho mô hình thêm thời gian và tọa độ GPS (không có phép bỏ đi để so), và khi chia theo tổ thì tổ cùng trại có thể nằm cả hai phía.

### 13. Kho acousticpinn (Mikhaylov): ba cách chia trên NU-Hive và OSBH

[GitHub](https://github.com/drdmitrymikhaylov/acousticpinn-beehive-queen-detection)

- CNN trên log-mel: chia ngẫu nhiên 0,9999; để riêng phiên ghi 0,054; để riêng tổ 0,375. Mô hình 5 đại lượng vỗ cánh: 0,842 / 0,595 / 0,618. Tác giả tự kết luận là chưa đủ để dùng.
- Với Nghe Tổ: một nguồn độc lập xác nhận quy tắc 1 và 12.

### 14. BeeVe (2026): tìm trạng thái âm thanh không cần nhãn

[arXiv 2605.07903](https://arxiv.org/abs/2605.07903)

- Cách làm: mã hóa PaSST đóng băng rồi VQ-VAE học bảng mã không nhãn. Phần tóm tắt chỉ chấm trên bản ghi chưa nghe, không nói chấm trên tổ chưa nghe. Không lấy làm căn cứ.

### 15. Dữ liệu đã kiểm thêm ngày 14/12

- [Mendeley, mất chúa đột ngột ở một đàn ong lai châu Phi](https://data.mendeley.com/datasets/j97khfj656/1): CC BY 4.0, một tổ, 5 ngày có chúa và 1 ngày mất chúa, ghi bằng điện thoại; chỉ có 23 đặc trưng làm sẵn, không có âm thanh gốc. Không dùng được: một ngày mất chúa (quy tắc 7) và không tính được đặc trưng motion.
- [Kaggle, "BeeHive Audio Dataset with Queen and without Queen"](https://www.kaggle.com/datasets/harshkumar1711/beehive-audio-dataset-with-queen-and-without-queen): trang không đọc được bằng công cụ; chưa biết có mã tổ hay không. Cần người mở trang xem trước khi tính tới.
- Không có bộ nào mới trong năm 2026 vừa công khai vừa theo dõi cùng một tổ qua lúc có chúa và mất chúa.
- Tìm thêm về tổng quát hóa miền với ít miền: trên chuỗi thời gian, các phương pháp như CORAL, DANN, MLDG thường không hơn cách huấn luyện thông thường ([In Search of Lost Domain Generalization](https://arxiv.org/pdf/2007.01434)). Không thử.

### 16. Các hệ thống DCASE 2025 cho thiết bị chưa nghe (tìm thêm chiều 14/12)

[Joint feature and output distillation](https://arxiv.org/html/2507.19557v1) · [Device-aware teacher](https://arxiv.org/html/2509.09262v1) · [ContrastASC](https://arxiv.org/html/2510.03728v2)

- Khuôn chung không đổi so với các năm trước: nhiều thầy lớn (PaSST, CP-ResNet), nhãn mềm là trung bình đầu ra của các thầy, trò nhỏ học trên âm thanh đã qua Freq-MixStyle và đáp ứng xung của thiết bị. Có bài dùng tới 12 thầy.
- Một hệ thống thêm bước tinh chỉnh riêng cho từng thiết bị khi biết nhãn thiết bị lúc dùng.
- Với Nghe Tổ: phần "giả lập thiết bị" đã thử ở vòng 10 và là phần duy nhất cho tín hiệu. Phần "nhiều thầy lớn" cần thầy hơn trò thật, mà vòng 8 cho thấy thầy có biểu diễn học sẵn hỏng ở trại ngoài. Ý "tinh chỉnh theo thiết bị" tương ứng với mốc riêng của từng tổ, thứ sản phẩm đã có.

### 17. UrBAN: 10 tổ ở Montréal, hơn 2.000 giờ

[Bài báo, Scientific Data 2025](https://doi.org/10.1038/s41597-025-04869-1) · [bản arXiv](https://arxiv.org/html/2406.03657v2) · [Kho FRDR](https://www.frdr-dfdr.ca/repo/dataset/487f5583-250a-464b-bb71-f2da85410b13) · [GitHub](https://github.com/MuSAELab/UrBAN)

- Giấy phép CC BY 4.0, dùng được cho sản phẩm. Ghi âm liên tục hai năm 2021 và 2022, kèm biên bản kiểm tra (quần thể, tình trạng liên quan ong chúa, sức khỏe).
- Đây là nguồn thêm tổ hợp lệ duy nhất nhóm biết. Biên bản kiểm tra, cách tải từng gói và kết quả chấm: [mục 23](#23-urban-kiểm-lại-ngày-1412-sau-bản-2-11122026).

### 18. Tự học khi nguồn mới khác nguồn cũ: chỉ có ích khi thầy đã đúng trên nguồn mới (tìm thêm tối 14/12)

[Kumar và cộng sự 2020](https://arxiv.org/abs/2002.11361) · [Chen và cộng sự 2020](https://arxiv.org/abs/2006.10032) · [NOTELA](https://arxiv.org/abs/2302.06658) · [lọc theo đồng thuận](https://arxiv.org/abs/2211.04717) · [BirdCLEF 2025, hạng nhất](https://www.kaggle.com/competitions/birdclef-2025/discussion/583577)

- Lý thuyết và thực nghiệm nói cùng một điều: tự học chỉ kéo trò lên khi nhãn giả của thầy đã đúng rõ hơn may rủi trên nguồn mới. Bắt đầu ở 72% đúng, cùng quy trình còn tụt xuống 67% (Chen). Với hồi quy logistic có điều chuẩn, nhảy thẳng sang nguồn mới chỉ thêm 1 đến 2 điểm (31,9 lên 33,0); phải đi qua nhiều nguồn trung gian mới được nhiều (87,9).
- Khi khoảng một nửa nhãn giả sai, dùng hết chúng làm mô hình kém đi; chỉ giữ những mẫu mà hai mô hình khác nhau cùng đồng ý thì mới tăng, và tăng chậm.
- Các đội thắng BirdCLEF được nhiều nhất nhờ nhãn giả lặp lại vài vòng, nhưng thầy của họ đã đạt khoảng 0,87 trên chính nơi ghi mới trước khi tự học; vòng thứ năm không thêm gì.
- Với Nghe Tổ: vòng 11 rơi đúng vào trường hợp xấu (thầy đúng 48,6% trên NU-Hive), và mức tăng +0,012 bằng cỡ mà Kumar dự báo cho một bước nhảy thẳng. Thành quy tắc 34. Điều kiện để mở lại: có nguồn không nhãn mà thầy đã xếp đúng rõ ràng, đo trước bằng phép thử ngược (huấn luyện trên nhãn giả, chấm lại trên 4 tổ có nhãn).

### 19. Bricout và cộng sự (2024), "Bee Together": cùng 4 tổ SBCM, ba cách chia

[Sensors 24(18):6067](https://www.mdpi.com/1424-8220/24/18/6067)

- Ghép SBCM (4 tổ), NU-Hive (2 tổ) và TBON (4 tổ OSBH) thành 395.836 đoạn 2 giây ở 8 kHz; đây chính là kho Bee Together nhóm đang dùng. Câu hỏi: có chúa hay không, từng đoạn 2 giây (bảng 7: không chúa chỉ là trạng thái 1, 13,3% số đoạn SBCM; đoạn có chúa mới bị từ chối vẫn tính là có chúa, dù lời văn của bài ghi ngược lại).
- Chia ngẫu nhiên 80/20: độ đúng 99,2%. Để riêng từng tổ: 34 đến 84% trên 6 tổ NU-Hive và SBCM (bảng 14 cho cả 10 tổ là 0 đến 84,3%; 4 tổ TBON chỉ có một nhãn); trên 4 tổ SBCM là 80,2 / 67,6 / 34,1 / 75,4%, và ma trận nhầm lẫn cho thấy mô hình gần như trả lời một đáp án cho cả tổ. Thêm tăng cường dữ liệu không cứu được.
- Mô hình so cặp (hai đoạn của cùng một tổ có cùng trạng thái không) đạt 99 đến 100% trên tổ để riêng, nhưng cần một đoạn đã biết nhãn của chính tổ đó, và bài không nói hai đoạn của một cặp cách nhau bao lâu.
- Với Nghe Tổ: đây là bằng chứng độc lập cho quy tắc 1 trên đúng 4 tổ của mình. Mình chấm lại gần cùng dạng ở vòng 12 (từng đoạn 1 phút, ngưỡng 0,5, để riêng từng tổ), nhưng tỉ lệ báo động của mình khác hẳn tỉ lệ "không chúa" của bài (đoán một nhãn: 74 / 65 / 77 / 72% so với khoảng 89 / 86 / 88 / 74%), nên hai bộ độ đúng không đặt cạnh nhau được (quy tắc 37): 56,2 / 63,2 / 29,4 / 56,3% cho S1 / S3 / S4 / S5, trong khi trả lời một đáp án cho cả tổ đã được 73,6 / 65,2 / 76,7 / 72,1%. Độ đúng theo tổ không nói được gì khi tỉ lệ hai trạng thái lệch; AUROC trong tổ của cùng các dự đoán là 0,56 đến 0,67. Ý "so với một đoạn đã biết của chính tổ" chính là mốc 12 giờ mà sản phẩm đã dùng.

### 20. Nolasco và cộng sự (2019), BioME (2026): con số "tổ chưa nghe" cao nhất là trên 2 tổ NU-Hive

[Nolasco 2019, arXiv 1811.06330](https://arxiv.org/abs/1811.06330) · [BioME, arXiv 2602.09970](https://arxiv.org/abs/2602.09970) · [HUnEE-B](https://github.com/MuSAELab/hunee-b)

- Nolasco: NU-Hive có 2 tổ, mỗi tổ đúng một ngày có chúa và một ngày mất chúa. Học trên một tổ, chấm tổ kia: AUC khoảng 0,91 (SVM trên 20 MFCC) và 0,94 (thêm đặc trưng Hilbert-Huang); CNN trên phổ mel dưới 0,5.
- BioME (cùng nhóm với bài 3.285 tổ): chưng cất một mô hình âm thanh lớn (BEATs) thành trò nhỏ 6 triệu tham số; trên câu hỏi có chúa hay không, trò đạt ROC-AUC 0,92, cao hơn thầy (0,75), mô hình SS-AST 0,94, đặc trưng filter-bank thường 0,90. Câu hỏi lấy từ bộ chuẩn HUnEE-B, mà mã nguồn cho thấy dữ liệu là NU-Hive, đọc từ ba thư mục học, kiểm, chấm của một cách chia sẵn tên "beehive_states_fold0-v2-full" (đường dẫn trong `run_experiments.sh`; nhãn lấy từ chữ "NO_QueenBee" trong tên tệp). BioME không ghi tên dữ liệu, chỉ dẫn bài IEEE IoT J 2025 của cùng nhóm; danh sách tệp mỗi phía không có trong mã, chưa mở gói dữ liệu để xem tổ nào ở phía nào.
- Với Nghe Tổ: đây là các con số "tổ chưa nghe" cao nhất tìm được (0,92 đến 0,94), nhưng chúng đứng trên 4 ngày ghi: mỗi trạng thái của mỗi tổ là một ngày, nên "có chúa" trùng với "ngày nào" (quy tắc 7). Vòng 13 kiểm đúng điều này bằng cách cho cùng một mô hình chấm thêm ba ngày khác của tổ N3 mà các bài trên không dùng.

### 21. Tổng quát hóa khi chỉ có vài miền: các bộ chuẩn lớn nói gì

[DomainBed](https://arxiv.org/abs/2007.01434) · [SKADA-Bench](https://arxiv.org/html/2407.11676v4) · [chuẩn hóa theo từng người](https://arxiv.org/html/2210.01081v3) · [Kośmider 2021](https://arxiv.org/abs/2105.11856) · [CMMN](https://arxiv.org/abs/2305.18831)

- Không phương pháp tổng quát hóa miền nào hơn huấn luyện gộp thông thường quá 1 đến 2 điểm khi chọn mô hình mà không nhìn miền thử. Các phạt bất biến (IRM, V-REx) cần nhiều miền hơn số đặc trưng phụ thuộc miền; 4 tổ không đủ. Khớp với lần 26 (lọc đặc trưng cùng chiều) và quy tắc 13.
- Chuẩn hóa mỗi đơn vị mới bằng thống kê không nhãn của chính nó cho mức tăng lớn nhất (EEG, cơ điện: +3 đến +36 điểm), nhưng phá tín hiệu khi tỉ lệ lớp của đơn vị mới khác lúc học (một ví dụ R² từ 0,21 xuống −0,35). Đây đúng là điều lần 8 và 24 gặp (quy tắc 11), và là lý do sản phẩm chỉ trừ mốc ở mức điểm, lấy từ 12 giờ đầu khi tổ được coi là ổn.
- Bù đáp ứng tần số theo từng máy ghi: Kośmider báo khoảng +6 đến +11 điểm khi máy ghi lệch; CMMN là cách cùng họ, làm trên tín hiệu não. Đặc trưng motion là độ dao động tính trên dB, nên một độ lợi cố định theo dải đã tự triệt tiêu; phần máy lạ còn lại là nhiễu nền và cắt đỉnh (vòng 10, quy tắc 33), thứ mà cách bù này không sửa.
- Phát hiện thay đổi tuần tự (CUSUM) trên điểm đã trừ mốc của từng đơn vị có cơ sở lý thuyết và có số ở chăn nuôi (báo trước 1 đến 5 ngày, ngưỡng chỉnh trên chính dữ liệu thử). Chưa thấy bài nào trên ong. Không thử: với 4 tổ, mỗi tổ một lần mất chúa, không chỉnh được ngưỡng mà không chọn theo may.

### 22. Các kết quả 2024 đến 2026 khác, xếp theo cách chia

- Chia ngẫu nhiên hoặc không nói cách chia, nên không so được: Dai và cộng sự 2026 ([Insects 17(6):612](https://www.mdpi.com/2075-4450/17/6/612)), AUC 0,977 trên SBCM; con số "sang trại khác" 92,79% cũng là sau khi tinh chỉnh trên chính SBCM. Đem nguyên mô hình học ở bộ khác sang thì không bắt được mẫu mất chúa nào. De Luca và Donati 2025 ([arXiv 2509.14061](https://arxiv.org/html/2509.14061v1)), 99,4% trên SBCM chỉ bằng cảm biến môi trường, tác giả tự ghi là một tổ có thể nằm cả hai phía; đúng cái bẫy của quy tắc 6. Harshit và cộng sự 2025 ([arXiv 2509.17800](https://arxiv.org/html/2509.17800)), tỉa rồi chưng cất CNN trên SBCM, 98,31% xuống 97,00% sau khi tỉa và 97,09% sau chưng cất, chia 85:15, không nói có tách theo tổ hay không.
- Để riêng bản ghi, cùng tổ hai phía: một luận văn thạc sĩ ở Ljubljana, F1 0,971.
- Sang trại khác thật: Ormeño-Arriagada và cộng sự 2026 ([Insects 17(6):547](https://www.mdpi.com/2075-4450/17/6/547)), học ở Berlin và NU-Hive, thử ở hai tổ tại Chile: tốt nhất 0,732 độ đúng, nhiều cấu hình dưới mức đoán mò; mô tả cách chia không nhất quán.
- Không tìm thấy AUROC công bố nào trên trại chưa nghe cao hơn 0,63 của Abdollahi 2026 (mục 12).
- Để riêng tổ trên đúng SBCM, ngoài Bricout (mục 19): hai kho GitHub chưa bình duyệt (nhóm không giữ lại đường dẫn), một cho ROC-AUC theo bản ghi 0,23 đến 0,46 (rừng ngẫu nhiên và SVM trên MFCC), một cho 27% độ đúng 4 trạng thái. Cùng cách chia đó, mọi số đã công bố đều quanh hoặc dưới mức may rủi.
- Ruvinga 2023 (98,61%) chấm trên 30 bản ghi chỉ có tổ có chúa: không phải phép phát hiện. Bảng đầy đủ, xếp theo cách chia: [moc_cong_bo.md](moc_cong_bo.md).

### 23. UrBAN, kiểm lại ngày 14/12 sau bản 2 (11/12/2026)

[Trang FRDR](https://www.frdr-dfdr.ca/repo/dataset/ae2d784c-f450-4ea6-9fa5-b97e847a58a0) · [biên bản kiểm tra 2022](https://github.com/MuSAELab/UrBAN/blob/main/data/annotations/inspections_2022.csv)

- Bản 2 đóng gói âm thanh theo từng tổ và từng tháng, mỗi gói tối đa khoảng 10 GB, tải được từng gói qua HTTPS, không cần Globus (đã hỏi máy chủ kích thước hai gói: 7,48 GB và 8,47 GB, có hỗ trợ tải nối). Toàn bộ 1,61 TB. Giấy phép CC BY 4.0.
- Biên bản 2022 ghi "mất chúa" ở 4 trong 10 tổ, đều ngắn và tự hồi: tổ 6, 3690, 3693 được thấy mất chúa ở lần kiểm tra đầu tiên ngày 2/6 (đã chia đàn từ chính các tổ này, ngày chia không ghi), thấy mũ chúa ngày 7/6, thấy chúa lại ngày 14/6; tổ 6 mất chúa lần nữa ngày 11/7 và có chúa ngày 19/7; tổ 3692 mất chúa 11 đến 19/7 (nghi chia đàn tự nhiên). Không có nhãn "chúa mới chưa nhận".
- Danh sách gói cho biết có âm thanh ở đâu: tổ 6 có gói 1 đến 20/6 (từ lúc đã mất chúa đến khi có chúa lại; có lẽ không có ngày có chúa nào trước lần mất đầu, vì ngày 2/6 đã không còn trứng) và 4 đến 12/7 (bao lần thứ hai); 3690 và 3693 có gói 2 đến 7/6 (chỉ phần mất chúa) và 20 đến 25/5 (hai tuần trước, chưa biết chắc còn chúa); 3692 không có âm thanh tháng 7.
- Đã tải ngày 14/12, được chủ dự án cho phép: hai tệp biên bản (34 KB) và giây 30 đến 90 của mỗi bản ghi trong 8 gói (tổ 6: 1 đến 20/6 và 4 đến 12/7; 3690 và 3693: 2 đến 7/6 và 4 đến 12/7): 1.623 bản ghi, khoảng 3 GB. Gói của tổ 6 thưa: tháng 6 chỉ có ngày 1 đến 4 và 16 đến 20, tháng 7 chỉ có 7 bản ghi ngày 4/7 rồi ngày 11 và 12/7. Mỗi bản ghi dài khoảng 15 phút, bắt đầu mỗi 30 phút, 16 kHz, 16 bit, một kênh. Không tải cả gói: đọc từng đầu mục của tệp tar bằng yêu cầu tải từng đoạn (`scripts/experiments/urban_fetch.py`). Gói 20 đến 25/5 không tải, vì chưa biết tổ còn chúa hay không.
- **Kết quả chấm (vòng 15 và 17):** mô hình phát hành 0,56 [0,45; 0,73], từng bản ghi không mốc 0,50; ứng viên CNN14 với rừng ngẫu nhiên 0,47. Chi tiết: [nhật ký từng vòng](nhat_ky_chung_cat.md).
- Với Nghe Tổ: đây là nguồn duy nhất đủ quy tắc 30 (mã tổ, ngày, cùng một tổ ở hai trạng thái qua nhiều ngày), ở một trại khác, máy ghi khác, giấy phép dùng được cho sản phẩm. Nhãn chỉ là biên bản kiểm tra cách nhau khoảng một tuần. Lần tháng 6 không biết ngày: 2/6 là lần kiểm tra đầu tiên trong biên bản, ngày chia đàn không ghi, và hôm đó tổ 6 và 3693 đã không còn trứng, nên chúa nhiều khả năng đã đi ít nhất vài ngày trước. Lần tháng 7 của tổ 6 nằm trong khoảng 4 đến 11/7. MSPB thì không dùng được: không lưu âm thanh gốc, giấy phép phi thương mại.

### 24. Tiếng ong khi mất chúa và khi sắp chia đàn: Kanelis (2023), Ramsey (2020)

[Kanelis và cộng sự 2023](https://doi.org/10.3390/biology12111392) ([toàn văn](https://pmc.ncbi.nlm.nih.gov/articles/PMC10669568/)) · [Ramsey và cộng sự 2020](https://doi.org/10.1038/s41598-020-66115-5) ([toàn văn](https://pmc.ncbi.nlm.nih.gov/articles/PMC7298004/))

- Kanelis (đọc toàn văn): 5 đàn ở một trại tại Thessaloniki, ghi lần lượt từng đàn, từ mùa xuân tới mùa thu. Ghi 5 ngày trước khi bắt chúa, 10 ngày không chúa, rồi trả chính chúa đó về và ghi thêm 15 ngày. Tiếng ong đổi trong giờ đầu, mạnh dần trong 5 giờ rồi giữ nguyên; đàn ồn hơn, rõ nhất dưới khoảng 1.080 Hz. Sau khi trả chúa 9 đến 10 ngày thì như cũ.
- Bài so bằng đồ thị phổ và phân bố của từng dải mel, không đưa độ chính xác hay phép kiểm thống kê. Bài cũng dẫn một nhóm khác thấy 15 ngày sau khi thả chúa mới vẫn chưa như cũ.
- Ramsey (đọc tóm tắt, kết quả và phương pháp): cảm biến rung đặt trong tầng ong của 25 tổ, hầu hết ở một trại tại Avignon, hai mùa 2014 và 2015, để báo trước ngày chia đàn. Dùng riêng phổ của một đêm thì chỉ đúng trong mùa chia đàn: ngoài mùa đó có những đêm gần như giống hệt. Dùng diễn biến 10 ngày thì bỏ được giới hạn này. Nhóm đó cũng gộp các giờ trong đêm vì báo nhầm hay rơi vào giờ ong đi làm.
- Với Nghe Tổ: hai bài ủng hộ hai lựa chọn đã có, là so tổ với chính nó lúc trước, và không kết luận từ một lát cắt. Chúng không chứng minh mô hình này đúng. Độ to, thứ Kanelis thấy rõ, không lặp lại được trên bốn tổ SBCM (vòng 9: AUROC 0,505).

### 25. Mở tổ nhìn gì: tài liệu cho người nuôi và thú y

Dùng cho mục *Mở tổ* của trang và mục 6 đến 8 của [hướng dẫn cho người nuôi](../../docs/huong_dan_nguoi_nuoi.md). Lời văn nằm ở [`acts.js`](../../web/static/acts.js) (động tác, phiếu việc) và [`visit.js`](../../web/static/visit.js) (bốn chỗ cần nhìn). Trang ghi nguồn ngay dưới từng động tác và từng phiếu.

| Việc | Con số trên trang | Lấy từ |
| --- | --- | --- |
| Mở thùng | Nắng ấm, tránh chiều muộn và trước cơn giông; trời lạnh thì cầu con non ra ngoài 1–2 phút; nắp đặt ngửa, bẩy từng góc, lấy cầu bìa ra trước, giữ trên miệng thùng, xoay quanh thanh trên dựng đứng | [Đại học Delaware, MAAREC](https://canr.udel.edu/maarec/?p=355) · [Đại học Guelph](https://www.uoguelph.ca/oac/sites/uoguelph.ca.oac/files/Opening_Hives_HBRC_DT.txt) |
| Khói | 2–5 hơi ở cửa, thêm 2–3 hơi khi làm; chờ khoảng 30 giây; khói trắng, mát | [Đại học Florida](https://entnemdept.ufl.edu/media/entnemdeptifasufledu/honeybee/pdfs/39,-July-2017,-Conducting-a-Hive-Inspection%5B1%5D.pdf) · Bee Culture ([chờ khói](https://beeculture.com/off-the-wahl-beekeeping-3/), [khói mát](https://beeculture.com/?p=31708)) |
| Thùng một tầng có ván ngăn | Kéo ván 3–4 cm; nhập đàn qua ván ngăn, sáng hôm sau rút ván | [Sở KHCN Lạng Sơn](https://sokhcn.langson.gov.vn/upload/105367/20240411/flatten-3__Tai_lieu_huong_dan_ky_thuat_nuoi_ong_83a7d.pdf) |
| Rửa đồ nghề, ấu trùng khỏe trông ra sao | Soda giặt 1 kg pha 4,5 lít nước nóng; ấu trùng trắng, cong chữ C | [Đơn vị Ong quốc gia Anh](https://www.sruc.ac.uk/media/r4mpseo1/bpg_2_handling_and_examining_with_healthy_comb_v8_layout_1.pdf) |
| Mất chúa | Cầu thử xem lại sau 3 ngày; chúa tự nuôi đẻ sau 21–29 hoặc 25–35 ngày, trang lấy 28; chúa trong lồng xem lại sau 12–24 giờ | [American Bee Journal](https://americanbeejournal.mydigitalpublication.com/articles/beekeeping-basics-the-queenless-conundrum) · [Đại học California, Davis](https://cambp.ucdavis.edu/knowledge-base/requeening) · Lạng Sơn |
| Ong thợ đẻ | 2–8 trứng một lỗ; nhập qua một tờ báo, xem lại sau khoảng một tuần | Khuyến nông Hoa Kỳ ([dấu hiệu](https://ask.extension.org/kb/faq.php?id=937304), [nhập đàn](https://ask.extension.org/kb/faq.php?id=790722)) · [Đại học bang Washington](https://cahnrs.wsu.edu/descriptive-transcripts/?p=825) |
| Ấu trùng bệnh | Kéo thành sợi từ 2,5 cm; ngâm nước tẩy 1 phần với 5 phần nước; xem lại sau 3 ngày | [Đại học Florida](https://ask.ifas.ufl.edu/publication/IN1272/pdf) · Lạng Sơn · [FAO, sổ tay bệnh ong](https://openknowledge.fao.org/items/73af12ee-b21b-4dd7-a0a5-6e9701cfbb2a) · [Tổ chức Thú y thế giới](https://www.woah.org/en/disease/diseases-of-bees/) |
| Đếm ve | Nửa chén ong là khoảng 300 con, chia ba; từ 3 con trên 100 thì trị; mỗi tháng đếm một lần | [Bộ Nông nghiệp Hoa Kỳ](https://www.ars.usda.gov/pacific-west-area/tucson-az/carl-hayden-bee-research-center/research/varroa/how-to-monitor-sample-and-treat-for-varroa/sugar-shake/) · [Đại học Florida](https://ask.ifas.ufl.edu/publication/IN1257) |
| Trúng thuốc trừ sâu | Chỗ mát và tối, nước đường 1 phần đường 2 phần nước, 100 ml mỗi cầu | Lạng Sơn |

- **Đọc tới đâu.** Các trang được đọc qua bản tóm tắt tự động, không phải từng chữ. American Bee Journal và hai bài Bee Culture thì mới đọc phần trích trong kết quả tìm kiếm. Bản FAO nhóm đọc là bản lưu ở một trang khác; đường dẫn trên là kho chính thức.
- **Phần nhóm tự đặt, không có nguồn:** ngón nào ở mặt nào khi cầm cầu và cách hai bàn tay cầm nắp, dao, bình khói trong hình 3D, tám hình nhận dạng ở *Thấy gì, làm gì* (vẽ bằng máy theo lời tả của các tài liệu trên, không phải ảnh chụp), sáu hình làm mẫu trong phiếu việc (bước làm thì có nguồn; cỡ lồng chúa, dấu chữ X, số khe trên tờ báo là tự chọn), chụp ảnh rồi phóng to để tìm trứng, giữ nguyên chỗ khung có máy ghi, giờ bắt đầu 8:30, 2 phút đi bộ giữa hai tổ, và không lấy mật của tổ nghi trúng thuốc khi chưa hỏi thú y.
- **Chưa hợp với mọi nơi.** Mức 3 con ve trên 100 là mức của Hoa Kỳ cho ong ngoại (*Apis mellifera*). Nhiều tài liệu viết cho thùng chồng tầng; phần cho thùng một tầng chỉ dựa vào Lạng Sơn.
- Chưa có người nuôi hay cán bộ thú y nào xem lại phần này. Vì vậy trang dùng chữ "nghi", và khuyên gọi thú y trước khi dùng thuốc.
- Với Nghe Tổ: các tài liệu này tả dấu hiệu nhìn bằng mắt. Mô hình chưa từng học bệnh ấu trùng, ve hay ngộ độc, nên trang chỉ cách nhìn và cách làm, không để máy đoán bệnh.

### 26. Bộ Smart Bee Colony Monitor được ghi thế nào

[Trang của bộ dữ liệu trên Kaggle](https://www.kaggle.com/datasets/annajyang/beehive-sounds) · [Buổi phỏng vấn tác giả, Beekeeping Today, mùa 6 tập 33](https://www.beekeepingtodaypodcast.com/davidson-fellow-2023-scholarship-recipient-anna-yang-queen-assessment-s6-e33/) · [Bài của quỹ Davidson](https://davidsongifted.org/?p=6192)

| Điều tìm được | Nguồn |
| --- | --- |
| Máy ghi tự làm: ESP32, micro INMP441, cảm biến BME280. Một thiết kế cho cả bộ; tổ ong ngoại ở California | Trang của bộ dữ liệu |
| Ghi vài ngày lúc tổ còn chúa cũ, bắt chúa ra, ghi nhiều nhất 48 giờ không chúa | Phỏng vấn |
| Tráo chúa giữa hai tổ để có lúc đàn chưa nhận chúa | Phỏng vấn |
| Mở tổ mỗi ngày để xem đàn đã nhận chúa chưa; giáo sư Zach Huang xem phim quay lồng chúa rồi quyết định | Phỏng vấn |
| Máy nằm ở đâu trong thùng, mỗi tổ bị mở vào giờ nào | Không nguồn nào nói |
| Chỗ đặt máy trên trang: khung cầu giữa của thùng dưới cùng | [Zhang và cộng sự 2021](https://arxiv.org/abs/2105.10536), 26 tổ, ghi một phút mỗi 15 phút |

- **Đọc tới đâu.** Trang Kaggle đọc phần mô tả qua công cụ tìm kiếm. Buổi phỏng vấn đọc qua bản tóm tắt tự động của bản chép lời, không nghe lại. Khớp với dữ liệu: hai tổ mỗi đợt mất chúa cùng một buổi chiều và nhận chúa mới cùng một giờ.
- **Với Nghe Tổ.** Ba điều phải sửa lời: hai máy ghi là hai chiếc cùng kiểu, không phải hai loại; giờ "đàn đã nhận chúa" chỉ đúng tới khoảng một ngày; tiếng đàn bị quấy rầy lẫn vào phần có vấn đề. Mô hình và mọi con số giữ nguyên ([câu 5 phần phản biện](../../docs/phan_bien.md#5-dữ-liệu-gốc-có-lỗi-gì-không)).

### 27. Micro trong tổ, máy ngoài vách: keo ong, pin và thẻ nhớ

[Książek và cộng sự, Sensors 2025](https://doi.org/10.3390/s25144424) ([toàn văn](https://pmc.ncbi.nlm.nih.gov/articles/PMC12298546/)) · [Terenzi và cộng sự, Veterinary Sciences 2020](https://doi.org/10.3390/vetsci7040168) · [Lapp và cộng sự, Sensors 2023](https://doi.org/10.3390/s23115254)

| Điều tìm được | Nguồn |
| --- | --- |
| Micro để trong tổ phải được che khỏi keo ong và sáp, thường bằng vỏ hay lưới kim loại; chưa có chỗ đặt nào là chuẩn chung | Książek 2025 |
| Một cách đã làm: vỏ gỗ giữa khung cầu có ong non, hai mặt lưới thép mắt 3,2 mm, bên trong là micro cài áo; máy ghi để ngoài | Książek 2025, một tổ, hơn 29 ngày |
| Đoán giờ trong ngày từ tiếng ong: micro trong tổ đúng 98–99%, micro ngoài vách 61–62% (cùng một cách học đơn giản) | Książek 2025 |
| Các cách đặt đã dùng: trên lồng chúa, trên khung trong lồng, trong khung riêng, trong vách có lưới, ngoài thùng | Terenzi 2020, bài tổng quan |
| AudioMoth ghi liền không nghỉ bằng ba viên AA kiềm: 249 giờ ở 8 kHz, 224 giờ ở 16 kHz, 189 giờ ở 32 kHz, trong phòng 21,5 °C | Lapp 2023, bản mạch 1.1.0 |

- **Đọc tới đâu.** Książek đọc toàn văn. Terenzi mới đọc phần nói về chỗ đặt micro. Bảng pin của Lapp đọc qua công cụ đọc trang, trên bản thảo đã được nhận đăng.
- **Phép tính pin và thẻ.** Mỗi giờ năm phút là hai giờ một ngày: 224 giờ chia hai được 112 ngày. Máy vẫn tốn điện lúc nghỉ và trong tổ nóng hơn trong phòng, nên trang nói "chừng ba tháng". WAV 16 kHz, 16 bit, một kênh là 1,92 MB một phút, 230 MB một ngày; thẻ 32 GB chứa 138 ngày.
- **Với Nghe Tổ.** Trang từng vẽ cả máy ghi nằm trong khung mà không nói lấy thẻ ra sao; làm đúng như thế thì mỗi lần lấy thẻ lại phải mở tổ. Nay phần hướng dẫn nói rõ: micro ở trong, pin và thẻ ở ngoài. Nhóm chưa ráp thử bộ nào.
- **Phần nhóm tự đặt, không có nguồn:** năm động tác đặt micro trong hướng dẫn (cắt ô trên một cầu trống, ghim dây trên thanh trên, khía rãnh ở mép thùng, để dây võng dưới hộp, chọn ngày ấm và chờ ong phủ kín cầu rồi mới ghi tiếng khỏe). Chưa làm thử trên tổ thật.
- **Một điều phải để ý.** Cũng bài 2025 thấy hai dải quan trọng nhất để đoán *giờ trong ngày* là quanh 100–150 Hz và 300–500 Hz. Dải thứ hai trùng với dải mà mô hình của Nghe Tổ dựa vào nhiều nhất (300–600 Hz). Đó là thêm một lý do để kết luận theo cả ngày, không theo một giờ.

### 28. Máy ghi tự chỉnh âm lượng: bảng thông số của MAX9814

[Bảng thông số, Analog Devices](https://www.analog.com/media/en/technical-documentation/data-sheets/max9814.pdf) · [Bo bán sẵn của Adafruit](https://learn.adafruit.com/adafruit-agc-electret-microphone-amplifier-max9814/overview)

| Điều tìm được | Nguồn |
| --- | --- |
| Tiếng vượt vạch thì ép xuống trong 1,1 mili giây (tụ 470 nF), giữ 30 mili giây; thời gian giữ không chỉnh được | Bảng thông số |
| Ép nhiều nhất 20 dB | Bảng thông số |
| Thả ra chậm gấp 500, 2.000 hoặc 4.000 lần lúc ép; bo bán sẵn để mức 4.000, tức 4,4 giây với tụ 470 nF | Bảng thông số, Adafruit |

- **Đọc tới đâu.** Đọc phần thông số và phần mô tả của bảng, qua trích đoạn của công cụ tìm kiếm, không đọc trọn tài liệu.
- **Với Nghe Tổ.** Đây là một loại bo micro, không phải mọi máy ghi. Điện thoại và máy ghi âm bỏ túi có cách chỉnh riêng mà hãng không công bố.
- Dựng lại bằng máy tính thì đèn đổi màu ở 9 trong 100 giờ, trong mức cho phép ([vòng 25](nhat_ky_chung_cat.md#vòng-25-lần-49-27122026-máy-ghi-tự-chỉnh-âm-lượng)). Chưa có bo thật nào trong tổ thật.

### 29. Ong nội: nhịp cánh, bệnh, bốc bay, ong bắp cày

Tìm qua PubMed ngày 27/12/2026, trừ hai dòng ghi FAO và Lạng Sơn.

| Điều tìm được | Nguồn |
| --- | --- |
| Ong thợ: ong nội nặng 43,8 mg, đập cánh 306 lần một giây; ong ngoại 77,2 mg và 235 lần (bảng in đơn vị khối lượng là "mm", hẳn là lỗi in) | [Park và cộng sự, BMC Genomics 2015, bảng 1](https://doi.org/10.1186/1471-2164-16-1) |
| Trời nóng, ong thợ của ong nội nhạy hơn và quạt sớm hơn ong ngoại | [Yang và cộng sự 2010](https://doi.org/10.1016/j.jinsphys.2009.12.011) |
| Nghe tiếng trong tổ ong nội mà đoán được đàn đang được cho ăn nước đường loại nào, đúng hơn 90%: tiếng tổ ong nội có mang thông tin, và việc cho ăn cũng làm tiếng đổi | [Yu và cộng sự 2023](https://doi.org/10.1007/s11356-022-23322-z) |
| Bị ong bắp cày lớn tấn công thì tiếng ra hiệu tăng bảy, tám lần; ghi ở Ba Vì, Hà Nội | [Mattila và cộng sự 2021](https://doi.org/10.1098/rsos.211215) |
| Đàn bôi phân thú quanh cửa tổ để chống ong bắp cày lớn; hỏi 72 người nuôi ở Việt Nam vào cuối tháng 8, lúc hay bị tấn công | [Mattila và cộng sự 2020](https://doi.org/10.1371/journal.pone.0242668) |
| Mất chúa thì tỉ lệ ong thợ biết đẻ cao khác thường | [Tan và cộng sự 2012](https://doi.org/10.1007/s00359-012-0710-9) |
| Ấu trùng túi là bệnh nặng nhất khi nuôi ong nội, có khi làm sụp cả đàn | [Huang và cộng sự 2017](https://doi.org/10.1016/j.jip.2017.04.001) |
| Ong nội là vật chủ gốc của ve *Varroa destructor* | [Traynor và cộng sự 2020](https://doi.org/10.1016/j.pt.2020.04.004) |
| Bốc bay là cách ong nội tránh thiếu ăn và kẻ thù; nên soi mũ chúa mỗi tuần; cửa tổ không quá 5 cm² để ngăn ong bắp cày và sâu ăn sáp; ấu trùng túi chưa có thuốc; đõ (khúc gỗ rỗng) chỉ mở được từ đầu trên hay từ đáy, nhấc nắp thường làm gãy bánh tổ dính vách | [FAO 1990, chương 4](https://www.fao.org/4/x0083e/x0083e05.htm) |
| Bốc bay hay gặp tháng 1–4 và 6–9; giữ đủ mật vít nắp và một, hai cầu phấn | [Sở KHCN Lạng Sơn](https://sokhcn.langson.gov.vn/upload/105367/20240411/flatten-3__Tai_lieu_huong_dan_ky_thuat_nuoi_ong_83a7d.pdf) |

- **Đọc tới đâu.** Bài của Mattila 2020 đọc các đoạn nói về Việt Nam trong toàn văn; các bài khác trên PubMed đọc phần tóm tắt; bảng của Park đọc ngay trên trang của bài; chương 4 của FAO đọc qua công cụ đọc trang.
- **Với Nghe Tổ.** Chỉ dùng được con số nhịp cánh để thử ([vòng 31](nhat_ky_chung_cat.md#vòng-31-lần-55-27122026-tiếng-cao-như-ong-nội-thì-đèn-còn-đúng-không)). Không bài nào trong số này ghi tiếng ong nội kèm tình trạng của ong chúa.

### 30. Quay mật, dời trại, chia đàn, trị ve: tiếng đổi bao lâu, phải để ý gì

Tìm qua PubMed ngày 28/12/2026 với các từ mở tổ, xáo động, chuyển trại, quay mật, axit formic, giới thiệu chúa; và đọc lại tài liệu của Lạng Sơn.

| Điều tìm được | Nguồn |
| --- | --- |
| Gõ vào thùng thì nhiệt độ trong tổ tăng hơn 5 °C, CO₂ tăng, độ ẩm giảm chừng 10%: đàn phản ứng rõ khi bị quấy | [Bài về bảng cảm biến không dây cho tổ ong, Sensors 2026](https://doi.org/10.3390/s26061846) |
| Nhiều người nuôi báo ong chết, con non hỏng và mất chúa sau khi dùng axit formic | [Frontiers in Insect Science 2022](https://doi.org/10.3389/finsc.2022.829869) |
| Đàn chở đi theo mùa hoa có nhiều ve và *Nosema ceranae* hơn đàn đứng yên | [Microorganisms 2020](https://doi.org/10.3390/microorganisms9010022) |
| Trại lớn chuyển đàn từ tháng 1 đến tháng 7 để lấy mật; va đập khi chuyển thùng làm ong bốc bay; quay khi chừng 90% số ô đã vít nắp, không quay cầu có chúa, không rũ cầu nhiều ấu trùng, trả cầu về đúng đàn; nhập đàn lúc chập tối, sáng hôm sau rút ván ngăn | [Sở KHCN Lạng Sơn](https://sokhcn.langson.gov.vn/upload/105367/20240411/flatten-3__Tai_lieu_huong_dan_ky_thuat_nuoi_ong_83a7d.pdf) |

- **Đọc tới đâu.** Ba bài trên PubMed đọc phần tóm tắt; tài liệu Lạng Sơn đọc qua công cụ đọc trang. Tài liệu ấy không nói tới nơi mới mấy ngày thì mở kiểm tra, cũng không nói gì về ve.
- **Không tìm thấy** phép đo nào cho biết tiếng ong xáo động bao lâu sau khi mở tổ, quay mật hay chở đi.
- **Với Nghe Tổ.** Đèn nghỉ 24 giờ là mượn luật sau mưa to; ba ngày sau khi dời và bảy ngày sau khi chia, nhập, thay chúa là nhóm tự đặt ([câu 43](../../docs/phan_bien.md#43-quay-mật-dời-trại-chia-đàn-thay-chúa-thì-đèn-có-còn-dùng-được-không)).

## Rút ra cho Nghe Tổ

> **Mục tiêu:** từ tài liệu tới việc đã làm.\
> **Điểm nhấn:** mọi ý đều đã thử hoặc đã đóng, trừ một ý: thêm tổ thật.

| Điều rút ra | Từ mục | Đã làm |
| --- | --- | --- |
| Thầy và trò đều không được nghe tổ đem chấm | 10, và nhật ký lần 1, 2 | Có, ở mọi lượt |
| Nhãn mềm phải do thầy chấm trên tổ thầy chưa nghe | 10 | Có: `oof`, `own`, `ctx`; `in` để đối chứng |
| Thầy nên có thứ trò không có: nhiều mô hình, hoặc ngữ cảnh | 2, 3 | Có: `big`, `ctx` |
| Trộn nhãn mềm với nhãn cứng | 1, 3 | Có: 0,5 và 0,5 |
| Đo cả "trò theo thầy đến đâu" | 6 | Có |
| Đừng lặp nhiều vòng cùng một họ | 8 | Chỉ làm một vòng |
| Giả lập máy ghi lạ cho thầy | 7 | Vòng 10: qua 4 trong 5 điều kiện, chưa nhận |
| Dùng bản ghi không nhãn của nơi khác | 2, 8, 9 | Vòng 11: không đạt, thầy đoán mò trên nguồn mới (mục 18) |
| Chỉ so số cùng cách chia, cùng cách chấm | 19, 20, 22 | Vòng 12, 13 và [moc_cong_bo.md](moc_cong_bo.md) |
| Không kết luận từ một lát cắt; so tổ với chính nó | 24 | Có sẵn: mốc 12 giờ, trung bình 24 giờ |
| Thêm tổ thật, có ngày mất chúa | 17, 23 | Đã chấm ở vòng 15 và 17: 0,56 và 0,47 |
