# Mốc đã công bố và Nghe Tổ đứng ở đâu

Cập nhật 14/12/2026, sau vòng 12 đến 14. Mục tiêu của người dùng: chưng cất và cải tiến **tới khi đạt mốc cao nhất đã
được công bố**. Tệp này trả lời ba câu: mốc nào so được với số nào của Nghe Tổ, Nghe Tổ đang ở đâu so với từng mốc, và
cần gì để biết đã vượt hay chưa. Mọi số của bài khác ở đây đã được một tác tử thứ hai mở lại bài gốc và kiểm; chỗ nào
chỉ đọc được phần tóm tắt thì ghi rõ.

## 1. Một con số chỉ so được với số chấm cùng cách

Hai thứ quyết định con số, nhiều hơn cả mô hình (quy tắc 6, 7, 37):

| Cách chia | Phía học và phía chấm chung nhau cái gì | Con số thường thấy |
| --- | --- | --- |
| Ngẫu nhiên theo đoạn | Cùng bản ghi, cùng tổ, cùng ngày | 0,95 đến 1,00 |
| Để riêng bản ghi hoặc phiên | Cùng tổ, cùng ngày | gần như vậy |
| Để riêng tổ | Không chung tổ; vẫn có thể chung ngày lấy chúa, loại máy ghi, trại | từ dưới 0,5 đến 0,94 |
| Để riêng cả đợt (ngày lấy chúa) | Không chung tổ, không chung sự kiện | ít bài làm |
| Để riêng loại máy ghi | Không chung máy ghi | ít bài làm |
| Để riêng trại | Không chung trại | 0,63 (bài lớn nhất) |

Và đơn vị được chấm: một đoạn vài giây, một bản ghi, trung bình cả tệp 10 phút, hay (như sản phẩm) điểm của tổ so với
mốc 12 giờ đầu của chính nó rồi gộp 24 giờ. Vòng 12 đo trên cùng một mô hình: đổi đơn vị chấm từ đoạn 1 phút lên điểm
sản phẩm làm AUROC đi từ 0,57 lên 0,82.

## 2. Các kết quả đã công bố, xếp theo cách chia

| Bài | Dữ liệu | Cách chia, đơn vị | Số đo | Ghi chú |
| --- | --- | --- | --- | --- |
| [Bricout và cộng sự 2024](https://www.mdpi.com/1424-8220/24/18/6067), Bee Together | 10 tổ (SBCM, NU-Hive, TBON), đoạn 2 giây | Ngẫu nhiên 80/20 | Độ đúng 99,2 % (bảng 13; lời văn "hơn 98 %") | |
| cùng bài | | Để riêng từng tổ | CNN: NU-Hive 54,2 và 84,3 %; SBCM tổ 1, 3, 4, 5: 80,2 / 67,6 / **34,1** / 75,4 % | Tác giả ghi nhiều lần chấm gần 50 % hoặc chỉ ra một nhãn; theo một bảng kiểm kê của bên thứ ba, đoán luôn "có chúa" đã được khoảng 89 / 86 / 88 / 74 % |
| cùng bài | | Để riêng tổ, có tăng cường | 47,7 đến 55,4 % trên SBCM | Thêm tổ và tăng cường không đủ để sang tổ lạ (lời tác giả) |
| cùng bài | | Để riêng tổ, cặp "cùng hay khác trạng thái" | 98,98 đến 100 % | Cần một bản ghi có nhãn của chính tổ đem chấm; không phải phát hiện trên tổ chưa nghe |
| [Nolasco và cộng sự 2019](https://arxiv.org/abs/1811.06330) | NU-Hive: 2 tổ, mỗi trạng thái một ngày | Học tổ này chấm tổ kia, mỗi mẫu là một tệp 10 phút, trung bình hai chiều | AUC khoảng 0,91 (SVM, 20 MFCC); 0,94 (thêm HHT); CNN phổ mel dưới 0,5 | Số trong lời văn là số làm tròn; số chính xác chỉ có trên hình |
| [BioME 2026](https://arxiv.org/abs/2602.09970) | NU-Hive, một cách chia cố định của bộ chuẩn HUnEE-B | Tổ học khác tổ chấm | ROC-AUC: SS-AST 93,91 ± 1,44; trò chưng cất 6 triệu tham số 92,36 ± 3,03; filter-bank 90,04; MFCC 71,42; thầy BEATs 75,22 | Cao nhất tìm được cho "tổ chưa nghe", nhưng là 2 tổ và 4 ngày: trạng thái trùng với ngày |
| [Orlowska và cộng sự 2021](https://hal.science/hal-03439646) | không rõ (chỉ đọc được tóm tắt) | "Độc lập theo tổ" | Độ đúng tối đa 96 %; MFCC, CQT, STFT với CNN tối đa 55 % | Cách chia, số tổ, số trung bình chưa kiểm được |
| Sổ tay ShowBees (mã đi kèm bài trên) | NU-Hive + OSBH | 4 phần theo tổ; và ngẫu nhiên 70/30 | Độ đúng 0,08 / 0,57 / 0,47 / 0,27 theo tổ; 0,996 ngẫu nhiên | Một phần chấm có 14 đoạn mất chúa trên 3.663 |
| [Abdollahi và cộng sự 2026](https://arxiv.org/html/2609.37845v1) | 3.285 tổ, 47 trại, kho riêng; đoạn 15 giây | Để riêng tổ; để riêng trại | AUROC 0,81 (AUPRC 0,37); trại chưa nghe **0,63** | Mô hình còn được cho thời gian và toạ độ GPS; tổ cùng trại có thể ở cả hai phía khi chia theo tổ; 10,9 % mất chúa |
| [Ormeño-Arriagada và cộng sự 2026](https://www.mdpi.com/2075-4450/17/6/547) | Học ở Berlin và NU-Hive, chấm 2 tổ ở Chile | Sang trại khác | Độ đúng tốt nhất 0,732, nhiều cấu hình dưới mức đoán mò | Mô tả cách chia không nhất quán |
| Kho serranisa (GitHub, bài tập môn học, chưa bình duyệt) | SBCM | Để riêng tổ, theo bản ghi | ROC-AUC rừng ngẫu nhiên 0,23 / 0,26 / 0,37 / 0,46; SVM 0,24 đến 0,36 | Chia ngẫu nhiên trong tổ: 0,97 đến 1,00 |
| Kho JephyrWing (GitHub, chưa bình duyệt) | SBCM, 4 trạng thái | Để riêng tổ; theo bản ghi | Độ đúng 27,1 %; chia theo bản ghi 95,1 % | |
| [Dai và cộng sự 2026](https://www.mdpi.com/2075-4450/17/6/612) | SBCM sau khi học ở bộ BAD | Không nói cách chia | AUC 0,977 | Đem nguyên mô hình học ở BAD sang SBCM: không bắt được mẫu mất chúa nào |
| [De Luca và Donati 2025](https://arxiv.org/html/2509.14061v1) | SBCM, cảm biến môi trường | Ngẫu nhiên, tác giả ghi một tổ có thể ở cả hai phía | Độ đúng 99,4 % | Đoán luôn lớp đông nhất đã được 86,8 % |
| [Harshit và cộng sự 2025](https://arxiv.org/html/2509.17800) | SBCM, 4 trạng thái | Không định nghĩa | 98,31 %; sau khi tỉa 97,00 %, trò chưng cất 97,09 % | Tỉa lớp rồi chưng cất để thu nhỏ mô hình: 97,00 % sau khi tỉa, 97,09 % sau chưng cất (thầy không nêu tên); phần mất 1,2 điểm là do tỉa |
| [Ruvinga và cộng sự 2023](https://www.mdpi.com/2079-9292/12/7/1627) | Surrey: 848 bản ghi, chỉ có tổ có chúa | 30 bản ghi chấm | 98,61 % | Chỉ có một lớp, không phải phép phát hiện |

## 3. Nghe Tổ dưới từng cách chấm

Bốn tổ SBCM, công thức đang xuất, trừ khi ghi khác. Khoảng trong ngoặc lấy mẫu lại theo ngày-tổ, nên chỉ là cận dưới
của độ bất định thật (tổ và máy ghi được giữ cố định).

| Cách chia | Đơn vị chấm | AUROC | Nguồn |
| --- | --- | --- | --- |
| Ngẫu nhiên | đoạn | 0,917 (công thức đang xuất); 0,97 đến 1,00 với hai mô hình trên đặc trưng âm học (hồi quy logistic 0,969, LightGBM 1,000) | `ml_final.csv`, `ml_ladder.csv` |
| Để riêng tổ | đoạn 1 phút | 0,574 [0,473; 0,674] | vòng 12 D |
| Để riêng tổ | bản ghi theo giờ (như các bài báo) | 0,601 [0,471; 0,729] | vòng 12 D |
| Để riêng tổ | trừ mốc 12 giờ đầu của tổ | 0,662 [0,603; 0,720] | vòng 12 D |
| Để riêng tổ | **điểm sản phẩm** (gộp 24 giờ) | **0,816** [0,701; 0,908]; mất chúa 0,781; hồi phục 0,823 | vòng 12 A |
| Để riêng cả đợt | điểm sản phẩm | **0,594** [0,450; 0,733]; so với dời thời điểm p = 0,12 | `final.json`, vòng 14 |
| Để riêng cả đợt | bản ghi theo giờ | 0,483 | `final.json` |
| Để riêng loại máy ghi | điểm sản phẩm | 0,691 [0,560; 0,817]; mất chúa 0,605 [0,329; 0,832] | `final.json`, vòng 12 A |
| Để riêng tổ, độ đúng ở ngưỡng 0,5 | đoạn 1 phút | S1 56 %, S3 63 %, S4 **29 %**, S5 56 %; đoán luôn một nhãn: 74 / 65 / 77 / 72 % | vòng 12 D |
| NU-Hive, cách chia của bài 2019 | từng tệp 10 phút | 0,483 (công thức của bài, cùng dữ liệu: 0,688) | vòng 13c |
| Trại Bulić (ESP32, Slovenia) | trong tổ và máy | 0,66; chỉ là phép thử khói | vòng 11, 12 |

Trên tổ 4 của SBCM, mạng CNN của Bricout đúng 34,1 % và Nghe Tổ (từng đoạn 1 phút, ngưỡng 0,5) đúng 29 %, cả hai dưới
mức đoán luôn một nhãn của chính mình. Hai số không cùng một phép đo (quy tắc 37): bài chỉ tính trạng thái 1 là không
chúa (khoảng 12 % số đoạn tổ 4), còn báo động của Nghe Tổ gồm cả trạng thái đang từ chối chúa (23 %); đơn vị bên kia là
đoạn 2 giây. Điều đọc được: cả hai gọi phần lớn tổ 4 là có vấn đề (Nghe Tổ 91 % số đoạn, CNN của Bricout khoảng 74 %,
bảng 14). Đó là lệch mức tuyệt đối của tổ, không phải tổ khó xếp hạng: trong tổ, tổ 4 lại được Nghe Tổ xếp hạng tốt
nhất trong bốn tổ (AUROC từng đoạn 0,665; từng bản ghi 0,751; điểm sản phẩm 0,871). Mốc riêng của tổ sửa đúng loại lệch
này.

## 4. So từng mốc

**SBCM, để riêng tổ (cùng dữ liệu, cùng cách chia).** Các số đã công bố đều ở mức may rủi hoặc thấp hơn: CNN của
Bricout 34 đến 80 % (ba tổ dưới mức đoán luôn "có chúa", tổ 5 chỉ hơn khoảng 1 điểm: 75,4 so với 74 %), hai kho GitHub
0,23 đến 0,46 AUROC và 27 %. Chấm từng bản ghi như các bài này, Nghe Tổ được 0,60 [0,47; 0,73]; AUROC từng bản ghi
trong từng tổ để riêng là 0,57 đến 0,75, cao hơn 0,23 đến 0,46 của kho serranisa (cùng đơn vị). Các số độ đúng không so được với AUROC. Điểm sản
phẩm 0,82 dùng mốc riêng và gộp 24 giờ, không đặt cạnh số của bài (quy tắc 37). Nhưng đó là một nhận
định yếu: khoảng tin cậy rộng, và khi giấu luôn tổ bị lấy chúa cùng ngày thì còn 0,59, chưa phân biệt được với may rủi
(vòng 14). Nói "vượt" ở đây là vượt những con số cũng gần may rủi.

**NU-Hive, cách chia của Nolasco 2019 và BioME 2026 (0,91 đến 0,94).** Mốc cao nhất cho "tổ chưa nghe". Nó đứng trên 2
tổ, mỗi trạng thái một ngày. Chưa so được: trên dữ liệu mình có, ngay công thức của bài chỉ cho 0,688, và công thức
của Nghe Tổ 0,48 (mục 5). Nghe Tổ chưa đạt mốc này, và cũng chưa biết mốc này đo chúa hay đo ngày.

**Abdollahi 2026 (0,81 tổ chưa nghe, 0,63 trại chưa nghe, từng đoạn 15 giây).** Không so trực tiếp được: kho riêng,
3.285 tổ, mô hình có thêm thời gian và toạ độ. Chấm cùng kiểu (từng bản ghi, không mốc), Nghe Tổ được 0,60 khi để riêng
tổ và 0,48 khi để riêng cả đợt. Với 4 tổ, không có cách nào biết Nghe Tổ ở trại lạ đạt bao nhiêu.

**Các số 95 đến 99,9 %.** Đều chia ngẫu nhiên, không nói cách chia, hoặc chỉ có một lớp. Công thức đang xuất chia ngẫu nhiên cũng
được 0,92, các mô hình trên đặc trưng âm học 0,97 đến 1,00. Không phải mốc của bài toán tổ mới.

## 5. Vòng 13: NU-Hive chấm theo cách các bài báo chấm

Chi tiết và luật đọc: [nhat_ky_chung_cat.md](nhat_ky_chung_cat.md), vòng 13.

| Cách chia trên NU-Hive | Bài đã công bố | Cùng cách chia trên dữ liệu của mình: công thức của bài / công thức của Nghe Tổ |
| --- | --- | --- |
| Ngẫu nhiên, hoặc để riêng tệp | 99 % trở lên | 0,998 và 0,992 / 0,909 và 0,896 |
| Học tổ này, chấm tổ kia, mỗi tệp 10 phút một mẫu | 0,91 (MFCC), 0,94 (thêm HHT) | **0,688** (0,551 và 0,825 theo hai chiều) / 0,483 |
| Học 4 tổ SBCM, chấm NU-Hive | không có | 0,638 / 0,461 |

- **Chưa tái lập được 0,91.** Ngay công thức của bài (SVM trên MFCC, mỗi tệp một mẫu, cả tệp 10 phút) chỉ cho 0,688 trên kho Bee Together. Khác biệt chưa kiểm: kho này cắt sẵn thành đoạn 2 giây ở 8 kHz và chuẩn hoá công suất từng đoạn, nên mất dải tần cao và mức âm lượng. Muốn so đúng phải có âm thanh gốc của NU-Hive (Zenodo, CC BY 4.0), cần người dùng cho phép tải.
- **Không biết 0,91 là chúa hay ngày.** Ba lát ngày khác của tổ N3 bị giờ trong ngày lấn át: chiều so với sáng cho 0,00 đến 0,23, cùng giờ sáng cho 0,42 đến 0,92; lớp có chúa ở đó chỉ có 2 tệp; và loại đơn vị (đoạn được đánh dấu có tiếng ong so với phút cố định) tự nó dịch điểm khoảng một độ lệch chuẩn.
- **Công thức của Nghe Tổ không học được chúa từ một tổ NU-Hive để chấm tổ kia** (0,48). Sản phẩm cần mốc của chính tổ ở trạng thái yên ổn; NU-Hive không có, vì mỗi trạng thái là một ngày riêng.

## 6. Cần gì để biết đã đạt mốc

1. **Mốc có ý nghĩa cho sản phẩm là "tổ mới, thời điểm mới, nơi mới".** Trên đó, AUROC tốt nhất đã công bố là 0,63 (trại
   chưa nghe, Abdollahi 2026). Nghe Tổ chưa có số nào đo được ở trại mới (Bulić quá nhỏ để đo).
2. **Luật ghi trước ở vòng 14:** không vòng nhận mô hình nào cho tới khi có ít nhất 5 lần mất chúa độc lập mới, có ngày
   (quy tắc 40). Lý do: với 4 tổ, một mức tăng thật phải cỡ +0,15 mới thấy được, mà ngoài mốc riêng của tổ ở lần 7 (nay đã là lõi của
   công thức đang xuất), chưa ứng viên nào trong 37 lần thử tăng cỡ đó trên SBCM so với công thức đang xuất (cao nhất +0,095 ở lần 33).
3. **Nguồn duy nhất đủ quy tắc 30 đã tìm được là UrBAN 2022** (Montréal, CC BY 4.0, 10 tổ, máy ghi khác). Đếm theo
   luật vòng 14: ba tổ 6, 3690, 3693 được thấy mất chúa ở lần kiểm tra đầu tiên ngày 2/6, sau khi người nuôi chia đàn từ các tổ này
   (ngày chia không ghi; tổ 6 và 3693 hôm đó đã không còn trứng), cùng trại, nên tính là **một** sự kiện, ngày
   chỉ biết xấp xỉ (vào hoặc trước 2/6); tổ 6 mất chúa lần nữa 11/7 là sự kiện thứ hai; tổ 3692 (11 đến 19/7) không có âm thanh tháng 7. Vậy UrBAN cho
   khoảng **2 sự kiện mới** có âm thanh. Quy tắc 40 đòi 5 sự kiện mới; 2 ngày lấy chúa của SBCM là trọng tài cũ nên không tính, vậy còn thiếu ít nhất 3. UrBAN không mở được vòng nhận mô
   hình, nhưng là phép thử thật đầu tiên cho câu "phát hiện mất chúa ở một trại khác, máy ghi khác". Cần người dùng cho
   phép tải.
4. **Chưng cất, tăng cường, tập hợp mô hình:** tạm dừng trên 4 tổ này. Vòng 7 đến 11 đã thử; vòng 12 và 14 cho thấy
   trọng tài hiện có không đủ sức phân xử chúng.
