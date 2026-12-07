# Bằng chứng ứng dụng: doanh nghiệp nuôi ong dùng Nghe Tổ được đến đâu

Tài liệu này trả lời một câu hỏi: với những gì đã đo được, một cơ sở nuôi ong **dùng được Nghe Tổ vào việc gì
ngay bây giờ**, việc gì **chưa**, và **tự kiểm chứng thế nào** trên tổ của mình. Mỗi con số ghi rõ lấy từ tệp nào
của kho mã hoặc từ bài báo nào. Bài báo nào chưa đọc được toàn văn thì ghi rõ là chỉ đọc tóm tắt.

## 1. Tóm tắt một trang

| Câu hỏi | Trả lời | Bằng chứng |
| :--- | :--- | :--- |
| Trên tổ Nghe Tổ đã có bản ghi (cùng tổ, cùng đợt), kết luận cả bản ghi 10 phút đúng bao nhiêu? | **33/35** bản ghi mà mô hình chưa nghe (khoảng tin cậy 95 %: 81 % đến 99 %) | Mục 3.2, `scripts/09_recording_folds.py`, `scripts/06_web_samples.py` |
| Khi Nghe Tổ không gắn "Chưa chắc" thì sao? | **25/25** kết luận đúng (cận dưới 95 %: 86 %) | Mục 3.3 |
| Trên một tổ, một ngày hoàn toàn mới, chưa hiệu chỉnh? | **Chưa dùng được**: 0/35 với mô hình của web, 1/35 sau khi thử chữa | Mục 3.4, `scripts/02_pipeline_b.py`, `scripts/08_cross_session.py` |
| Cần gì để dùng cho tổ mới? | Hiệu chỉnh: ghi âm và mở tổ xác nhận vài lần, rồi huấn luyện lại | Mục 3.5, `scripts/10_calibration.py` |
| Tốc độ có đủ cho trại nhiều tổ? | Bản ghi 10 phút: 4,1 giây (GPU laptop), 18 giây (CPU) | `reports/results.json`, mục `speed` |
| Kết quả này có khớp với nghiên cứu khác không? | Có: các nghiên cứu lớn hơn cũng thấy độ đúng tụt khi sang tổ, trại chưa gặp | Mục 2 |

**Kết luận ngắn:** Nghe Tổ hiện là công cụ **sàng lọc cho tổ đã hiệu chỉnh**, không phải máy phát hiện mất chúa
cho tổ bất kỳ. Doanh nghiệp áp dụng được theo quy trình thí điểm ở mục 6, và có sẵn ô "Bạn mở tổ thấy gì?" trong
ứng dụng để tự đếm tỉ lệ khớp trên tổ của mình.

## 2. Tài liệu nghiên cứu nói gì

| Nguồn | Dữ liệu | Kết quả liên quan | Đã đọc |
| :--- | :--- | :--- | :--- |
| Nolasco, Terenzi, Cecchi, Orcioni, Bear, Benetos. *Audio-based identification of beehive states.* ICASSP 2019. [arXiv:1811.06330](https://arxiv.org/abs/1811.06330) | NU-Hive: 2 tổ, mỗi tổ một ngày có chúa và một ngày mất chúa | Chia theo tổ (học tổ này, chấm tổ kia) cho AUC thấp hơn chia ngẫu nhiên ở mọi thí nghiệm. SVM với MFCC đạt AUC khoảng 0,91 khi sang tổ chưa gặp; CNN với phổ Mel xuống dưới 0,5. Tác giả kết luận khái quát sang tổ mới là thách thức chính | Toàn văn (bản HTML arXiv) |
| Abdollahi, Coallier, Fraser Franco, Falk. *Acoustic Honeybee Queen-State Detection Under Unseen Conditions.* [arXiv:2609.37845](https://arxiv.org/abs/2609.37845), 9/2026 | 5.129 bản ghi 15 giây, 3.285 tổ, 47 trại; 10,9 % mất chúa; ghi bằng thiết bị cầm tay khi kiểm tra tổ; dữ liệu riêng của Nectar Technologies | Tổ chưa gặp: AUROC cao nhất 0,81 (phổ điều biến), bắt được 67 % tổ mất chúa với độ chính xác 30 %. Trại chưa gặp: AUROC cao nhất 0,63. Mô hình âm thanh học sẵn (AST, MSM-MAE) không hơn | Toàn văn (bản HTML arXiv) |
| Terenzi, Cecchi, Spinsante. *On the Importance of the Sound Emitted by Honey Bee Hives.* Veterinary Sciences 7(4):168, 2020. [mdpi.com/2306-7381/7/4/168](https://www.mdpi.com/2306-7381/7/4/168) | Bài tổng quan | Âm thanh trong tổ gắn với các sự kiện như chia đàn; phát hiện ong chúa là một hướng ứng dụng | Chỉ tóm tắt |
| *Bee Together: Joining Bee Audio Datasets for Hive Extrapolation in AI-Based Monitoring.* Sensors, 2024. [PMC11435449](https://pmc.ncbi.nlm.nih.gov/articles/PMC11435449/) | Ghép nhiều bộ âm thanh tổ ong | Tóm tắt nêu: ít bài xét việc suy rộng từ tổ này sang tổ chưa gặp; nhóm dùng học tương phản để giảm ảnh hưởng của "thuộc đàn nào" | Chỉ tóm tắt (trang chặn truy cập tự động) |

Ba điều rút ra, dùng làm khung cho phần đo của kho mã này:

1. **Chia ngẫu nhiên theo đoạn cho số đẹp nhưng không nói gì về tổ mới.** Chính nhóm tạo ra NU-Hive đã thấy điều
   này năm 2019; con số 0,8185 của mô hình web (chia ngẫu nhiên) thuộc loại này.
2. **Ngay cả với 3.285 tổ, sang trại chưa gặp AUROC chỉ còn 0,63.** Vậy kết quả 0/35 của kho mã này trên buổi ghi
   chưa gặp (chỉ có 2 tổ, 5 buổi) là điều dự đoán được, không phải lỗi cài đặt.
3. **Hướng nâng cấp có bằng chứng** là phổ điều biến (modulation spectrogram) và dữ liệu nhiều tổ, không phải mạng
   lớn hơn: mô hình học sẵn lớn không thắng trong nghiên cứu 2026.

## 3. Số đo của kho mã này

Mọi số ở mục này do kho mã sinh ra; bảng đầy đủ ở [reports/results.md](../reports/results.md).

### 3.1. Bốn mức kiểm tra, từ dễ đến khó

| Mức | Mô hình đã nghe gì của tổ đem ra chấm | Kết quả của mô hình web (ResNet50 + SVM) | Tệp |
| :--- | :--- | :--- | :--- |
| 1. Đoạn ngẫu nhiên (như báo cáo gốc) | Các đoạn 2 giây liền kề trong cùng bản ghi | Độ đúng từng đoạn 0,8185 | `reports/tables/pipeline_b.csv` |
| 2. Bản ghi chưa nghe | Bản ghi khác của cùng tổ, cùng ngày | Từng đoạn 0,7538; bản ghi đúng 34/35 | `reports/tables/leave_recording_out*.csv` |
| 3. Ngày mới, đã hiệu chỉnh k bản ghi | k bản ghi của ngày đó, có người xác nhận | Xem mục 3.5 | `reports/tables/calibration_summary.csv` |
| 4. Tổ và ngày chưa nghe | Không gì cả | Từng đoạn 0,0860; bản ghi đúng 0/35 | `reports/tables/leave_session_out*.csv` |

### 3.2. Con số của trang web

38 kết quả trên trang web do `scripts/06_web_samples.py` chấm ở mức 2: âm thanh gốc đi qua đúng đường xử lý của
ứng dụng, bằng mô hình huấn luyện lại không có bản ghi đó. Kết luận khớp ghi chép của người làm dữ liệu ở
**33/35** bản ghi 10 phút (khoảng tin cậy Clopper-Pearson 95 %: 81 % đến 99 %). Trang web hiện "Thực tế đã
ghi" và "Khớp / Chưa khớp" cạnh từng kết luận để người dùng tự kiểm.

Số 34/35 ở bảng 3.1 tính trên các đoạn có nhãn; số 33/35 tính trên cả bản ghi kể cả đoạn
không có nhãn, nên lệch nhau.

### 3.3. Luật "Chưa chắc"

Kết luận bị gắn "Chưa chắc" khi tỉ lệ quyết định nằm sát ngưỡng (trong ±0,15 quanh 0,5 với ong chúa, ±0,10 với
"không có ong"), khi hơn nửa số đoạn mô hình không chắc, hoặc bản ghi ngắn hơn 5 đoạn. Các ngưỡng này đặt trước
khi xem kết quả, không dò trên 35 bản ghi.

- 10/35 bản ghi bị gắn "Chưa chắc"; cả 2 kết luận sai đều nằm trong số này.
- 25/25 kết luận còn lại đúng. Với 0 lỗi trên 25 lần, cận dưới 95 % của tỉ lệ đúng là
  86 % (Clopper-Pearson).

Giới hạn: 35 bản ghi từ 2 tổ là mẫu nhỏ, và các bản ghi cùng ngày không độc lập với nhau, nên khoảng tin cậy trên
là lạc quan.

### 3.4. Tổ và ngày chưa nghe: thử chữa và kết quả

`scripts/08_cross_session.py` thử bỏ dấu vết của thiết bị ghi: chỉ nhìn dải dưới 4 hoặc 8 kHz, chuẩn hoá trong
từng bản ghi, mô hình tuyến tính; cấu hình chọn mà không dùng buổi đem ra chấm.

- Đoán "đây là buổi ghi nào" từ một đoạn 2 giây: 99,7 % khi không chuẩn hoá (kể cả chỉ dùng dải dưới 4 kHz),
  còn khoảng 12 % khi chuẩn hoá theo bản ghi. Vậy dấu vết buổi ghi nằm ở mức âm lượng và dáng phổ chung, không
  chỉ ở tần số lấy mẫu.
- Sau khi bỏ dấu vết đó: độ đúng từng đoạn 27,0 % (mô hình web: 8,2 %), bản ghi đúng 1/35 (mô hình web: 0/35).
  "Có tiếng ong hay không" đạt 69,8 %, thấp hơn mức 78 % của việc luôn trả lời "có tiếng ong".

Kết luận: với 5 buổi ghi của 2 tổ, không cấu hình nào đã thử nhận ra mất chúa ở buổi chưa nghe. Thứ mô hình học
được ở mức 1 và 2 phần lớn là "đây là buổi ghi nào".

### 3.5. Hiệu chỉnh: cần xác nhận mấy bản ghi của một ngày mới

`scripts/10_calibration.py` lấy một buổi ghi ra, huấn luyện lại mô hình web trên bốn buổi còn lại cộng k bản ghi của
buổi đó (coi như người nuôi đã mở tổ và xác nhận k lần), rồi chấm các bản ghi còn lại của buổi.

| Buổi ghi | k = 0 | k = 1 | k = 2 |
| :--- | :--- | :--- | :--- |
| Tổ 1, 31/05/2018 (mất chúa, 5 bản ghi) | 0/5 | 20/20 | 18/18 |
| Tổ 1, 12/06/2018 (có chúa, 12 bản ghi) | 0/12 | 52/66 | 54/60 |
| Tổ 3, 12/07/2017 (mất chúa, 10 bản ghi) | 0/10 | 48/54 | 48/48 |
| Tổ 3, 15/07/2017 (mất chúa, 6 bản ghi) | 0/6 | 30/30 | 24/24 |
| Tổ 3, 20/07/2017 (có chúa, 2 bản ghi) | 0/2 | 1/2 | không đủ bản ghi |
| **Tổng lượt bản ghi đúng** | **0/35** | **151/172 (87,8 %)** | **144/150 (96,0 %)** |

Mỗi ô là số bản ghi còn lại được kết luận đúng, cộng qua các cách chọn k bản ghi (tối đa 6 cách mỗi buổi).

Đọc đúng bảng này: mọi bản ghi của một buổi có cùng tình trạng ong chúa, nên k ≥ 1 đã cho mô hình biết tình trạng
của ngày đó. Bảng chứng minh mô hình **bám được một tổ trong ngày rất nhanh khi được xác nhận một, hai lần**; nó
không chứng minh mô hình sẽ nhận ra lúc tổ đó **chuyển** từ có chúa sang mất chúa. Muốn chứng minh điều đó cần bản
ghi của cùng một tổ trước và sau khi mất chúa, với cùng thiết bị, thứ NU-Hive có quá ít (tổ 1: hai ngày, tổ 3: ba
ngày).

## 4. Dùng được ngay vào việc gì

| Việc | Dùng được? | Điều kiện |
| :--- | :--- | :--- |
| Xếp thứ tự mở tổ trong một đợt kiểm tra, trên tổ đã hiệu chỉnh | Được | Có bản ghi đã xác nhận của tổ đó trong đợt; bỏ qua kết luận "Chưa chắc" hoặc ghi lại |
| Lưu vết: mỗi tổ một kết luận, dải màu 2 giây, tệp kết quả theo ngày | Được | Không cần điều kiện |
| Kiểm tra micro có thu được tiếng ong không | **Chưa** | Chỉ bắt được 29 % số đoạn không có tiếng ong (mục 5, bài toán 4) |
| Phát hiện mất chúa ở tổ chưa từng hiệu chỉnh | **Chưa** | Cần dữ liệu nhiều tổ; xem mục 7 |
| Thay việc mở tổ | **Không** | Mọi kết luận là gợi ý chọn tổ mở trước |

## 5. Bài toán thực tế của doanh nghiệp nuôi ong năm nay, đưa vào và đo

Các bài toán lấy từ tin ngành 2025-2026 (nguồn ở cuối mục; phần bối cảnh đọc từ tóm tắt, chưa đọc toàn văn). Mỗi
bài toán được đưa vào dưới dạng một phép thử trên dữ liệu đang có (`scripts/11_business_cases.py`, bảng
`reports/tables/business_*.csv`). Mọi phép thử dùng mô hình **chưa từng nghe bản ghi đang chấm**, nhưng đã nghe
bản ghi khác của cùng tổ trong cùng ngày (mức "tổ đã hiệu chỉnh" của mục 3).

| # | Bài toán năm nay | Đưa vào thử thế nào | Kết quả đo | Giải quyết được? |
| :- | :--- | :--- | :--- | :--- |
| 1 | Tỉ lệ mất đàn cao, cần biết sớm tổ nào mất chúa để thay chúa kịp | 35 bản ghi 10 phút, chấm bằng mô hình chưa nghe bản ghi đó | 34/35 đúng trên các đoạn có nhãn; 26 kết luận chắc đều đúng | **Một phần**: được trên tổ đã hiệu chỉnh. Tổ và ngày chưa từng nghe: 0/35 (mục 3.3) |
| 2 | Thiếu người, một người phải đi qua nhiều tổ một ngày, không đứng 10 phút mỗi tổ | Cắt bản ghi thành lượt nghe 10 giây, 30 giây, 1 phút, 2 phút | Đúng 89,6 % / 93,1 % / 93,4 % / 94,9 %. Riêng kết luận chắc: 97,4 % / 98,4 % / 99,0 % / 99,0 %, chiếm 58 % đến 70 % số lượt | **Được** trên tổ đã hiệu chỉnh: 30 giây là đủ, lượt "Chưa chắc" thì ghi lại hoặc mở tổ |
| 3 | Ghi âm ngoài bãi có gió, máy phát, xe | Trộn tiếng ồn trắng và tiếng ù trầm vào mọi đoạn ở mức 20, 10, 0 dB | Tiếng ù trầm (máy, xe): 34/35 ở 20 dB, 33/35 ở 10 dB, 29/35 ở 0 dB. Tiếng ồn trắng (xì, gió rít, mưa): 20/35 ở 20 dB, 10/35 ở 10 dB, 19/35 ở 0 dB; khi đó gần như mọi kết luận bị gắn "Chưa chắc" (còn 5, 0, 0 kết luận chắc; 5 cái đó đều đúng) | **Một phần**: chịu được tiếng ù trầm tới mức ồn ngang tiếng ong một phần mười (10 dB). **Không** chịu được tiếng xì phủ cả dải tần, kể cả khi nhỏ; điểm tốt duy nhất là máy tự báo "Chưa chắc" thay vì kết luận sai một cách tự tin |
| 4 | Micro đặt sai, tổ bỏ đi: máy có biết là không nghe thấy ong? | 1.999 đoạn được gắn nhãn không có tiếng ong | Chỉ bắt được 584 đoạn (29,2 %); 692 trong 7.144 đoạn có ong bị gọi nhầm là trống (9,7 %) | **Chưa**: không dùng Nghe Tổ để phát hiện tổ trống hay micro hỏng |
| 5 | Trại lớn, hàng trăm tổ: máy tính thường có xử lý kịp không? | Đo thời gian phân tích bản ghi 10 phút | 18,0 giây trên CPU laptop, 4,1 giây trên GPU RTX 3050 Ti. Một giờ máy chạy: 200 bản ghi 10 phút hoặc 2.000 bản ghi 1 phút trên CPU | **Được** |
| 6 | Dữ liệu trại là bí mật kinh doanh | Xem ứng dụng gửi gì ra ngoài | Tệp ghi âm chỉ gửi tới máy chủ chạy trên chính máy của trại (`/api/analyze` ở 127.0.0.1); thứ duy nhất trang tải từ ngoài là phông chữ của Google Fonts | **Được** |
| 7 | Ve Varroa, thuốc trừ sâu, mất đàn hàng loạt | Không thử được: NU-Hive không có nhãn bệnh hay ký sinh | Không có số đo | **Không**: ngoài phạm vi. Nghe Tổ chỉ trả lời có chúa hay mất chúa |
| 8 | Mật ong xuất khẩu: thuế chống bán phá giá, kiểm tra pha trộn, truy xuất nguồn gốc | Không thử được: đây là bài toán hoá phân tích và sổ sách | Không có số đo | **Không**: âm thanh tổ không nói gì về mật. Tệp kết quả theo ngày chỉ là một dòng nhật ký chăm sóc tổ |

Đọc bảng này: bốn việc Nghe Tổ làm được (1, 2, 5, 6) đều có chung một điều kiện là tổ đã được hiệu chỉnh trong đợt
kiểm tra. Hai việc đo ra kết quả xấu (4, và 1 ở tổ chưa gặp) được ghi nguyên. Hai việc lớn nhất của ngành năm nay
(7, 8) nằm ngoài khả năng của một bộ nghe tiếng mất chúa, và tài liệu này không nhận là giải quyết được.

Nguồn bối cảnh: khảo sát mất đàn của Auburn University và Project Apis m., báo cáo đàn ong của USDA, farmdoc daily;
trungtamwto.vn, vneconomy.vn, vnbusiness.vn về mật ong Việt Nam xuất sang Mỹ.

## 6. Quy trình thí điểm để doanh nghiệp tự kiểm chứng

1. **Chọn tổ.** Ít nhất 10 tổ, trong đó có tổ đang mất chúa hoặc sắp thay chúa (nếu không có tổ mất chúa thì
   không đo được khả năng phát hiện).
2. **Ghi âm đúng cách.** Micro trong thùng hoặc sát cửa tổ, từ 30 giây trở lên (mục 5, bài toán 2), cùng một thiết bị và vị trí cho mọi tổ; tránh lúc gió rít hoặc mưa (bài toán 3).
3. **Mở tổ và ghi lại thực tế** ngay sau khi ghi âm: có chúa, mất chúa.
4. **Tải bản ghi lên ứng dụng, bấm ô "Bạn mở tổ thấy gì?".** Ứng dụng đếm "Đã xác nhận n bản ghi, Nghe Tổ khớp m"
   và lưu trên máy.
5. **Đọc kết quả theo hai nhóm:** kết luận thường và kết luận "Chưa chắc".
6. **Ngưỡng chấp nhận đề xuất:** sau ít nhất 30 bản ghi đã xác nhận, kết luận không gắn "Chưa chắc" khớp từ 90 %
   trở lên, và có ít nhất 5 bản ghi của tổ mất chúa trong số đó. Không đạt thì Nghe Tổ chưa hợp với thiết bị và
   giống ong của cơ sở; gửi lại dữ liệu đã xác nhận để huấn luyện lại (mục 3.5).

Bước 1 đến 5 làm được bằng ứng dụng hiện tại. Bước huấn luyện lại hiện phải chạy script; chưa có nút trong ứng dụng.

## 7. Nâng cấp tiếp theo, xếp theo bằng chứng

| Nâng cấp | Vì sao | Cần gì |
| :--- | :--- | :--- |
| Dữ liệu nhiều tổ, nhiều ngày, nhiều thiết bị | Nghiên cứu 2026 đạt AUROC 0,81 trên tổ chưa gặp nhờ 3.285 tổ; kho mã này có 2 | Dữ liệu thí điểm của doanh nghiệp, hoặc bộ công khai khác (cần tải thêm) |
| Phổ điều biến thay cho ảnh Log-Mel qua ResNet50 | Là đặc trưng tốt nhất ở cả hai cách chia trong nghiên cứu 2026 | Viết thêm đặc trưng, đo lại bốn mức |
| Nút "học tổ của tôi" trong ứng dụng | Mục 3.5 cho thấy hiệu chỉnh là thứ làm kết quả đúng | Lưu bản ghi đã xác nhận, huấn luyện lại bộ phân loại (dưới 2 phút) |
| Chạy trong trình duyệt hoặc đóng gói cài đặt | Người nuôi ong không cài Python | Chuyển mô hình sang ONNX |
