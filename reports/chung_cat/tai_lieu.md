# Chưng cất mô hình: người ta làm thế nào, áp dụng vào Nghe Tổ ra sao

Ghi ngày 14/12/2026. Tệp này lưu cách làm của các bài đã công bố để lần sau không phải tìm lại.
Nội dung ghi theo phần tóm tắt và các đoạn tìm được của từng bài, chưa đọc toàn văn; số liệu của người khác chỉ để tham khảo, không dùng làm mốc cho Nghe Tổ.

Ba tệp đi cùng nhau:

- `tai_lieu.md` (tệp này): người ta làm thế nào.
- [nhat_ky_chung_cat.md](nhat_ky_chung_cat.md): mình đã thử gì, ra số bao nhiêu, còn ý nào chờ.
- [quy_tac.md](quy_tac.md): những việc không được làm, kèm lý do.

## Chưng cất là gì, nói gọn

Một mô hình "thầy" chấm cho mỗi mẫu huấn luyện một xác suất (nhãn mềm, ví dụ 0,7) thay cho nhãn cứng 0 hoặc 1. Mô hình "trò" học theo nhãn mềm đó, thường trộn với nhãn cứng. Trò có thể nhỏ hơn thầy (nén mô hình), bằng thầy (tự chưng cất), hoặc nghe ít thông tin hơn thầy (thầy có thông tin ưu tiên).

Chưng cất không tạo ra thông tin mới. Nó chỉ chuyển thứ thầy biết sang trò. Muốn trò giỏi hơn mô hình đang dùng thì thầy phải biết điều mà nhãn cứng không nói được.

## Các bài và cách họ làm

### 1. Hinton, Vinyals, Dean (2015): nhãn mềm và nhiệt độ

[arXiv 1503.02531](https://arxiv.org/abs/1503.02531)

- Cách làm: chia logit của thầy cho nhiệt độ T lớn hơn 1 để xác suất bớt gắt, trò học cùng nhiệt độ đó. Hàm mất mát là tổng có trọng số của phần theo thầy và phần theo nhãn cứng.
- Vì sao có tác dụng: nhãn mềm cho biết mẫu nào "gần giống" lớp khác, là thông tin nhãn cứng không có.
- Với Nghe Tổ: dùng trọng số 0,5 thầy và 0,5 nhãn cứng. Thầy là rừng cây và hồi quy logistic nên xác suất vốn đã mềm, không cần nhiệt độ.

### 2. Bucilă, Caruana, Niculescu-Mizil (2006): nén một tập hợp mô hình

[Bài gốc KDD 2006](https://cs.cornell.edu/~caruana/compression.kdd06.pdf)

- Cách làm: cho một tập hợp lớn nhiều mô hình chấm nhãn cho dữ liệu không nhãn, rồi huấn luyện một mô hình nhỏ trên nhãn đó. Khi không có dữ liệu không nhãn, họ tự sinh mẫu giả cho dữ liệu dạng bảng bằng cách trộn và làm nhiễu mẫu thật (MUNGE).
- Điều kiện: mẫu dùng để chưng cất phải phủ vùng mà mô hình sẽ gặp khi dùng thật.
- Với Nghe Tổ: thầy `big` là tập hợp năm mô hình. Ý "chấm nhãn cho dữ liệu không nhãn của tổ khác" nằm ở hàng chờ (xem nhật ký).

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
- Với Nghe Tổ: chưa thử. Họ đặc trưng `motion` đã được thiết kế để không đổi khi đáp tuyến micro đổi, nên trước khi làm phải kiểm xem điểm thấp trên máy lạ có phải do micro không. Nằm ở hàng chờ.

### 8. BirdCLEF 2025 và 2026: học trò ồn (noisy student) trên bản ghi không nhãn

[Xie và cộng sự 2020, arXiv 1911.04252](https://arxiv.org/abs/1911.04252), [BirdCLEF 2026 bài 340](https://ceur-ws.org/Vol-4283/paper340.pdf), [bài 330](https://ceur-ws.org/Vol-4283/paper330.pdf), [BirdCLEF+ 2025](https://ceur-ws.org/Vol-4038/paper_256.pdf)

- Cách làm: thầy chấm nhãn mềm cho bản ghi không nhãn của miền đích, làm sắc nhãn, trộn với dữ liệu có nhãn để dạy trò, trò thành thầy mới và lặp lại.
- Điều họ ghi lại: lặp nhiều vòng trong cùng một họ mô hình thì hết tác dụng, phải đổi sang thầy khác họ; nhãn giả bị nhị phân hoá làm mô hình quá tự tin.
- Với Nghe Tổ: miền đích là tổ của người dùng. Chưa thử; nằm ở hàng chờ cùng ý số 9.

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

- [Tối ưu CNN cho âm thanh tổ ong, arXiv 2509.17800](https://arxiv.org/pdf/2509.17800): cắt tỉa, lượng tử hoá và chưng cất để mô hình nhỏ và nhanh hơn. Mục tiêu là kích thước, không phải độ đúng.
- [BioME, arXiv 2602.09970](https://arxiv.org/pdf/2602.09970): bộ mã hoá âm thanh sinh vật được chưng cất từng lớp từ thầy lớn, giảm 75 % tham số; có bài kiểm "có ong chúa hay không". Ứng viên làm thầy khác họ cho lần sau.
- [Phát hiện ong chúa bằng cảm biến môi trường, arXiv 2509.14061](https://arxiv.org/pdf/2509.14061): báo trên 99 % chỉ bằng nhiệt độ, độ ẩm. Nhật ký lần 3 của mình cho thấy con số kiểu này sụp về 0,38 đến 0,46 khi chấm trên tổ và đợt chưa nghe, vì cảm biến đi theo lịch thí nghiệm. Không lấy làm căn cứ.
- Không tìm thấy bài nào chưng cất riêng cho việc phát hiện mất chúa bằng âm thanh và chấm trên tổ chưa nghe.

### 12. Abdollahi và cộng sự (2026), Nectar: 3.285 tổ, chấm trên tổ và trại chưa nghe (tìm thêm ngày 14/12)

[arXiv 2609.37845](https://arxiv.org/html/2609.37845v1)

- Dữ liệu: 5.129 bản ghi 15 giây từ 3.285 tổ, 47 trại, máy cầm tay, 10/2024 đến 8/2026; 10,9 % mất chúa. Dữ liệu là kho riêng của công ty, không công khai.
- Cách làm tốt nhất: phổ điều biến trên 128 dải mel (đến 4 kHz), chuẩn hoá bằng thống kê của tập huấn luyện, mạng MobileNetV1 rút gọn. Mỗi bản ghi được chấm riêng, không có mốc của tổ, không gộp theo thời gian.
- Số của họ (AUROC): tổ chưa nghe 0,81; **trại chưa nghe 0,63**. MFCC 0,70 và 0,56. Mô hình học sẵn (AST 0,67 và 0,52; MSM-MAE 0,79 và 0,57) không có lợi thế.
- Quan sát vật lý: trong 160 cặp ghép theo ngày, giờ và cỡ đàn, tổ mất chúa to hơn ở mọi dải mel, khoảng 3 dB dưới 150 Hz và 1 dB ở đỉnh vỗ cánh.
- Với Nghe Tổ: (a) có hơn ba nghìn tổ mà sang trại lạ vẫn chỉ 0,63, nên 0,66 của mình ở Bulić với 4 tổ không phải là kém; (b) họ cũng thấy biểu diễn học sẵn không giúp, khớp vòng 8; (c) ý "to hơn" đã thử ở vòng 9 và không lặp lại được trên 4 tổ SBCM.

### 13. Kho acousticpinn (Mikhaylov): ba cách chia trên NU-Hive và OSBH

[GitHub](https://github.com/drdmitrymikhaylov/acousticpinn-beehive-queen-detection)

- CNN trên log-mel: chia ngẫu nhiên 0,9999; để riêng phiên ghi 0,054; để riêng tổ 0,375. Mô hình 5 đại lượng vỗ cánh: 0,842 / 0,595 / 0,618. Tác giả tự kết luận là chưa đủ để dùng.
- Với Nghe Tổ: một nguồn độc lập xác nhận quy tắc 1 và 12.

### 14. BeeVe (2026): tìm trạng thái âm thanh không cần nhãn

[arXiv 2605.07903](https://arxiv.org/abs/2605.07903)

- Cách làm: mã hoá PaSST đóng băng rồi VQ-VAE học bảng mã không nhãn. Phần tóm tắt chỉ chấm trên bản ghi chưa nghe, không nói chấm trên tổ chưa nghe. Không lấy làm căn cứ.

### 15. Dữ liệu đã kiểm thêm ngày 14/12

- [Mendeley, mất chúa đột ngột ở một đàn ong lai châu Phi](https://data.mendeley.com/datasets/j97khfj656/1): CC BY 4.0, một tổ, 5 ngày có chúa và 1 ngày mất chúa, ghi bằng điện thoại; chỉ có 23 đặc trưng làm sẵn, không có âm thanh gốc. Không dùng được: một ngày mất chúa (quy tắc 7) và không tính được đặc trưng motion.
- [Kaggle, "BeeHive Audio Dataset with Queen and without Queen"](https://www.kaggle.com/datasets/harshkumar1711/beehive-audio-dataset-with-queen-and-without-queen): trang không đọc được bằng công cụ; chưa biết có mã tổ hay không. Cần người mở trang xem trước khi tính tới.
- Không có bộ nào mới trong năm 2026 vừa công khai vừa theo dõi cùng một tổ qua lúc có chúa và mất chúa.
- Tìm thêm về tổng quát hoá miền với ít miền: trên chuỗi thời gian, các phương pháp như CORAL, DANN, MLDG thường không hơn cách huấn luyện thông thường ([In Search of Lost Domain Generalization](https://arxiv.org/pdf/2007.01434)). Không thử.

## Rút ra cho Nghe Tổ

| Điều rút ra | Từ bài | Đã đưa vào vòng 7 |
| --- | --- | --- |
| Thầy và trò đều không được nghe tổ đem chấm | 10, và nhật ký lần 1, 2 | Có, ở mọi lượt |
| Nhãn mềm phải do thầy chấm trên tổ thầy chưa nghe | 10 | Có: `oof`, `own`, `ctx`; `in` để đối chứng |
| Thầy nên có thứ trò không có: nhiều mô hình, hoặc ngữ cảnh | 2, 3 | Có: `big`, `ctx` |
| Trộn nhãn mềm với nhãn cứng | 1, 3 | Có: 0,5 và 0,5 |
| Đo cả "trò theo thầy đến đâu" | 6 | Có |
| Đừng lặp nhiều vòng cùng một họ | 8 | Chỉ làm một vòng |
| Giả lập máy ghi lạ cho thầy | 7 | Chưa, hàng chờ |
| Dùng bản ghi không nhãn của nơi khác | 2, 8, 9 | Chưa, hàng chờ |
