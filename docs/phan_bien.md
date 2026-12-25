# Hỏi và đáp phản biện: 21 câu khó

> **Mục tiêu:** trả lời trước những câu mà người có chuyên môn sẽ hỏi, mỗi câu có số và chỗ để tự kiểm.\
> **Điểm nhấn:** mô hình nhận ra được vấn đề trên tổ lạ (AUROC 0,81); chưa chắc ở loại máy ghi lạ (0,69); **chưa có bằng chứng** ở một đợt thay chúa khác (0,59) hay một trại khác (0,56).

Mọi con số chính ở đây tính lại được bằng một lệnh, chỉ cần Python: `python scripts/check_report.py`.

| Nhóm câu hỏi | Câu |
| --- | --- |
| Phép đo có đúng không | [1. AUROC là gì](#1-auroc-081-nghĩa-là-gì-sao-không-báo-độ-chính-xác) · [2. Rò rỉ dữ liệu](#2-dữ-liệu-kiểm-tra-có-bị-lộ-vào-phần-học-không) · [3. Cỡ mẫu](#3-chỉ-có-bốn-tổ-thì-kết-luận-được-gì) · [4. Khoảng tin cậy](#4-khoảng-95-được-tính-thế-nào-có-lạc-quan-không) |
| Mô hình học cái gì | [5. Vì sao tiếng ong đổi](#5-vì-sao-mất-chúa-lại-làm-tiếng-ong-đổi) · [6. Mốc riêng](#6-lấy-mốc-của-chính-tổ-đem-chấm-có-phải-là-nhìn-trước-đáp-án-không) · [7. Học mùa](#7-có-khi-nào-mô-hình-học-mùa-chứ-không-học-ong-chúa) · [8. Học micro](#8-có-khi-nào-mô-hình-học-chiếc-micro) · [9. Cảm biến](#9-vì-sao-bỏ-nhiệt-độ-và-độ-ẩm) · [10. Học sâu](#10-vì-sao-không-dùng-học-sâu) |
| So với bên ngoài | [11. Trại khác](#11-đem-sang-trại-khác-thì-sao) · [12. Bài báo 99%](#12-nhiều-bài-báo-đạt-9599-sao-ở-đây-chỉ-081) |
| Có chọn số đẹp không | [13. Mô hình điểm cao hơn](#13-trong-bảng-có-mô-hình-điểm-cao-hơn-sao-không-dùng) · [14. Chọn mô hình](#14-thử-nhiều-lần-thì-có-phải-chỉ-công-bố-lần-đẹp-nhất) · [15. Luật ghi trước](#15-luật-ghi-trước-có-kiểm-chứng-được-không) · [16. Mốc 3 giờ, 8 bản ghi](#16-hình-cho-thấy-mốc-3-giờ-tốt-hơn-12-giờ-sao-không-đổi) |
| Dùng được không | [17. Nhắc nhầm](#17-thực-tế-sẽ-nhắc-nhầm-bao-nhiêu) · [18. Không có tiếng ong](#18-bước-nhận-ra-không-có-tiếng-ong-tốt-tới-đâu) · [19. Trình duyệt và Python](#19-trang-web-và-bản-python-có-cho-cùng-kết-quả) · [20. Tái lập](#20-người-khác-chạy-lại-có-ra-đúng-số-không) · [21. Điều gì đổi kết luận](#21-điều-gì-sẽ-làm-nhóm-đổi-kết-luận) |

## Phép đo có đúng không

> **Mục tiêu:** kiểm chính cái thước trước khi tin con số.\
> **Điểm nhấn:** bốn tổ, hai ngày bắt chúa. Đây là giới hạn lớn nhất, và không mô hình nào sửa được nó.

### 1. AUROC 0,81 nghĩa là gì, sao không báo độ chính xác?

**Lấy ngẫu nhiên một giờ tổ có vấn đề và một giờ yên ổn, máy cho giờ có vấn đề điểm cao hơn 81 trên 100 lần.** Đoán mò được 50.

Độ chính xác dễ gây hiểu lầm khi hai nhóm lệch nhau. Ở đây 65% số giờ được chấm là yên ổn, nên một chương trình luôn nói "ổn" đã đúng 65% mà không phát hiện được gì. Ở mức theo dõi, máy đúng 76%, tức chỉ hơn cách nói bừa đó 11 điểm. Vì vậy báo cáo nêu AUROC, rồi nêu riêng tỉ lệ bắt được và tỉ lệ nhắc nhầm.

*Tự kiểm:* `check_report.py`, ba bảng đầu và hai bảng "Mức theo dõi", "Mức báo động".

### 2. Dữ liệu kiểm tra có bị lộ vào phần học không?

**Tổ đem chấm không bao giờ nằm trong phần học. Nhưng ở phép thử giữ riêng từng tổ, "người anh em" của nó thì có, và nhóm nói rõ điều đó.**

- Mọi bước chuẩn hoá được tính lại trong từng lượt, chỉ từ các tổ dùng để học.
- Hai vạch nhắc của mỗi tổ được đặt từ ba tổ còn lại.
- S1 và S4 bị bắt chúa trong cùng một buổi chiều, S3 và S5 vào một ngày khác. Giữ riêng S4 thì S1 vẫn ở phần học. Đó là lý do phải có phép thử thứ ba: giấu cả hai tổ cùng đợt, điểm còn **0,59**.
- Mỗi loại máy ghi cũng dùng cho hai tổ. Giấu cả loại máy ghi, điểm còn **0,69**.

*Tự kiểm:* cách chia ở [`src/beehive/protocols.py`](../src/beehive/protocols.py); học lại cả ba phép thử bằng `python scripts/check_training.py`.

### 3. Chỉ có bốn tổ thì kết luận được gì?

**Kết luận được rất ít, và báo cáo giữ đúng mức đó.** 1.184 giờ được chấm nghe thì nhiều, nhưng chỉ có 4 tổ và 2 ngày bắt chúa.

Nhóm kiểm bằng **phép dịch thời gian**: giữ nguyên điểm của máy, trượt nhật ký ong chúa của mỗi tổ dọc theo thời gian, rồi xem điểm thật có nổi hơn các lần trượt không. Bảng dưới là AUROC trong từng tổ, ở câu yếu hơn của tổ đó.

| Phép thử | S1 | S3 | S4 | S5 | p một phía | Đọc là |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Giữ riêng từng tổ | 0,72 | 0,72 | 0,86 | 0,86 | **0,017** | Khó giải thích bằng may rủi |
| Giữ riêng loại máy ghi | 0,59 | **0,33** | 0,80 | 0,82 | **1,00** | Chưa chắc: S3 xếp ngược |
| Giữ riêng cả đợt | 0,39 | 0,62 | 0,59 | 0,82 | **0,121** | May rủi vẫn giải thích được |

Hai điều cần nói thẳng:

- **p = 1,00 là số suy biến.** S3 thấp hơn mọi lần trượt nên p của riêng nó bằng 1, và cách gộp đã ghi trước biến cả phép thử thành 1. Nhóm không đổi cách gộp sau khi đã thấy. Vì vậy 0,69 ở loại máy ghi lạ chỉ được đọc là *chưa chắc*, dù khoảng 95% của nó nằm trên 0,50.
- **p = 0,017 cũng có giới hạn.** Một điểm giả chỉ tăng đều theo giờ cũng cho S3 p = 0,006. Riêng S1 và S4, nơi điểm giả kiểu đó không qua được, p là 0,06.

Vì vậy trang này không viết "phát hiện mất chúa", chỉ viết "nhắc kiểm tra".

*Tự kiểm:* bảng "Phép dịch thời gian" của `check_report.py`; [`round14_claims_placebo.csv`](../reports/tables/round14_claims_placebo.csv), luật ở đầu tệp [`round14_claims.py`](../scripts/experiments/round14_claims.py).

### 4. Khoảng 95% được tính thế nào, có lạc quan không?

**Lấy mẫu lại 1.000 lần theo từng ngày của từng tổ, vì các giờ trong một ngày giống nhau. Có, khoảng này vẫn lạc quan.** Nó giữ nguyên bốn tổ và hai loại máy ghi, nên không tính phần dao động khi gặp tổ khác. Hãy đọc nó như cận dưới của độ bất định.

Với cỡ dữ liệu này, chênh lệch dưới 0,03 giữa hai cách làm được coi là nhiễu. Một ví dụ: chỉ làm tròn các đặc trưng xuống 16 bit, một việc không liên quan gì tới ong, đã làm điểm ở loại máy ghi lạ đổi từ 0,691 thành 0,703.

*Tự kiểm:* `bootstrap_ci` trong [`evaluation.py`](../src/beehive/evaluation.py); [`round16_noise_column.csv`](../reports/tables/round16_noise_column.csv).

## Mô hình học cái gì

> **Mục tiêu:** hiểu vì sao tiếng ong đổi, rồi loại dần những thứ mô hình có thể học thay cho ong chúa: đáp án, mùa, micro, lịch.\
> **Điểm nhấn:** màu âm học mùa và micro, cảm biến học lịch. Độ dao động bớt được hai thứ đầu nhưng chưa hết hẳn.

### 5. Vì sao mất chúa lại làm tiếng ong đổi?

**Vì cả đàn đổi cách hoạt động, và điều này đã được một nhóm khác đo.** [Kanelis và cộng sự 2023](https://doi.org/10.3390/biology12111392) bắt chúa ra khỏi 5 đàn ở Thessaloniki, Hy Lạp, rồi ghi âm liên tục. Tiếng ong đổi ngay trong giờ đầu, mạnh dần trong 5 giờ rồi giữ nguyên; phần đổi rõ nhất nằm dưới khoảng 1.080 Hz.

| Bài đó thấy | Bốn tổ của nhóm |
| --- | --- |
| Đổi trong 1 đến 5 giờ | S4 được nhắc sau 4 giờ, S3 sau 18 giờ, S1 sau 48 giờ |
| Đàn ồn hơn | Không lặp lại được: độ to chỉ đạt AUROC 0,505 ([vòng 9](../reports/chung_cat/nhat_ky_chung_cat.md)) |
| Trả chính chúa cũ về, 9–10 ngày sau tiếng ong mới như trước | Ở đây là chúa mới. S4 gần giống: mọi lần nhắc nhầm sau khi đàn nhận chúa đều nằm trong 6 ngày đầu. S1 thì không |

Ba điều cần biết khi dùng bài này làm chỗ dựa:

- Bài so bằng hình, không đưa độ chính xác hay phép kiểm thống kê, và cũng chỉ đo ở một trại.
- Chính bài đó dẫn một nhóm khác (Cejrowski) thấy điều ngược lại: 15 ngày sau khi thả chúa mới, tiếng ong vẫn chưa như cũ.
- Bắt chúa phải mở tổ, mà bảng dữ liệu của bốn tổ không ghi những lần mở tổ khác. Vài giờ đầu có thể lẫn tiếng đàn bị quấy rầy.

*Tự kiểm:* bài báo đọc được toàn văn trên [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC10669568/); thêm ở [mục 24 của ghi chú tài liệu](../reports/chung_cat/tai_lieu.md#24-tiếng-ong-khi-mất-chúa-và-khi-sắp-chia-đàn-kanelis-2023-ramsey-2020).

### 6. Lấy mốc của chính tổ đem chấm, có phải là nhìn trước đáp án không?

**Có dùng một thông tin, và đó là thông tin người nuôi thật sự có: lúc lắp máy, tổ đang ổn.** Mốc là trung bình 12 giờ đầu, trước khi bắt chúa. Các giờ làm mốc không được tính vào điểm. Sau đó máy không biết gì về trạng thái của tổ.

- Tổ S5 mất chúa sớm nên mốc chỉ có 2 giờ.
- Trung bình 24 giờ chỉ nhìn về quá khứ, không dùng giờ sau.
- Trong lúc đánh giá, cửa sổ 24 giờ có chứa vài giờ làm mốc; trong sổ trên trang web thì không. Tính đúng như sổ, điểm trên tổ lạ là 0,805 thay vì 0,811, làm tròn đều là 0,81. Hai phép thử kia gần như không đổi: 0,692 thay vì 0,691 và 0,595 thay vì 0,594.
- Nếu người nuôi lấy mốc lúc tổ *đã* mất chúa thì sổ sẽ sai. Trang web nhắc điều này ngay ở ô đánh dấu mốc.

*Tự kiểm:* các dòng "tính đúng như sổ" của `check_report.py`; `baseline_mask` và `add_scores` trong [`experiment.py`](../src/beehive/experiment.py).

### 7. Có khi nào mô hình học mùa chứ không học ong chúa?

**Có một phần, và nhóm đo được phần đó.** Nhãn "có chúa" gồm hai giai đoạn: chúa cũ đầu mùa và chúa mới cuối mùa. Mô hình chỉ cần phân biệt đầu mùa với cuối mùa là đã trông có vẻ giỏi.

| Mô hình, trên tổ chưa nghe | Mất chúa so với đầu mùa | Mất chúa so với cuối mùa | Đầu mùa so với cuối mùa, đều ổn (lý tưởng 0,50) |
| --- | ---: | ---: | ---: |
| Mô hình phát hành | 0,78 | 0,82 | **0,64** |
| LightGBM trên màu âm | 0,42 | 0,93 | **0,97** |

![Hai câu hỏi và phép kiểm mùa cho cả 16 mô hình](../reports/figures/season.png)

Mô hình thứ hai đạt 0,84 khi chấm gộp nhưng thật ra chỉ nghe ra mùa. Nhóm chọn mô hình theo câu trả lời *yếu hơn* trong hai câu để tránh bẫy này. Mô hình phát hành vẫn còn 0,64 ở cột cuối, nên phần học mùa chưa hết hẳn.

*Tự kiểm:* [`season_check.csv`](../reports/tables/season_check.csv) có đủ ba cột cho cả 15 mô hình.

### 8. Có khi nào mô hình học chiếc micro?

**Có, nếu dùng màu âm, nên mô hình phát hành không dùng.** Khi đổi loại máy ghi, năm mô hình học từ màu âm đều xếp *ngược chiều* trong từng tổ (AUROC 0,36 đến 0,44). Đặc trưng dao động giữ được chiều đúng (0,54 đến 0,58 khi chấm từng bản ghi).

Dao động không miễn nhiễm hẳn:

- Cho tiếng ong đi qua một máy ghi giả lập, mỗi đặc trưng lệch trung vị 0,36 độ lệch chuẩn.
- Gặp máy ghi lạ, điểm tụt từ 0,81 xuống 0,69, và tổ S3 xếp ngược chiều (0,33, xem [câu 3](#3-chỉ-có-bốn-tổ-thì-kết-luận-được-gì)).
- Ở phép thử này, trừ mốc của tổ không giúp: 0,64 xuống 0,59. Chỉ việc gộp cả ngày mới kéo lên 0,69.

![Đổi loại máy ghi: màu âm xếp ngược chiều, độ dao động thì không](../reports/figures/recorder.png)

*Tự kiểm:* [`ml_zoo_acoustic.csv`](../reports/tables/ml_zoo_acoustic.csv) và [`ml_zoo_motion.csv`](../reports/tables/ml_zoo_motion.csv), các dòng `device`; ba con số cuối ở [`final.json`](../reports/final.json).

### 9. Vì sao bỏ nhiệt độ và độ ẩm?

**Vì chúng học thuộc lịch thí nghiệm.** Chia ngẫu nhiên, cảm biến đạt AUROC 1,00. Sang tổ lạ còn 0,46, sang tổ và đợt lạ còn 0,38, tệ hơn đoán mò. Ngày nào nóng, ngày nào mất chúa đều do lịch quyết định, nên mô hình nhớ ngày chứ không nhớ ong. Ứng dụng chỉ hiện số đo cạnh kết luận để người nuôi đối chiếu.

![Cảm biến học thuộc lịch](../reports/figures/environment.png)

Ghép cảm biến vào âm thanh cũng không giúp: trên tổ lạ được 0,51, còn chỉ âm thanh được 0,52 (cùng một mô hình LightGBM, chấm từng bản ghi, chưa trừ mốc). Có một con số trông khá hơn, 0,65 ở loại máy ghi lạ. Nhưng ở phép thử đó, tổ bị bắt chúa cùng ngày vẫn nằm trong phần học, nên lịch vẫn lọt vào.

*Tự kiểm:* [`env_ablation.csv`](../reports/tables/env_ablation.csv) có đủ sáu cách chia.

### 10. Vì sao không dùng học sâu?

**Đã thử cả hai kiểu, và chưa kiểu nào đứng vững ngoài bốn tổ.**

- *Học từ đầu* (EfficientNet-B0 trên phổ âm): 0,45 trên tổ lạ khi chấm từng bản ghi, 0,37 sau khi trừ mốc và gộp ngày. Bốn tổ quá ít: mạng học nhanh nhất là "đây là tổ nào".
- *Biểu diễn học sẵn* (CNN14, đã nghe hai triệu đoạn âm thanh): tuỳ bộ phân loại đặt lên trên, đạt 0,63 đến 0,84 trên tổ lạ. Bản tốt nhất rơi về 0,47 ở trại mới, xem [câu 13](#13-trong-bảng-có-mô-hình-điểm-cao-hơn-sao-không-dùng).

*Tự kiểm:* [`deep.csv`](../reports/tables/deep.csv), [`season_check.csv`](../reports/tables/season_check.csv).

## So với bên ngoài

> **Mục tiêu:** đặt kết quả cạnh trại khác và cạnh các bài đã công bố, cùng cách chấm.\
> **Điểm nhấn:** ở nơi mô hình chưa từng nghe, chấm cùng kiểu: bài lớn nhất 0,63, Nghe Tổ 0,50.

### 11. Đem sang trại khác thì sao?

**Chưa chứng minh được. AUROC 0,56, khoảng 0,45 đến 0,73.** Nhóm đem nguyên mô hình phát hành chấm ba tổ của bộ UrBAN 2022 ở Montréal: trại khác, máy ghi khác, không chỉnh gì.

| Tổ | AUROC trong tổ | p dịch thời gian | Cần biết |
| --- | ---: | ---: | --- |
| 3690 | 0,99 | 0,002 | Mất chúa vào tháng 6, có chúa vào tháng 7: chưa biết là nghe ra chúa hay nghe ra mùa |
| 3693 | 0,27 | 0,83 | Ngược chiều. 66% bản ghi tháng 6 bị coi là "không có tiếng ong" |
| 6 | 0,14 | 0,87 | Ngược chiều. Đây là tổ duy nhất có hai trạng thái trong cùng một tháng |
| Trung bình ba tổ | 0,47 | | Không gộp p: cả ba tổ cùng mất chúa một đợt vào tháng 6 |

Ở hai tổ 3690 và 3693, trong những ngày có chúa, 20% số bản ghi bị báo động và 49% bị nhắc theo dõi: nhiều hơn hẳn ở bốn tổ California. Theo luật viết trước khi chấm, kết luận là *phép đo này chưa cho biết được*, không phải "đã thất bại" và càng không phải "đã thành công".

Trại Bulić (Slovenia, 2026) chỉ được dùng làm phép thử khói vì quá ít phiên ghi so sánh được với nhau.

*Tự kiểm:* bảng "Trại mới" của `check_report.py`; [`round15_urban.py`](../scripts/experiments/round15_urban.py) có luật ở đầu tệp.

### 12. Nhiều bài báo đạt 95–99%, sao ở đây chỉ 0,81?

**Vì cách chia dữ liệu, không phải vì mô hình.** Cũng dữ liệu này, chia ngẫu nhiên thì mô hình của nhóm đạt 0,92, còn LightGBM trên toàn bộ đặc trưng đạt 1,00. Khi đó phút kế bên của cùng bản ghi nằm trong phần học.

![Cách chia dữ liệu quyết định điểm số](../reports/figures/ladder.png)

Muốn so công bằng phải cùng cách chia và cùng đơn vị chấm. Bài lớn nhất về chủ đề này (3.285 tổ, 47 trại) đạt **0,63** ở trại chưa nghe, chấm từng đoạn 15 giây. Con số cùng kiểu của Nghe Tổ, từng bản ghi một phút không có mốc ở trại mới, là **0,50**, tức là đoán mò. Con số 0,81 có thêm mốc riêng và gộp cả ngày nên không được đặt cạnh số của các bài.

![Ở trại lạ, bài tốt nhất tìm được đạt 0,63; Nghe Tổ đạt 0,50](../reports/figures/published.png)

*Tự kiểm:* [bảng so sánh với 13 nguồn](../reports/chung_cat/moc_cong_bo.md); [`published_auroc.csv`](../reports/tables/published_auroc.csv) ghi rõ từng số đọc ở đâu.

## Có chọn số đẹp không

> **Mục tiêu:** cho thấy con số công bố không phải con số may mắn nhất.\
> **Điểm nhấn:** có mô hình điểm cao hơn trên bốn tổ. Nó rơi về 0,47 ở trại mới.

### 13. Trong bảng có mô hình điểm cao hơn. Sao không dùng?

**Vì đã đem nó ra trại mới, và lợi thế đó biến mất.** Biểu diễn CNN14 với rừng ngẫu nhiên hơn mô hình phát hành ở cả ba phép thử trên bốn tổ, rồi xuống dưới mức đoán mò ở Montréal.

| Phép thử | CNN14 + rừng ngẫu nhiên | Mô hình phát hành |
| --- | ---: | ---: |
| Tổ lạ | **0,84** | 0,81 |
| Loại máy ghi lạ | **0,77** | 0,69 |
| Đợt thay chúa lạ | **0,80** | 0,59 |
| **Trại mới ở Montréal** | 0,47 | **0,56** |

![Mô hình đẹp nhất qua ba phép thử trên bốn tổ rơi về 0,47 ở trại mới](../reports/figures/models.png)

Nhóm chỉ tìm ra nó ngày 25/12/2026, khi chấm lại cả 15 mô hình bằng thước đo của sản phẩm; trước đó nó bị loại vì chỉ được chấm từng bản ghi. Vì nó được tìm thấy *sau khi* nhìn số, nhóm viết luật rồi chấm nó ở trại mới đúng một lần. Ở đó nó kém 0,10 (khoảng −0,25 đến +0,02), nên cũng chưa thể nói nó tệ hơn hẳn. Điều nói được là: thứ hạng trên bốn tổ này không cho biết mô hình nào tốt hơn ở nơi khác.

*Tự kiểm:* bảng cuối của `check_report.py`; [`season_check.csv`](../reports/tables/season_check.csv); [`round17_shelf_candidate.py`](../scripts/experiments/round17_shelf_candidate.py) có luật ở đầu tệp, chạy lại được không cần âm thanh.

### 14. Thử nhiều lần thì có phải chỉ công bố lần đẹp nhất?

**Không. Mô hình phát hành được chọn ở lần thử 11, chưa đổi từ đó, và 41 lần thử đều được công bố.**

- Nhóm so 24 cấu hình, chọn bằng kiểm định lồng nhau: tổ đem chấm không tham gia bước chọn. Tính cả bước chọn, điểm là **0,77**, thấp hơn 0,81. Con số 0,77 mới là giá trị của *cả quy trình*.
- Vòng tìm kiếm rộng hơn, 41 cấu hình, đạt 0,84 chung nhưng câu mất chúa tụt còn 0,71, nên bị loại.
- Mọi lần thử, kể cả lần thua, đều có một dòng trong [nhật ký](../reports/nhat_ky_huan_luyen.md).

*Tự kiểm:* [`ml_nested.csv`](../reports/tables/ml_nested.csv) và [`ml_nested_round2.csv`](../reports/tables/ml_nested_round2.csv), cột `monitor_all`.

### 15. "Luật ghi trước" có kiểm chứng được không?

**Với phép thử mô hình phát hành ở trại mới (vòng 15) thì có dấu vết trên Git. Với các vòng khác thì không.**

| Giờ, ngày 14/12/2026 | Việc | Kiểm ở đâu |
| --- | --- | --- |
| 21:46 | Ghi luật | [`a628215`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/a628215) |
| 22:02 | Bổ sung phạm vi dữ liệu đã tải, không đổi luật | [`4711ecf`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/4711ecf) |
| 22:07 | Tính xong điểm của mô hình | Chỉ có trong máy của nhóm |

Kết quả được thêm vào kho ngày 25/12/2026. Giờ của commit do máy người viết ghi, nên đây là bằng chứng yếu hơn việc đăng ký trước ở một bên thứ ba.

Các vòng 6 đến 14 và vòng 17 cũng ghi luật ở đầu tệp, nhưng luật và kết quả nằm trong cùng một lần đẩy lên. Người ngoài không có cách nào kiểm thứ tự, nên hãy đọc chúng như lời kể của nhóm. Những vòng sau sẽ làm như vòng 15: đẩy luật lên trước.

*Tự kiểm:* mở hai commit trong bảng, rồi so với luật ở đầu tệp [`round15_urban.py`](../scripts/experiments/round15_urban.py) bây giờ.

### 16. Hình cho thấy mốc 3 giờ tốt hơn 12 giờ, sao không đổi?

**Vì đổi theo hình là chọn theo may rủi.** Mốc 3 giờ đạt 0,83, mốc 12 giờ đạt 0,81, chênh dưới 0,03. Với bốn tổ, thử đủ nhiều cách thì thế nào cũng có một cách trông tốt hơn. Mốc 12 giờ được định từ đầu để phủ gần trọn một nửa ngày đêm.

![Có mốc hơn hẳn không có mốc; mốc dài hơn không tốt hơn](../reports/figures/mark_sweep.png)

Cũng vì lý do đó, 8 bản ghi mỗi ngày (0,76) trông tốt hơn 12 bản (0,71) không có nghĩa là nên ghi ít đi. Ghi ít thì kết quả tuỳ vào giờ ghi: [hình theo số bản ghi mỗi ngày](../reports/figures/per_day.png) vẽ cả khoảng từ tệ nhất tới tốt nhất.

*Tự kiểm:* [`final_sweep.csv`](../reports/tables/final_sweep.csv), [`final_sampling.csv`](../reports/tables/final_sampling.csv).

## Dùng được không

> **Mục tiêu:** biết trước khi dùng thật thì điều gì sẽ xảy ra.\
> **Điểm nhấn:** coi lời nhắc là thứ tự ưu tiên khi đi kiểm tra, không phải kết luận về từng tổ.

### 17. Thực tế sẽ nhắc nhầm bao nhiêu?

**Trên bốn tổ: mức theo dõi nhầm 19% số giờ yên ổn, mức báo động nhầm 11%. Con số này rất khác nhau giữa các tổ.** S3 bị nhắc nhầm 46% số giờ trước khi mất chúa; S1 chỉ 7%. Nhầm nhiều hơn vào buổi tối (27%) và khi trong tổ 25–32 °C (29%).

Tính theo số lần thì dễ hình dung hơn: S1 và S4, hai tổ có hơn 300 giờ yên ổn, mỗi tổ bị nhắc nhầm khoảng **1,5 đợt một tuần**. S3 và S5 có quá ít giờ yên ổn (54 và 25) để tính theo tuần.

![Trong 100 giờ có vấn đề và 100 giờ yên ổn, máy nhắc bao nhiêu](../reports/figures/per_hundred.png)

![Nhắc nhầm và bắt đúng theo điều kiện lúc ghi](../reports/figures/weather.png)

Người có 20 tổ nên coi lời nhắc là thứ tự ưu tiên khi đi kiểm tra, không phải kết luận về từng tổ.

*Tự kiểm:* [`final_replay.csv`](../reports/tables/final_replay.csv); số đợt mỗi tuần ở [`round14_claims_events.csv`](../reports/tables/round14_claims_events.csv).

### 18. Bước nhận ra "không có tiếng ong" tốt tới đâu?

**Kém. AUROC khoảng 0,68, và chỉ loại được 19% số đoạn không có ong.** Bù lại, nó giữ được 94% số đoạn có ong. Bước này học từ hai tổ NU-Hive vì bốn tổ chính không có đoạn nào vắng ong. Ở trại mới nó còn coi 66% bản ghi tháng 6 của tổ 3693 là vắng ong. Hãy nghe lại bản ghi khi kết luận trông lạ.

*Tự kiểm:* [`ml_bee.csv`](../reports/tables/ml_bee.csv).

### 19. Trang web và bản Python có cho cùng kết quả?

**Có. Trên 40 bản ghi thử, hai bên cho cùng kết luận và cùng nhãn từng đoạn 5 giây; xác suất lệch nhau nhiều nhất 0,007.** Toàn bộ phần lệch đến từ một cột đặc trưng chỉ chứa nhiễu làm tròn (`spread:mfcc_mean_0`). Bỏ hẳn cột đó rồi học lại, điểm đổi tối đa 0,01, nằm trong mức nhiễu.

*Tự kiểm:* [`tests/test_browser_engine.py`](../tests/test_browser_engine.py), [`round16_noise_column.csv`](../reports/tables/round16_noise_column.csv).

### 20. Người khác chạy lại có ra đúng số không?

**Có.** Ngày 25/12/2026, nhóm huấn luyện lại từ cùng bộ đặc trưng trên một máy khác hệ điều hành (kết quả gốc làm trên Windows, chạy lại trên Linux). Bảy cách chia và bảng theo số tổ học đều khớp từng ô đã công bố.

| Muốn kiểm | Lệnh | Cần gì |
| --- | --- | --- |
| Từ điểm từng giờ ra các con số | `python scripts/check_report.py` | Chỉ Python |
| Từ đặc trưng ra điểm từng giờ | `python scripts/check_training.py` | `requirements.txt`, khoảng 3 phút |
| Từ âm thanh ra đặc trưng | [các bước 01 và 02](quan_ly_van_hanh.md#6-chạy-lại-từ-đầu) | tải 20,7 GB âm thanh |

Bước cuối cùng nhóm mới chạy trên máy gốc, chưa chạy lại trên máy khác.

*Tự kiểm:* hai lệnh đầu trong bảng cũng tự chạy trên GitHub sau mỗi lần đẩy lên: [kết quả các lần chạy](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/workflows/tests.yml).

### 21. Điều gì sẽ làm nhóm đổi kết luận?

**Thêm sự kiện độc lập, không phải thêm mô hình.** Nhóm đã tự đặt luật: không thay mô hình cho tới khi có ít nhất 5 lần mất chúa mới, có ghi ngày, ở những ngày và trại khác nhau. UrBAN góp 2 lần: đợt tháng 6 chung cho cả ba tổ, và ngày 12/7 ở tổ 6. Nếu bạn có bản ghi theo giờ kèm sổ kiểm tra tổ và muốn góp, hãy mở một [issue](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/issues).

*Tự kiểm:* quy tắc 40 trong [bộ quy tắc](../reports/chung_cat/quy_tac.md), có trong kho từ commit [`1c50329`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/1c50329), trước luật và kết quả của vòng 15.
