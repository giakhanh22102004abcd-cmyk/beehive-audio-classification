# So với các kết quả đã công bố

> **Mục tiêu:** trả lời ba câu: mốc nào so được với số nào của Nghe Tổ, Nghe Tổ đứng ở đâu, và cần gì để biết đã vượt hay chưa.\
> **Điểm nhấn:** ở nơi mô hình chưa từng nghe, bài lớn nhất đạt AUROC **0,63**. Nghe Tổ chấm cùng kiểu đạt **0,50**, tức là đoán mò. Các con số 95 đến 99% trong nhiều bài đến từ cách chia dữ liệu.

Cập nhật 25/12/2026. Mọi số của bài khác đã được mở lại bài gốc để kiểm; chỗ nào chỉ đọc được phần tóm tắt thì ghi rõ. Ba kho mã không còn đường dẫn trong ghi chú của nhóm (serranisa, JephyrWing, ShowBees) được giữ lại để tham khảo, nhưng không kết luận nào dựa vào chúng.

## Đọc nhanh

> **Mục tiêu:** thấy ngay cặp số nào đặt cạnh nhau được.\
> **Điểm nhấn:** mỗi dòng so cùng cách chia và cùng đơn vị chấm. Con số 0,81 của sản phẩm không nằm trong bảng, vì chưa bài nào chấm như vậy.

![Ở trại lạ, bài tốt nhất tìm được đạt 0,63; Nghe Tổ đạt 0,50](../figures/published.png)

| Câu hỏi | Bài đã công bố | Nghe Tổ, chấm cùng kiểu | Đọc là |
| --- | --- | --- | --- |
| Chia ngẫu nhiên | 0,95 đến 1,00 | 0,92; mô hình khác trên cùng dữ liệu 1,00 | Dễ như nhau, không nói lên gì |
| Tổ chưa nghe, cùng bốn tổ SBCM | Độ đúng 34 đến 80% ([Bricout 2024](https://www.mdpi.com/1424-8220/24/18/6067)) | Độ đúng 29 đến 63% | Cả hai chỉ ngang hoặc thua cách đoán luôn một nhãn |
| Tổ chưa nghe, hai tổ NU-Hive | 0,91 đến 0,94 | 0,48; làm lại công thức của bài: 0,69 | Chưa đạt, và chưa làm lại được số của bài |
| **Trại chưa nghe** | **0,63** (3.285 tổ, 47 trại) | **0,50** (3 tổ ở Montréal) | Thấp hơn; hai trại khác nhau nên chỉ để tham khảo |

## 1. Một con số chỉ so được với số chấm cùng cách

> **Mục tiêu:** nhận ra phép so sánh sai trước khi tin nó.\
> **Điểm nhấn:** cùng một mô hình, chỉ đổi đơn vị chấm, AUROC đi từ 0,57 lên 0,82.

Cách chia dữ liệu quyết định con số nhiều hơn cả mô hình:

| Cách chia | Phía học và phía chấm chung nhau cái gì | Con số thường thấy |
| --- | --- | --- |
| Ngẫu nhiên theo đoạn | Cùng bản ghi, cùng tổ, cùng ngày | 0,95 đến 1,00 |
| Để riêng bản ghi hoặc phiên | Cùng tổ, cùng ngày | gần như vậy |
| Để riêng tổ | Không chung tổ; vẫn có thể chung ngày lấy chúa, loại máy ghi, trại | từ dưới 0,5 đến 0,94 |
| Để riêng cả đợt (ngày lấy chúa) | Không chung tổ, không chung sự kiện | ít bài làm |
| Để riêng loại máy ghi | Không chung máy ghi | ít bài làm |
| Để riêng trại | Không chung trại | 0,63 (bài lớn nhất) |

Đơn vị được chấm cũng quyết định: một đoạn vài giây, một bản ghi, trung bình cả tệp 10 phút, hay (như sản phẩm) điểm của tổ so với mốc 12 giờ đầu của chính nó rồi gộp 24 giờ.

## 2. Các kết quả đã công bố, xếp theo cách chia

> **Mục tiêu:** đặt từng bài vào đúng ô trước khi so.\
> **Điểm nhấn:** cứ giữ riêng cả tổ hoặc cả trại là con số tụt mạnh, ở mọi nhóm nghiên cứu.

| Bài | Dữ liệu | Cách chia, đơn vị | Số đo | Ghi chú |
| --- | --- | --- | --- | --- |
| [Bricout và cộng sự 2024](https://www.mdpi.com/1424-8220/24/18/6067), Bee Together | 10 tổ (SBCM, NU-Hive, TBON), đoạn 2 giây | Ngẫu nhiên 80/20 | Độ đúng 99,2% (bảng 13; lời văn "hơn 98%") | |
| cùng bài | | Để riêng từng tổ | CNN: NU-Hive 54,2 và 84,3%; SBCM tổ 1, 3, 4, 5: 80,2 / 67,6 / **34,1** / 75,4% | Tác giả ghi nhiều lần chấm gần 50% hoặc chỉ ra một nhãn; theo một bảng kiểm kê của bên thứ ba, đoán luôn "có chúa" đã được khoảng 89 / 86 / 88 / 74% |
| cùng bài | | Để riêng tổ, có tăng cường | 47,7 đến 55,4% trên SBCM | Thêm tổ và tăng cường không đủ để sang tổ lạ (lời tác giả) |
| cùng bài | | Để riêng tổ, cặp "cùng hay khác trạng thái" | 98,98 đến 100% | Cần một bản ghi có nhãn của chính tổ đem chấm; không phải phát hiện trên tổ chưa nghe |
| [Nolasco và cộng sự 2019](https://arxiv.org/abs/1811.06330) | NU-Hive: 2 tổ, mỗi trạng thái một ngày | Học tổ này chấm tổ kia, mỗi mẫu là một tệp 10 phút, trung bình hai chiều | AUC khoảng 0,91 (SVM, 20 MFCC); 0,94 (thêm HHT); CNN phổ mel dưới 0,5 | Số trong lời văn là số làm tròn; số chính xác chỉ có trên hình |
| [BioME 2026](https://arxiv.org/abs/2602.09970) | NU-Hive, một cách chia cố định của bộ chuẩn HUnEE-B | Tổ học khác tổ chấm | ROC-AUC: SS-AST 93,91 ± 1,44; trò chưng cất 6 triệu tham số 92,36 ± 3,03; filter-bank 90,04; MFCC 71,42; thầy BEATs 75,22 | Cao nhất tìm được cho "tổ chưa nghe", nhưng là 2 tổ và 4 ngày: trạng thái trùng với ngày |
| [Orlowska và cộng sự 2021](https://doi.org/10.1007/978-3-030-96308-8_8) | không rõ (chỉ đọc được tóm tắt) | "Độc lập theo tổ" | Độ đúng tối đa 96%; MFCC, CQT, STFT với CNN tối đa 55% | Cách chia, số tổ, số trung bình chưa kiểm được |
| Sổ tay ShowBees (mã đi kèm bài trên) | NU-Hive + OSBH | 4 phần theo tổ; và ngẫu nhiên 70/30 | Độ đúng 0,08 / 0,57 / 0,47 / 0,27 theo tổ; 0,996 ngẫu nhiên | Một phần chấm có 14 đoạn mất chúa trên 3.663 |
| [Abdollahi và cộng sự 2026](https://arxiv.org/html/2609.37845v1) | 3.285 tổ, 47 trại, kho riêng; đoạn 15 giây | Để riêng tổ; để riêng trại | AUROC 0,81 (AUPRC 0,37); trại chưa nghe **0,63** | Mô hình còn được cho thời gian và toạ độ GPS; tổ cùng trại có thể ở cả hai phía khi chia theo tổ; 10,9% mất chúa |
| [Ormeño-Arriagada và cộng sự 2026](https://www.mdpi.com/2075-4450/17/6/547) | Học ở Berlin và NU-Hive, chấm 2 tổ ở Chile | Sang trại khác | Độ đúng tốt nhất 0,732, nhiều cấu hình dưới mức đoán mò | Mô tả cách chia không nhất quán |
| Kho serranisa (GitHub, bài tập môn học, chưa bình duyệt) | SBCM | Để riêng tổ, theo bản ghi | ROC-AUC rừng ngẫu nhiên 0,23 / 0,26 / 0,37 / 0,46; SVM 0,24 đến 0,36 | Chia ngẫu nhiên trong tổ: 0,97 đến 1,00 |
| Kho JephyrWing (GitHub, chưa bình duyệt) | SBCM, 4 trạng thái | Để riêng tổ; theo bản ghi | Độ đúng 27,1%; chia theo bản ghi 95,1% | |
| [Dai và cộng sự 2026](https://www.mdpi.com/2075-4450/17/6/612) | SBCM sau khi học ở bộ BAD | Không nói cách chia | AUC 0,977 | Đem nguyên mô hình học ở BAD sang SBCM thì không bắt được mẫu mất chúa nào; con số "sang trại khác" 92,79% là sau khi tinh chỉnh trên chính SBCM |
| [De Luca và Donati 2025](https://arxiv.org/html/2509.14061v1) | SBCM, cảm biến môi trường | Ngẫu nhiên, tác giả ghi một tổ có thể ở cả hai phía | Độ đúng 99,4% | Đoán luôn lớp đông nhất đã được 86,8% |
| [Harshit và cộng sự 2025](https://arxiv.org/html/2509.17800) | SBCM, 4 trạng thái | 85:15, không nói có tách theo tổ hay không | 98,31%; sau khi tỉa 97,00%, trò chưng cất 97,09% | Tỉa lớp rồi chưng cất để thu nhỏ mô hình: 97,00% sau khi tỉa, 97,09% sau chưng cất (thầy không nêu tên); phần mất 1,2 điểm là do tỉa |
| [Ruvinga và cộng sự 2023](https://www.mdpi.com/2079-9292/12/7/1627) | Surrey: 848 bản ghi, chỉ có tổ có chúa | 30 bản ghi chấm | 98,61% | Chỉ có một lớp, không phải phép phát hiện |

## 3. Nghe Tổ dưới từng cách chấm

> **Mục tiêu:** có sẵn con số đúng kiểu để đặt cạnh từng bài.\
> **Điểm nhấn:** 0,82 là điểm của *sản phẩm* (có mốc riêng và gộp ngày); chấm như các bài báo thì còn 0,57 đến 0,60.

Bốn tổ SBCM, công thức đang phát hành, trừ khi ghi khác. Số ở phép thử giữ riêng tổ là trung bình 3 hạt giống; số công bố với hạt giống 42 là 0,811. Khoảng trong ngoặc lấy mẫu lại theo ngày của từng tổ, nên chỉ là cận dưới của độ bất định thật.

| Cách chia | Đơn vị chấm | AUROC | Nguồn |
| --- | --- | --- | --- |
| Ngẫu nhiên theo đoạn một phút | bản ghi theo giờ | 0,917; hai mô hình trên toàn bộ đặc trưng: 0,969 (hồi quy logistic) và 1,000 (LightGBM) | `ml_final.csv`, `ml_ladder.csv` |
| Giữ riêng tổ | đoạn một phút | 0,574 [0,473; 0,674] | vòng 12 |
| Giữ riêng tổ | bản ghi theo giờ, như các bài báo | 0,601 [0,471; 0,729] | vòng 12 |
| Giữ riêng tổ | trừ mốc 12 giờ đầu của tổ | 0,662 [0,603; 0,720] | vòng 12 |
| Giữ riêng tổ | **điểm sản phẩm** (gộp 24 giờ) | **0,816** [0,701; 0,908]; mất chúa 0,781; hồi phục 0,823 | vòng 12 |
| Giữ riêng loại máy ghi | điểm sản phẩm | 0,691 [0,560; 0,817]; mất chúa 0,606 [0,329; 0,832] | `final.json`, vòng 12 |
| Giữ riêng cả đợt | điểm sản phẩm | **0,594** [0,450; 0,733]; so với dời thời điểm p = 0,12 | `final.json`, vòng 14 |
| Giữ riêng cả đợt | bản ghi theo giờ | 0,484 | `ml_final.csv` |
| **Trại UrBAN, Montréal** | bản ghi một phút, không mốc | **0,503** [0,447; 0,566] | vòng 15 |
| Trại UrBAN, Montréal | điểm sản phẩm | 0,565 [0,454; 0,733] | vòng 15 |
| NU-Hive, cách chia của bài 2019 | từng tệp 10 phút | 0,483 (công thức của bài, cùng dữ liệu: 0,688) | vòng 13 |
| Trại Bulić, Slovenia | trong cùng tổ và máy ghi | 0,66, chỉ là phép thử khói | vòng 11, 12 |

Độ đúng ở ngưỡng 0,5, từng đoạn một phút, giữ riêng tổ: S1 56%, S3 63%, S4 **29%**, S5 56%. Đoán luôn một nhãn đã được 74, 65, 77 và 72%. Vì vậy báo cáo không dùng độ đúng.

Tổ 4 cho thấy rõ vì sao cần mốc riêng. Mạng CNN của Bricout đúng 34,1% trên tổ này và Nghe Tổ đúng 29%: cả hai gọi phần lớn tổ 4 là có vấn đề. Nhưng khi chỉ xếp hạng *trong* tổ 4, Nghe Tổ lại làm tốt nhất trong bốn tổ (0,665 từng đoạn, 0,751 từng bản ghi, 0,871 điểm sản phẩm). Lỗi nằm ở mức tuyệt đối của tổ, và mốc riêng sửa đúng loại lệch đó. Hai số độ đúng không cùng một phép đo, vì bài chỉ tính trạng thái mất chúa, còn Nghe Tổ gồm cả lúc chúa mới chưa được nhận.

## 4. So với từng mốc

> **Mục tiêu:** nói thẳng đã vượt, chưa vượt, hay chưa so được.\
> **Điểm nhấn:** chưa vượt mốc nào đã qua bình duyệt.

**Tổ chưa nghe, SBCM.** Cùng dữ liệu, cùng cách chia. CNN của Bricout đúng 34 đến 80%, ba tổ dưới mức đoán luôn "có chúa". Nghe Tổ đúng 29 đến 63%, cả bốn tổ dưới mức đoán luôn. Tức là chấm bằng độ đúng thì chưa ai làm được. Chấm bằng AUROC từng bản ghi, Nghe Tổ đạt 0,57 đến 0,75 trong từng tổ, cao hơn 0,23 đến 0,46 của một kho mã trên GitHub; nhưng kho đó chưa bình duyệt và nhóm không giữ lại đường dẫn, nên không dùng làm chỗ dựa.

**Tổ chưa nghe, NU-Hive (0,91 đến 0,94).** Mốc cao nhất tìm được cho "tổ chưa nghe", nhưng đứng trên 2 tổ, mỗi trạng thái đúng một ngày. Nghe Tổ chưa đạt mốc này. Ngay công thức của bài, làm lại trên dữ liệu nhóm có, cũng chỉ cho 0,688 (mục 5). Chưa ai biết mốc này đo ong chúa hay đo ngày.

**Trại chưa nghe, Abdollahi 2026 (0,63).** Đây là mốc có ý nghĩa nhất cho sản phẩm: 3.285 tổ, 47 trại, chấm từng đoạn 15 giây. Mô hình của họ còn được cho thời gian và toạ độ. Ở UrBAN, chấm từng bản ghi một phút không mốc, Nghe Tổ đạt 0,503. Hai trại khác nhau và UrBAN chỉ có 3 tổ, nên đây là tham khảo chứ không phải phép so trực tiếp.

**Các số 95 đến 99,9%.** Đều chia ngẫu nhiên, không nói cách chia, hoặc chỉ có một lớp. Chia ngẫu nhiên thì Nghe Tổ cũng đạt 0,92 và một mô hình khác trên cùng dữ liệu đạt 1,00. Không phải mốc của bài toán tổ mới.

## 5. NU-Hive chấm theo cách các bài báo chấm

> **Mục tiêu:** làm lại mốc 0,91 trước khi so với nó.\
> **Điểm nhấn:** chưa làm lại được; công thức của bài chỉ cho 0,688 trên bản dữ liệu nhóm có.

| Cách chia trên NU-Hive | Bài đã công bố | Cùng cách chia trên dữ liệu nhóm có: công thức của bài / của Nghe Tổ |
| --- | --- | --- |
| Ngẫu nhiên, hoặc để riêng tệp | 99% trở lên | 0,998 và 0,992 / 0,909 và 0,896 |
| Học tổ này, chấm tổ kia, mỗi tệp 10 phút một mẫu | 0,91 (MFCC), 0,94 (thêm HHT) | **0,688** (0,551 và 0,825 theo hai chiều) / 0,483 |
| Học 4 tổ SBCM, chấm NU-Hive | không có | 0,638 / 0,461 |

- **Chưa tái lập được 0,91.** Ngay công thức của bài (SVM trên MFCC, mỗi tệp một mẫu, cả tệp 10 phút) chỉ cho 0,688 trên kho Bee Together. Khác biệt chưa kiểm: kho này cắt sẵn thành đoạn 2 giây ở 8 kHz và chuẩn hoá công suất từng đoạn, nên mất dải tần cao và mức âm lượng. Muốn so đúng phải có âm thanh gốc của NU-Hive (Zenodo, CC BY 4.0), nhóm chưa tải.
- **Không biết 0,91 là chúa hay ngày.** Ba lát ngày khác của tổ N3 bị giờ trong ngày lấn át: chiều so với sáng cho 0,00 đến 0,23, cùng giờ sáng cho 0,42 đến 0,92; lớp có chúa ở đó chỉ có 2 tệp; và loại đơn vị (đoạn được đánh dấu có tiếng ong so với phút cố định) tự nó dịch điểm khoảng một độ lệch chuẩn.
- **Công thức của Nghe Tổ không học được chúa từ một tổ NU-Hive để chấm tổ kia** (0,48). Sản phẩm cần mốc của chính tổ ở trạng thái yên ổn; NU-Hive không có, vì mỗi trạng thái là một ngày riêng.

Chi tiết và luật đọc: [nhật ký từng vòng](nhat_ky_chung_cat.md), vòng 13.

## 6. Cần gì để biết đã đạt mốc

> **Mục tiêu:** biết phép thử nào sẽ cho câu trả lời thật.\
> **Điểm nhấn:** thêm sự kiện độc lập. Đã dùng hết hai sự kiện mà dữ liệu công khai cho phép.

1. **Mốc có ý nghĩa cho sản phẩm là "tổ mới, thời điểm mới, nơi mới".** Bài tốt nhất đạt 0,63. Nghe Tổ đã đo ở UrBAN và chưa phân biệt được với đoán mò.
2. **Không vòng nhận mô hình nào cho tới khi có ít nhất 5 lần mất chúa độc lập mới, có ngày** (quy tắc 40). Với bốn tổ, một mức tăng thật phải cỡ 0,15 mới thấy được. Trong 41 lần thử, ngoài mốc riêng của tổ ở lần 7, chưa ứng viên nào hơn cỡ đó ở cả ba phép thử. Ứng viên sáng nhất, CNN14 với rừng ngẫu nhiên, hơn 0,20 khi giấu cả đợt, rồi chỉ đạt 0,47 ở UrBAN (lần 40, 41).
3. **UrBAN 2022 cho 2 sự kiện.** Ba tổ 6, 3690, 3693 mất chúa đầu tháng 6, cùng trại, tính là một; tổ 6 mất chúa lần nữa ngày 11/7 là sự kiện thứ hai. Còn thiếu ít nhất 3.
4. **Chưng cất, tăng cường, ghép mô hình:** tạm dừng trên bốn tổ này. Trọng tài hiện có không đủ sức phân xử chúng.
