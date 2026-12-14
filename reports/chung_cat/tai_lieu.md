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
- *Sửa ngày 14/12, sau vòng 12 và khi kiểm lại bài:* ý (a) không đứng được. 0,66 ở Bulić là phép thử khói, không đo được độ chính xác (quy tắc 35), và 0,63 của họ chấm từng đoạn 15 giây, không có mốc riêng. Bài cũng cho mô hình thêm thời gian và toạ độ GPS (không có phép bỏ đi để so), và khi chia theo tổ thì tổ cùng trại có thể nằm cả hai phía. Chấm cùng kiểu từng bản ghi, Nghe Tổ được 0,60 (để riêng tổ) và 0,48 (để riêng cả đợt).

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

### 16. Các hệ thống DCASE 2025 cho thiết bị chưa nghe (tìm thêm chiều 14/12)

[Joint feature and output distillation](https://arxiv.org/html/2507.19557v1) · [Device-aware teacher](https://arxiv.org/html/2509.09262v1) · [ContrastASC](https://arxiv.org/html/2510.03728v2)

- Khuôn chung không đổi so với các năm trước: nhiều thầy lớn (PaSST, CP-ResNet), nhãn mềm là trung bình đầu ra của các thầy, trò nhỏ học trên âm thanh đã qua Freq-MixStyle và đáp ứng xung của thiết bị. Có bài dùng tới 12 thầy.
- Một hệ thống thêm bước tinh chỉnh riêng cho từng thiết bị khi biết nhãn thiết bị lúc dùng.
- Với Nghe Tổ: phần "giả lập thiết bị" đã thử ở vòng 10 và là phần duy nhất cho tín hiệu. Phần "nhiều thầy lớn" cần thầy hơn trò thật, mà vòng 8 cho thấy thầy có biểu diễn học sẵn hỏng ở trại ngoài. Ý "tinh chỉnh theo thiết bị" tương ứng với mốc riêng của từng tổ, thứ sản phẩm đã có.

### 17. UrBAN: 10 tổ ở Montréal, hơn 2.000 giờ

[Bài báo](https://arxiv.org/html/2406.03657v2) · [Kho FRDR](https://www.frdr-dfdr.ca/repo/dataset/487f5583-250a-464b-bb71-f2da85410b13) · [GitHub](https://github.com/MuSAELab/UrBAN)

- Giấy phép CC BY 4.0, dùng được cho sản phẩm. Ghi âm liên tục hai năm 2021 và 2022, kèm biên bản kiểm tra (quần thể, tình trạng liên quan ong chúa, sức khoẻ).
- Tải bằng Globus, hơn 200 GB; ổ D hiện còn khoảng 70 GB. Chưa rõ biên bản có ghi ngày mất chúa đủ để làm nhãn hay không.
- Đây là nguồn thêm tổ hợp lệ duy nhất mình biết. Việc cần làm trước khi tải: đọc tệp biên bản kiểm tra (nhỏ) để đếm số tổ có đổi trạng thái ong chúa (quy tắc 30).

### 18. Tự học khi nguồn mới khác nguồn cũ: chỉ có ích khi thầy đã đúng trên nguồn mới (tìm thêm tối 14/12)

[Kumar và cộng sự 2020](https://arxiv.org/abs/2002.11361) · [Chen và cộng sự 2020](https://arxiv.org/abs/2010.03622) · [NOTELA](https://arxiv.org/abs/2302.06658) · [lọc theo đồng thuận](https://arxiv.org/abs/2211.04717) · [BirdCLEF 2025, hạng nhất](https://www.kaggle.com/competitions/birdclef-2025/discussion/583577)

- Lý thuyết và thực nghiệm nói cùng một điều: tự học chỉ kéo trò lên khi nhãn giả của thầy đã đúng rõ hơn may rủi trên nguồn mới. Bắt đầu ở 72 % đúng, cùng quy trình còn tụt xuống 67 % (Chen). Với hồi quy logistic có điều chuẩn, nhảy thẳng sang nguồn mới chỉ thêm 1 đến 2 điểm (31,9 lên 33,0); phải đi qua nhiều nguồn trung gian mới được nhiều (87,9).
- Khi khoảng một nửa nhãn giả sai, dùng hết chúng làm mô hình kém đi; chỉ giữ những mẫu mà hai mô hình khác nhau cùng đồng ý thì mới tăng, và tăng chậm.
- Các đội thắng BirdCLEF được nhiều nhất nhờ nhãn giả lặp lại vài vòng, nhưng thầy của họ đã đạt khoảng 0,87 trên chính nơi ghi mới trước khi tự học; vòng thứ năm không thêm gì.
- Với Nghe Tổ: vòng 11 rơi đúng vào trường hợp xấu (thầy đúng 48,6 % trên NU-Hive), và mức tăng +0,012 bằng cỡ mà Kumar dự báo cho một bước nhảy thẳng. Thành quy tắc 34. Điều kiện để mở lại: có nguồn không nhãn mà thầy đã xếp đúng rõ ràng, đo trước bằng phép thử ngược (huấn luyện trên nhãn giả, chấm lại trên 4 tổ có nhãn).

### 19. Bricout và cộng sự (2024), "Bee Together": cùng 4 tổ SBCM, ba cách chia

[Sensors 24(18):6067](https://www.mdpi.com/1424-8220/24/18/6067)

- Ghép SBCM (4 tổ), NU-Hive (2 tổ) và TBON (4 tổ OSBH) thành 395.836 đoạn 2 giây ở 8 kHz; đây chính là kho BeeTogether mình đang dùng. Câu hỏi: có chúa hay không, từng đoạn 2 giây (bảng 7: không chúa chỉ là trạng thái 1, 13,3 % số đoạn SBCM; đoạn có chúa mới bị từ chối vẫn tính là có chúa, dù lời văn của bài ghi ngược lại).
- Chia ngẫu nhiên 80/20: độ đúng 99,2 %. Để riêng từng tổ: 34 đến 84 % trên 6 tổ NU-Hive và SBCM (bảng 14 cho cả 10 tổ là 0 đến 84,3 %; 4 tổ TBON chỉ có một nhãn); trên 4 tổ SBCM là 80,2 / 67,6 / 34,1 / 75,4 %, và ma trận nhầm lẫn cho thấy mô hình gần như trả lời một đáp án cho cả tổ. Thêm tăng cường dữ liệu không cứu được.
- Mô hình so cặp (hai đoạn của cùng một tổ có cùng trạng thái không) đạt 99 đến 100 % trên tổ để riêng, nhưng cần một đoạn đã biết nhãn của chính tổ đó, và bài không nói hai đoạn của một cặp cách nhau bao lâu.
- Với Nghe Tổ: đây là bằng chứng độc lập cho quy tắc 1 trên đúng 4 tổ của mình. Mình chấm lại gần cùng dạng ở vòng 12 (từng đoạn 1 phút, ngưỡng 0,5, để riêng từng tổ), nhưng tỷ lệ báo động của mình khác hẳn tỷ lệ "không chúa" của bài (đoán một nhãn: 74 / 65 / 77 / 72 % so với khoảng 89 / 86 / 88 / 74 %), nên hai bộ độ đúng không đặt cạnh nhau được (quy tắc 37): 56,2 / 63,2 / 29,4 / 56,3 % cho S1 / S3 / S4 / S5, trong khi trả lời một đáp án cho cả tổ đã được 73,6 / 65,2 / 76,7 / 72,1 %. Độ đúng theo tổ không nói được gì khi tỷ lệ hai trạng thái lệch; AUROC trong tổ của cùng các dự đoán là 0,56 đến 0,67. Ý "so với một đoạn đã biết của chính tổ" chính là mốc 12 giờ mà sản phẩm đã dùng.

### 20. Nolasco và cộng sự (2019), BioME (2026): con số "tổ chưa nghe" cao nhất là trên 2 tổ NU-Hive

[Nolasco 2019, arXiv 1811.06330](https://arxiv.org/abs/1811.06330) · [BioME, arXiv 2602.09970](https://arxiv.org/abs/2602.09970) · [HUnEE-B](https://github.com/MuSAELab/hunee-b)

- Nolasco: NU-Hive có 2 tổ, mỗi tổ đúng một ngày có chúa và một ngày mất chúa. Học trên một tổ, chấm tổ kia: AUC khoảng 0,91 (SVM trên 20 MFCC) và 0,94 (thêm đặc trưng Hilbert-Huang); CNN trên phổ mel dưới 0,5.
- BioME (cùng nhóm với bài 3.285 tổ): chưng cất một mô hình âm thanh lớn (BEATs) thành trò nhỏ 6 triệu tham số; trên câu hỏi có chúa hay không, trò đạt ROC-AUC 0,92, cao hơn thầy (0,75), mô hình SS-AST 0,94, đặc trưng filter-bank thường 0,90. Câu hỏi lấy từ bộ chuẩn HUnEE-B, mà mã nguồn cho thấy dữ liệu là NU-Hive, đọc từ ba thư mục học, kiểm, chấm của một cách chia sẵn tên "beehive_states_fold0-v2-full" (đường dẫn trong `run_experiments.sh`; nhãn lấy từ chữ "NO_QueenBee" trong tên tệp). BioME không ghi tên dữ liệu, chỉ dẫn bài IEEE IoT J 2025 của cùng nhóm; danh sách tệp mỗi phía không có trong mã, chưa mở gói dữ liệu để xem tổ nào ở phía nào.
- Với Nghe Tổ: đây là các con số "tổ chưa nghe" cao nhất tìm được (0,92 đến 0,94), nhưng chúng đứng trên 4 ngày ghi: mỗi trạng thái của mỗi tổ là một ngày, nên "có chúa" trùng với "ngày nào" (quy tắc 7). Vòng 13 kiểm đúng điều này bằng cách cho cùng một mô hình chấm thêm ba ngày khác của tổ N3 mà các bài trên không dùng.

### 21. Tổng quát hoá khi chỉ có vài miền: các bộ chuẩn lớn nói gì

[DomainBed](https://arxiv.org/abs/2007.01434) · [SKADA-Bench](https://arxiv.org/html/2407.11676v4) · [chuẩn hoá theo từng người](https://arxiv.org/html/2210.01081v3) · [CMMN](https://arxiv.org/abs/2105.11856)

- Không phương pháp tổng quát hoá miền nào hơn huấn luyện gộp thông thường quá 1 đến 2 điểm khi chọn mô hình mà không nhìn miền thử. Các phạt bất biến (IRM, V-REx) cần nhiều miền hơn số đặc trưng phụ thuộc miền; 4 tổ không đủ. Khớp với lần 26 (lọc đặc trưng cùng chiều) và quy tắc 13.
- Chuẩn hoá mỗi đơn vị mới bằng thống kê không nhãn của chính nó cho mức tăng lớn nhất (EEG, cơ điện: +3 đến +36 điểm), nhưng phá tín hiệu khi tỷ lệ lớp của đơn vị mới khác lúc học (một ví dụ R² từ 0,21 xuống −0,35). Đây đúng là điều lần 8 và 24 gặp (quy tắc 11), và là lý do sản phẩm chỉ trừ mốc ở mức điểm, lấy từ 12 giờ đầu khi tổ được coi là ổn.
- Bù đáp ứng tần số theo từng máy ghi (CMMN, trừ phổ trung bình dài hạn): +7 đến +12 điểm khi máy ghi lệch. Đặc trưng motion là độ dao động tính trên dB, nên một độ lợi cố định theo dải đã tự triệt tiêu; phần máy lạ còn lại là nhiễu nền và cắt đỉnh (vòng 10, quy tắc 33), thứ CMMN không sửa.
- Phát hiện thay đổi tuần tự (CUSUM) trên điểm đã trừ mốc của từng đơn vị có cơ sở lý thuyết và có số ở chăn nuôi (báo trước 1 đến 5 ngày, ngưỡng chỉnh trên chính dữ liệu thử). Chưa thấy bài nào trên ong. Không thử: với 4 tổ, mỗi tổ một lần mất chúa, không chỉnh được ngưỡng mà không chọn theo may.

### 22. Các kết quả 2024 đến 2026 khác, xếp theo cách chia

- Chia ngẫu nhiên hoặc không nói cách chia, nên không so được: Dai và cộng sự 2026 ([Insects 17(6):612](https://www.mdpi.com/2075-4450/17/6/612)), AUC 0,977 trên SBCM sau tinh chỉnh; cùng bài, mô hình học ở bộ khác đem sang SBCM không bắt được mẫu mất chúa nào. De Luca và Donati 2025 ([arXiv 2509.14061](https://arxiv.org/html/2509.14061v1)), 99,4 % trên SBCM chỉ bằng cảm biến môi trường, tác giả tự ghi là một tổ có thể nằm cả hai phía; đúng cái bẫy của quy tắc 6. Harshit và cộng sự 2025 ([arXiv 2509.17800](https://arxiv.org/html/2509.17800)), tỉa rồi chưng cất CNN trên SBCM, 98,31 % xuống 97,00 % sau khi tỉa và 97,09 % sau chưng cất, cách chia không định nghĩa.
- Để riêng bản ghi, cùng tổ hai phía: một luận văn thạc sĩ ở Ljubljana, F1 0,971.
- Sang trại khác thật: Ormeño-Arriagada và cộng sự 2026 ([Insects 17(6):547](https://www.mdpi.com/2075-4450/17/6/547)), học ở Berlin và NU-Hive, thử ở hai tổ tại Chile: tốt nhất 0,732 độ đúng, nhiều cấu hình dưới mức đoán mò; mô tả cách chia không nhất quán.
- Không tìm thấy AUROC công bố nào trên trại chưa nghe cao hơn 0,63 của Abdollahi 2026 (mục 12).
- Để riêng tổ trên đúng SBCM, ngoài Bricout (mục 19): hai kho GitHub chưa bình duyệt, một cho ROC-AUC theo bản ghi 0,23 đến 0,46 (rừng ngẫu nhiên và SVM trên MFCC), một cho 27 % độ đúng 4 trạng thái. Cùng cách chia đó, mọi số đã công bố đều quanh hoặc dưới mức may rủi.
- Ruvinga 2023 (98,61 %) chấm trên 30 bản ghi chỉ có tổ có chúa: không phải phép phát hiện. Bảng đầy đủ, xếp theo cách chia: [moc_cong_bo.md](moc_cong_bo.md).

### 23. UrBAN, kiểm lại ngày 14/12 sau bản 2 (11/12/2026)

[Trang FRDR](https://www.frdr-dfdr.ca/repo/dataset/ae2d784c-f450-4ea6-9fa5-b97e847a58a0) · [biên bản kiểm tra 2022](https://github.com/MuSAELab/UrBAN/blob/main/data/annotations/inspections_2022.csv)

- Bản 2 đóng gói âm thanh theo từng tổ và từng tháng, mỗi gói tối đa khoảng 10 GB, tải được từng gói qua HTTPS, không cần Globus (đã hỏi máy chủ kích thước hai gói: 7,48 GB và 8,47 GB, có hỗ trợ tải nối). Toàn bộ 1,61 TB. Giấy phép CC BY 4.0.
- Biên bản 2022 ghi "mất chúa" ở 4 trong 10 tổ, đều ngắn và tự hồi: tổ 6, 3690, 3693 được thấy mất chúa ở lần kiểm tra đầu tiên ngày 2/6 (đã chia đàn từ chính các tổ này, ngày chia không ghi), thấy mũ chúa ngày 7/6, thấy chúa lại ngày 14/6; tổ 6 mất chúa lần nữa ngày 11/7 và có chúa ngày 19/7; tổ 3692 mất chúa 11 đến 19/7 (nghi chia đàn tự nhiên). Không có nhãn "chúa mới chưa nhận".
- Danh sách gói cho biết có âm thanh ở đâu: tổ 6 có gói 1 đến 20/6 (từ lúc đã mất chúa đến khi có chúa lại; có lẽ không có ngày có chúa nào trước lần mất đầu, vì ngày 2/6 đã không còn trứng) và 4 đến 12/7 (bao lần thứ hai); 3690 và 3693 có gói 2 đến 7/6 (chỉ phần mất chúa) và 20 đến 25/5 (hai tuần trước, chưa biết chắc còn chúa); 3692 không có âm thanh tháng 7.
- Với Nghe Tổ: đây là nguồn duy nhất đủ quy tắc 30 (mã tổ, ngày, cùng một tổ ở hai trạng thái qua nhiều ngày), ở một trại khác, máy ghi khác, giấy phép dùng được cho sản phẩm. Nhãn chỉ là biên bản kiểm tra cách nhau khoảng một tuần, Lần tháng 6 không biết ngày: 2/6 là lần kiểm tra đầu tiên trong biên bản, ngày chia đàn không ghi, và hôm đó tổ 6 và 3693 đã không còn trứng, nên chúa nhiều khả năng đã đi ít nhất vài ngày trước. Lần tháng 7 của tổ 6 nằm trong khoảng 4 đến 11/7. MSPB thì không dùng được: không lưu âm thanh gốc, giấy phép phi thương mại.

## Rút ra cho Nghe Tổ

| Điều rút ra | Từ bài | Đã đưa vào vòng 7 |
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
| Thêm tổ thật, có ngày mất chúa | 17, 23 | Chờ người dùng cho tải UrBAN |
