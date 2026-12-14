# Nhật ký chưng cất

Mỗi vòng: luật đặt trước, số đo, bài học, và hàng chờ ý tưởng. Cách người khác làm: [tai_lieu.md](tai_lieu.md). Việc không được làm: [quy_tac.md](quy_tac.md).

## Vòng 14 (lần 37), 14/12/2026: được phép nói gì từ 4 tổ SBCM, không học mô hình nào

Script: `scripts/experiments/round14_claims.py` (dưới một phút, chỉ đọc lại dự đoán đã lưu ngày 8/12). Bảng: `reports/tables/round14_claims_placebo.csv`, `round14_claims_composition.csv`, `round14_claims_events.csv`. Vòng này do một tác tử trong hội đồng thiết kế đề xuất; luật của nó được ghi gần như nguyên văn vào đầu tệp trước khi tính.

Vì sao: 4 tổ SBCM là hai đợt. S1 và S4 bị lấy chúa cùng một buổi chiều (25/6/2022) và nhận chúa mới cùng một giờ; S3 và S5 cũng vậy (8 và 9/6). Mỗi đợt có một tổ mỗi loại máy ghi. Phép thử "để riêng tổ" đứng sau con số 0,81 vẫn để tổ cùng đợt và tổ cùng loại máy ghi nằm trong lúc học. Phép thử "để riêng cả đợt" đã chạy từ ngày 8/12 (0,594 [0,45; 0,73] gộp, 0,70 trong từng tổ) nhưng chưa từng lên README.

**Kiểm tra giả thời điểm** (luật chính): với mỗi tổ, lấy câu yếu hơn trong hai câu tổ đó có (mất chúa hoặc hồi phục), AUROC trong tổ của điểm sản phẩm; so với mọi cách dịch vòng chuỗi trạng thái dọc theo các giờ của chính tổ đó (giữ nguyên điểm, mốc và việc gộp 24 giờ). Gộp z trong mỗi đợt rồi gộp hai đợt.

| Phép thử | S1 | S3 | S4 | S5 | p một phía, gộp hai đợt |
| --- | --- | --- | --- | --- | --- |
| Để riêng cả đợt | mất chúa 0,389 (p 0,55) | mất chúa 0,621 (0,23) | hồi phục 0,595 (0,26) | hồi phục 0,817 (0,02) | **0,121** |
| Để riêng tổ | 0,715 (0,08) | 0,719 (0,13) | 0,864 (0,04) | 0,861 (0,04) | **0,017** |
| Để riêng loại máy ghi | 0,586 (0,11) | 0,326 (1,00) | 0,803 (0,04) | 0,819 (0,04) | p = 1,00 (suy biến) |

Ở phép thử máy ghi, S3 thấp hơn mọi lần dịch (p = 1), nên z của nó là âm vô cùng và cách gộp đã ghi trước cho p = 1,00, một số suy biến không đọc được; ghi nguyên như vậy, không sửa cách gộp sau khi đã thấy.

**Bảng A, điểm trong tổ theo thứ có trong lúc học** (đọc lại `ml_hives.csv`, mỗi dòng là trung bình 4 tổ đem chấm; cột mất chúa và hồi phục là 3 tổ có câu đó):

| Lúc học có | Mọi vấn đề | Mất chúa | Hồi phục |
| --- | --- | --- | --- |
| Tổ không liên quan | 0,633 | 0,514 | 0,747 |
| Tổ cùng đợt | 0,565 | 0,736 | 0,552 |
| Tổ cùng loại máy ghi | 0,700 | 0,888 | 0,614 |
| Cùng đợt + không liên quan (để riêng máy ghi) | 0,664 | 0,629 | 0,783 |
| Cùng máy ghi + không liên quan (để riêng đợt) | 0,701 | 0,666 | 0,749 |
| Cùng đợt + cùng máy ghi | **0,854** | 0,956 | 0,818 |
| Cả ba (để riêng tổ, số của README) | 0,805 | 0,811 | 0,835 |

Thêm một tổ vào lúc học, giữ nguyên phần còn lại: tổ cùng loại máy ghi +0,17 (11 trên 12 lần tăng), tổ cùng đợt +0,10 (9 trên 12), tổ không liên quan +0,02 (4 trên 12).

**Ba lần mất chúa đo được độ trễ** (S5 chỉ có 2 giờ trước khi mất chúa, đều là mốc, nên không đo được), ngưỡng "theo dõi" đặt như sản phẩm (80 % giờ yên ổn của các tổ khác không bị nhắc):

| Phép thử | S1 | S3 | S4 |
| --- | --- | --- | --- |
| Để riêng cả đợt | không bắt trong 96 giờ | 29,9 giờ | 5,9 giờ |
| Để riêng tổ | 48,2 giờ, nhưng mức theo dõi đã bật ở 21 % số giờ trước khi mất chúa | 18,3 giờ, đã bật ở 46 % số giờ trước | 3,9 giờ |

### Đọc kết quả (theo luật đã ghi)

1. **R2: để riêng cả đợt, p = 0,121 > 0,10.** Trên dữ liệu này, khi tổ cùng ngày bị lấy chúa không có trong lúc học, kết quả chưa phân biệt được với may rủi. README phải nói đúng câu đó cạnh 0,81. Khi có tổ cùng đợt trong lúc học, p = 0,017: điểm bám giờ thật của sự kiện hơn phần lớn các lần dịch. Nhưng phép dịch vòng không loại được một xu hướng chậm ở S3 và S5, vì mỗi tổ chỉ có một câu: một điểm chỉ tăng dần theo giờ đã cho S3 p = 0,006, một điểm chỉ giảm dần cho S5 p = 0,01. Riêng đợt S1 và S4, nơi xu hướng cho p = 1, chỉ được p khoảng 0,06. Tổ cùng ngày trong lúc học cũng có thể dạy mô hình chính ngày đó. Luật ghi trước không có cách đọc cho số này.
2. **"Thêm tổ thì tăng" là thêm tổ giống tổ đem chấm.** Đường 1 tổ 0,63, 2 tổ 0,74, 3 tổ 0,80 phần lớn là tổ cùng máy ghi và tổ cùng đợt; tổ không liên quan gần như không thêm gì, và có tổ cùng đợt + cùng máy ghi thì hai tổ đã được 0,854, hơn cả ba tổ. Một tổ ở trại khác, máy khác là "tổ không liên quan".
3. **Với 4 tổ, không phép thử dấu hay hoán vị nào phân xử được hai mô hình ở mức 0,10.** Câu mất chúa có ở 3 tổ: phép thử theo tổ nhỏ nhất có thể là (1/2)³ = 0,125; theo ngày lấy chúa là 0,25. Đơn vị độc lập là 2 ngày lấy chúa, không phải 61 ngày-tổ.
4. **Bảng cảnh báo trong README cần sửa:** S5 "ngay giờ đầu" không phải độ trễ (S5 mất chúa từ trước giờ chấm đầu tiên); S3 "18 giờ" đi kèm mức theo dõi đã bật gần nửa số giờ trước khi mất chúa.
5. **R3 có hiệu lực từ nay:** không vòng nhận mô hình nào được phân xử bằng SBCM và Bulić cho tới khi có ít nhất 5 lần mất chúa độc lập mới, có ngày (quy tắc 39, 40). Đường nhận mô hình về sau đã ghi sẵn (R4).

Điều này đổi cái gì: không đổi mô hình. README đổi cách báo số chính (R1, R2). Mục tiêu "đạt mốc cao nhất đã công bố" giờ có điều kiện đo được: cần sự kiện mất chúa mới, không cần thêm một công thức nào ([moc_cong_bo.md](moc_cong_bo.md)).

## Vòng 13 (lần 36), 14/12/2026: NU-Hive chấm theo cách các bài báo chấm, chưa tái lập được mốc 0,91

Script: `scripts/experiments/round13_published_protocols.py` (lần chạy thứ ba), hai phép kiểm phụ `round13b_controls.py` và `round13c_full_files.py`, đều ghi luật đọc trước khi chạy. Bảng: `reports/tables/round13_published_protocols.csv` (và `_runs.csv`), `round13b_controls.csv`, `round13c_full_files.csv`.

Vì sao: mốc "tổ chưa nghe" cao nhất đã công bố là 0,91 đến 0,94 trên NU-Hive (Nolasco 2019; BioME 2026): học một tổ, chấm tổ kia. NU-Hive chỉ có 2 tổ, mỗi trạng thái của mỗi tổ là một ngày. Hai câu hỏi: công thức của bài có tái lập được số đó trên dữ liệu mình có không; và số đó là "chúa" hay là "ngày".

Hai lần chạy đầu bị bỏ, chưa đọc số nào: tác tử soát mã thấy bộ đệm TBON còn giữ các đoạn mà chính kho dữ liệu đánh dấu "không có tiếng ong" (436 trên 2.151 đơn vị, 38 % lớp có chúa của N3 ngày 20/7), và cột MFCC đầu tiên bằng 0 theo cách tính (quy tắc 42, 44). Lần thứ ba chạy trên bộ đệm đã dựng lại.

AUROC (đơn vị 10 giây, trừ khi ghi khác); ba công thức: `motion` (công thức đang xuất), `all` (cả 644 cột, có màu âm), `mfcc_svm` (công thức của bài 2019: SVM trên 19 MFCC trung bình):

| Cách chia | motion | all | mfcc_svm |
| --- | --- | --- | --- |
| 1. Ngẫu nhiên (đoạn của cùng một tệp ở hai phía) | 0,909 | 0,996 | 0,998 |
| 2. Để riêng tệp (cùng tổ, cùng ngày ở hai phía) | 0,896 | 0,993 | 0,992 |
| 4. Cách chia 2019: học N1, chấm N3 | 0,528 | 0,593 | 0,584 |
| 4. Cách chia 2019: học N3, chấm N1 | 0,449 | 0,540 | 0,646 |
| 13b: cách chia 2019, chấm theo tệp, trung bình hai chiều (1 phút mỗi tệp) | 0,479 | | 0,632 |
| 13c: như trên, cả tệp 10 phút (SVM: một dòng mỗi tệp, như bài) | 0,483 | | 0,688 (học N1 chấm N3 0,551; học N3 chấm N1 0,825) |
| 4. Cùng mô hình học N1, chấm các lát ngày khác của N3 | 0,271 | 0,229 | 0,288 |
| ... chỉ chiều 12/7 so với sáng 20/7 | 0,026 | 0,000 | 0,112 |
| ... chỉ sáng 15/7 so với sáng 20/7 (cùng giờ) | 0,661 | 0,594 | 0,570 |
| 5. Học NU-Hive, chấm OSBH (mỗi tổ một trạng thái) | 0,393 | 0,459 | 0,741 |
| 5. Học OSBH (mỗi tổ một trạng thái), chấm NU-Hive | 0,550 | 0,466 | 0,660 |
| 6. Học 4 tổ SBCM, chấm NU-Hive | 0,461 | 0,377 | 0,638 |

Lớp "có chúa" của các lát ngày khác chỉ có 2 tệp (52 đơn vị). Ba hạt giống chỉ đổi rừng ngẫu nhiên, nên độ chênh giữa chúng (0 đến 0,07) không phải độ chính xác.

Phép kiểm phụ 13b, phần B: cùng tổ N1, cùng 17 tệp, cùng giờ, chỉ khác loại đơn vị (phút cố định của tệp so với đoạn được đánh dấu có tiếng ong), mô hình học N3. SVM 0,678 so với 0,848; motion 0,680 so với 0,642, nhưng điểm dịch 0,94 đến 1,07 độ lệch chuẩn. Cả hai vượt ngưỡng đã ghi (chênh 0,10 hoặc dịch 0,5 độ lệch chuẩn).

### Đọc kết quả (theo luật đã ghi)

1. **Chia ngẫu nhiên hay theo tệp, mọi công thức đều 0,90 đến 1,00**, kể cả công thức của sản phẩm. Đó là mức 99 % của Bee Together và các kho mã khác: tái lập được, và không nói gì về tổ mới.
2. **Cách chia 2019: chưa tái lập được.** Với bộ đệm 1 phút mỗi tệp, công thức của bài cho 0,58 và 0,65 theo đơn vị, 0,63 theo tệp (13b). Dựng lại trên cả tệp 10 phút, mỗi tệp một dòng như bài (13c): 0,551 và 0,825, trung bình 0,688, dưới ngưỡng 0,75 đã ghi trước. Hai chiều lệch nhau 0,27, đúng kiểu một con số đứng trên hai tổ. Lý do có thể: đoạn 8 kHz (bài dùng dải tần rộng hơn), đoạn đã chuẩn hoá công suất (mất mức âm lượng), cài đặt MFCC; chưa kiểm cái nào. Công thức của sản phẩm cho 0,48 theo cả hai cách: không học được chúa từ một tổ NU-Hive để chấm tổ kia.
3. **Giờ trong ngày lấn át mọi thứ ở các lát ngày khác.** Chiều 12/7 so với sáng 20/7 cho 0,00 đến 0,23 ở mọi cách học và mọi công thức, tức là ngược hẳn; sáng 15/7 so với sáng 20/7 cho 0,57 đến 0,92 khi học trên NU-Hive (cách chia 3 và 4) và 0,42 đến 0,44 khi học trên SBCM. Thêm vào đó, loại đơn vị tự nó đã làm điểm dịch (13b). Theo luật ghi trước, các hàng này không tách được ngày khỏi giờ và loại đơn vị, nên vòng này không trả lời được 0,91 của bài là "chúa" hay "ngày".
4. **Công thức của sản phẩm, học trên 4 tổ SBCM, chấm từng đơn vị NU-Hive: 0,46.** Ở đây không có mốc riêng của tổ: mỗi trạng thái là một ngày riêng, 12 giờ đầu chỉ có một trạng thái. Đây đúng là trường hợp sản phẩm không làm được, và README đã ghi giới hạn đó (cần mốc của chính tổ).
5. **Cách chia 5 đo tên tổ nhiều như đo chúa:** ở OSBH mỗi tổ chỉ có một trạng thái. 0,741 của SVM ở đó không phải bằng chứng.

Điều này đổi cái gì: không đổi mô hình. Mốc 0,91 đến 0,94 trên NU-Hive chưa so được với Nghe Tổ, vì ngay công thức của bài cũng không cho lại số đó trên kho Bee Together (đoạn 2 giây đã chuẩn hoá công suất, 8 kHz). Muốn so đúng cần âm thanh gốc của NU-Hive (Zenodo, CC BY 4.0) và phải có người dùng cho phép tải; ngay cả khi tái lập được, đó vẫn là 2 tổ, 4 ngày.

## Vòng 12 (lần 35), 14/12/2026: đo sức phân xử của hai bộ chấm, không nhận gì

Script: `scripts/experiments/round12_referee.py` (phần A đến D, khoảng 10 phút). Bảng: `reports/tables/round12_referee_sbcm.csv`, `round12_referee_bulic.csv`, `round12_referee_nuhive_days.csv`, `round12_referee_nuhive_pairs.csv`, `round12_referee_scoring_ladder.csv`, `round12_referee_ladder_intervals.csv`, `round12_referee_per_hive.csv`. Ba tác tử soát mã độc lập đọc lại script và bảng; những gì họ tìm ra đã sửa và chạy lại trước khi ghi các số dưới đây (ghi ở đầu tệp script, hai mục sau lần soát mã: khoảng ở A chỉ là cận dưới, cột nhiễu ở B và phép thử ghi trước ở B yếu vì cặp phiên 8 và 9 đổi vị trí).

Vì sao: vòng 7 đến 11 đều do hai bộ chấm quyết định, SBCM (để riêng tổ, để riêng máy ghi) và trại Bulić. Trước khi xét thêm ứng viên nào, đo xem hai bộ chấm phân biệt được chênh lệch cỡ nào. Cách dùng các con số được ghi trong đầu tệp trước khi chạy.

**A. SBCM, công thức đang xuất, chấm như sản phẩm, lấy mẫu lại 61 ngày-tổ 2.000 lần:**

| Phép thử | Câu hỏi | AUROC | Khoảng 95 % | Độ lệch chuẩn |
| --- | --- | --- | --- | --- |
| Tổ chưa nghe | Mọi vấn đề | 0,816 | 0,70 đến 0,91 | 0,053 |
| | Mất chúa | 0,781 | 0,61 đến 0,93 | 0,085 |
| | Hồi phục | 0,823 | 0,70 đến 0,92 | 0,057 |
| | Câu yếu nhất | 0,781 | 0,60 đến 0,88 | 0,073 |
| Máy ghi chưa nghe | Mọi vấn đề | 0,696 | 0,56 đến 0,81 | 0,064 |
| | Mất chúa | 0,605 | 0,33 đến 0,83 | 0,128 |
| | Hồi phục | 0,716 | 0,57 đến 0,84 | 0,069 |
| | Câu yếu nhất | 0,605 | 0,33 đến 0,77 | 0,113 |

Khoảng này chỉ là cận dưới của độ bất định: nó lấy mẫu lại ngày, không lấy mẫu lại tổ, máy ghi, lần học lại hay việc đã chọn công thức trên chính 4 tổ này, và các giờ trong một tổ không độc lập (gộp 24 giờ, mỗi tổ một lần mất chúa, hai tổ cùng đợt bị lấy chúa cùng giờ). Câu mất chúa đứng trên 9 ngày-tổ có chúa và 21 ngày-tổ mất chúa.

Chênh lệch giữa hai mô hình trên máy lạ có độ lệch chuẩn khoảng 0,07 (vòng 8 và 10). Với luật "hơn trong 90 % lần lấy mẫu lại", mức tăng quan sát phải từ khoảng +0,09 mới qua, và mức tăng thật phải cỡ +0,15 mới qua được bốn lần trong năm. Vòng 10 (+0,095, 82 %) nằm đúng ở mép đó.

**B. Bulić, mô hình đang xuất, từng cặp phiên trong cùng một tổ và một máy ghi:**

| Cặp | Cách nhau | Vị trí theo bảng phiên | Số tệp | AUROC "phiên mất chúa cao hơn" | Nhiễu (độ lệch chuẩn khi không có gì) |
| --- | --- | --- | --- | --- | --- |
| Tổ 1, máy 2: phiên 14 (mất chúa) và 8 (có chúa) | 29 phút | cùng | 17 và 17 | 0,730 | 0,100 |
| Tổ 1, máy 3: phiên 7 (có chúa) và 13 (mất chúa) | 15 phút | cùng | 11 và 19 | 0,636 | 0,111 |
| Tổ 1, máy 2: phiên 14 (mất chúa) và 9 (có chúa) | 48 phút | khác | 17 và 15 | 0,439 | 0,104 |
| Tổ 2, máy 1: phiên 12 (mất chúa) và 6 (có chúa) | 32 phút | khác | 18 và 42 | 0,754 | 0,082 |
| | | | | **AUROC "phiên sau cao hơn", cùng trạng thái** | |
| Tổ 1, máy 2: phiên 8 và 9, cùng có chúa | 20 phút | khác | 17 và 15 | **0,874** | 0,104 |
| Tổ 4, máy 2: phiên 3 và 4, cùng có chúa | 48 phút | khác | 21 và 53 | 0,524 | 0,075 |
| Tổ 4, máy 3: phiên 10 và 11, cùng mất chúa | 21 phút | cùng | 10 và 12 | 0,425 | 0,126 |

Cột nhiễu là độ lệch chuẩn của một AUROC khi không có khác biệt nào và các tệp độc lập; các tệp của một phiên thì không độc lập, nên nhiễu thật lớn hơn. Đọc như vậy:

- Chỉ hai cặp so sạch (cùng tổ, cùng máy, cùng vị trí, khác trạng thái): 0,730 và 0,636, đúng chiều, cách 0,5 khoảng 1,2 đến 2,3 lần nhiễu.
- Khi máy ghi chuyển sang vị trí kia mà trạng thái không đổi (phiên 8 và 9), điểm tách 0,874, khoảng 3,6 lần nhiễu. Vị trí đặt tổ làm điểm dịch mạnh hơn trạng thái chúa, và hai cặp khác trạng thái còn lại đều đổi vị trí. Nhưng đây là một quan sát, không phải phép đo nhiễu: phiên 8 và 9 cùng nhóm ba phiên (tổ 1, máy 2) với cặp sạch 0,730, và cặp cùng trạng thái sạch duy nhất (phiên 10 và 11, cùng vị trí) là 0,425, trong nhiễu. Hai nhóm của tổ 4 chỉ có một trạng thái nên không vào điểm 0,66.
- Với hai cặp sạch, mỗi cặp nhiễu khoảng ±0,1, số trung bình của Bulić có nhiễu cỡ ±0,07 trước cả tương quan trong phiên. Nhiễu của hiệu hai mô hình chấm trên cùng tệp thì chưa đo, và vị trí, máy ghi đi cùng nhãn. Vì vậy không chênh lệch nào mà vòng 7 đến 11 đọc trên Bulić (0,008 đến 0,14) là bằng chứng mô hình này phát hiện mất chúa tốt hơn mô hình kia.

Đọc lại bảng phiên của chính bộ dữ liệu (`data/raw/bulic/README.md`) còn thấy thêm:

- Mỗi tổ được chia đôi, một nửa giữ chúa; tài liệu không ghi ngày chia, nên không biết nửa mất chúa đã mất chúa bao lâu khi ghi. Mọi phiên nằm gọn trong hai buổi sáng.
- 79 % số tệp của máy esp32-03 là phiên mất chúa; ở hai máy kia 13 đến 14 %.
- Cột "vị trí" không đọc được thành một nửa tổ cố định: ở tổ 1 và tổ 4, cùng một vị trí mang cả hai trạng thái trong cùng buổi sáng (tổ 1 "bên trong": có chúa lúc 8:49, mất chúa lúc 9:04, có chúa lúc 9:28).

**C. NU-Hive và các lát ngày TBON, chấm bằng công thức học trên 4 tổ SBCM (thiết lập norm2; chạy lại sau khi bỏ các đoạn "không có tiếng ong" khỏi TBON, xem quy tắc 42):** AUROC giữa các đơn vị trong từng tổ: N1 0,577 (đúng chiều), N3 0,314 (ngược chiều); trung bình hai tổ 0,446. Tổ N3 có hai ngày trọn (14/7 mất chúa, 28/7 có chúa, cả ngày, thư mục NUHIVE) và ba lát vài giờ (12/7 15 đến 17 giờ và 15/7 6 đến 7 giờ mất chúa; 20/7 hai tệp lúc 6 giờ có chúa, thư mục TBON). Điểm trung bình đi theo lịch chứ không theo chúa: 12/7 0,592; 14/7 0,678; 15/7 0,712; 20/7 0,740; 28/7 0,731. Cặp cùng giờ trong ngày (15/7 và 20/7, đều sáng sớm) 0,421; cặp hai ngày trọn (14/7 và 28/7) 0,340; cả sáu cặp của N3 ngược chiều. Sáu cặp đó là một lưới 3 × 2 của một tổ, không phải sáu bằng chứng. Trước khi bỏ đoạn không có tiếng ong, sáu cặp là 0,20 đến 0,44; kết luận không đổi.

**D. Cùng một bộ dự đoán, bốn cách chấm** (thêm sau khi đọc A đến C, chỉ để mô tả):

| Cách chấm | Tổ chưa nghe | Máy ghi chưa nghe |
| --- | --- | --- |
| Từng đoạn 1 phút, một ngưỡng cho mọi tổ | 0,574 | 0,593 |
| Từng bản ghi một giờ | 0,601 | 0,637 |
| Trừ mốc 12 giờ đầu của chính tổ | 0,662 | 0,596 |
| Rồi trung bình 24 giờ (sản phẩm) | **0,816** | **0,696** |

Chấm theo dạng của bài "Bee Together" (từng đoạn, ngưỡng 0,5, để riêng từng tổ): độ đúng 56,2 / 63,2 / 29,4 / 56,3 % cho S1 / S3 / S4 / S5, trong khi một đáp án cho cả tổ đã được 73,6 / 65,2 / 76,7 / 72,1 %.

### Đọc kết quả

1. **SBCM đo được, nhưng thô.** Khoảng tin cậy của số chính rộng khoảng ±0,1. Với 4 tổ, mỗi tổ một lần mất chúa, không vòng nào có thể chứng nhận một mức tăng vừa phải. Thêm hạt giống không làm hẹp lại; chỉ thêm tổ và thêm ngày làm được.
2. **Bulić không phân xử được giữa hai mô hình.** Phép thử ghi trước (một cặp cùng trạng thái xa 0,5 bằng trung bình các cặp khác trạng thái) có kích hoạt, nhưng một tác tử soát mã chỉ ra nó yếu: khoảng cách tới 0,5 luôn dương kể cả khi không có gì, và cặp kích hoạt nó (phiên 8 và 9) còn đổi vị trí, nên không phải cặp cùng trạng thái sạch. Kết luận đứng trên cả bảng: chỉ hai cặp so sạch, nhiễu mỗi cặp ±0,1, vị trí và máy ghi đi cùng nhãn, không rõ đàn đã mất chúa bao lâu, bảng phiên mâu thuẫn. Hai cặp sạch đều đúng chiều, nên mô hình không sụp ở máy ghi ESP32; nhưng 0,66 không đo được nó phát hiện mất chúa tốt đến đâu. Bulić chỉ còn là phép thử khói (quy tắc 35).
3. **Hệ quả cho các vòng trước:** quyết định của vòng 8 và 10 vẫn đúng (không nhận gì), nhưng câu giải thích "hỏng ở trại ngoài" trong quy tắc 26, 27, 32 chỉ còn là quan sát. Phương án phụ NS2 của vòng 11 (+0,045 trên Bulić) cũng nằm trong nhiễu này.
4. **Số của sản phẩm và số của bài báo là hai bài toán khác nhau** (quy tắc 37). Ở phép thử để riêng tổ, phần lớn điểm của sản phẩm đến từ mốc riêng của tổ và việc gộp 24 giờ (0,601 lên 0,662 rồi 0,816), không đến từ việc nghe một bản ghi lẻ; ở phép thử máy ghi, trừ mốc làm điểm giảm (0,637 xuống 0,596) và chỉ việc gộp 24 giờ đưa lên 0,696.
5. **Mô hình học trên SBCM không mang sang NU-Hive**: nó xếp các ngày của N3 theo lịch. Đây là cùng một dấu hiệu "bẫy mùa" của quy tắc 2, thấy ở một bộ dữ liệu khác.

Điều này đổi cái gì: không đổi mô hình. Đổi cách báo số: README ghi khoảng tin cậy cạnh số chính, ghi rõ 0,66 ở Bulić không phải bằng chứng, và so với bài báo bằng đúng cách chấm của họ ([moc_cong_bo.md](moc_cong_bo.md)).

## Vòng 11 (lần 34), 14/12/2026: học trò ồn trên tổ của máy ghi khác, phương án chính KHÔNG đạt

Script: `scripts/experiments/round11_noisy_student.py` (57 phút). Bảng: `reports/tables/round11_noisy_student.csv`, `round11_noisy_student_runs.csv`. Đây là ý 5 trong hàng chờ, học từ Xie và cộng sự 2020 và các đội thắng BirdCLEF (tài liệu mục 2, 8, 9).

Cách làm: thầy là công thức đang xuất, học trên 4 tổ SBCM. Thầy chấm nhãn cho 3.450 đơn vị 10 giây của hai tổ NU-Hive (máy ghi khác, CC BY 4.0); nhãn thật của NU-Hive không dùng để học. Trò học trên SBCM cộng các nhãn đó (NS). Phương án phụ NS2 làm thêm một lượt với NS làm thầy. Mọi thứ ở thiết lập "norm2", đơn vị 10 giây, ba hạt giống.

| Luật đặt trước cho NS | Thầy T0 | NS (chính) | NS2 (phụ) |
| --- | --- | --- | --- |
| 1. Bulić hơn ít nhất 0,03 | 0,669 | 0,681: **hỏng** | 0,714: đạt |
| 2. Ít nhất 2 trong 3 nhóm Bulić không tụt quá 0,02 | 0,647 / 0,498 / 0,862 | 0,626 / 0,501 / 0,916: đạt | 0,640 / 0,557 / 0,945: đạt |
| 3. Trung bình 4 tổ SBCM để riêng không tụt quá 0,01 | 0,566 | 0,570: đạt | 0,580: đạt |

Nhãn thầy chấm cho NU-Hive, so với nhãn thật để riêng: đúng 48,6 % (NS) và 49,6 % (NS2), tức là ngang tung đồng xu; thầy gọi "có vấn đề" cho 78 % rồi 88 % số đơn vị.

### Đọc kết quả

1. **Phương án chính không đạt**: +0,012, dưới ngưỡng 0,03 và dưới mức nhiễu đã biết (quy tắc 4).
2. **NS2 vượt cả ba điều kiện nhưng là phương án phụ** (quy tắc 18): chỉ là tín hiệu, không được nhận. Và mức tăng +0,045 của nó nằm gần hết trong một nhóm (B2 với máy esp32-01: 0,862 lên 0,945).
3. **Thầy đoán mò trên NU-Hive (48,6 %) thì trò không học được gì về ong chúa từ đó.** Nếu trò có khác thầy thì nhiều khả năng là do cách chuẩn hoá và trọng số giữa các tổ đổi đi khi thêm 3.450 đơn vị của một máy ghi khác (giả thuyết, chưa đo), không phải do kiến thức mới.
4. **Vòng 12 ngay sau đó đo được rằng Bulić không phân xử nổi chênh lệch cỡ này** (chỉ hai cặp phiên so sạch, mỗi cặp nhiễu khoảng ±0,1), nên tín hiệu của NS2 không thể xác nhận bằng chính Bulić.

Điều này đổi cái gì: ý 5 đóng lại với dữ liệu hiện có. Nó chỉ mở lại khi có bản ghi không nhãn của tổ khác mà thầy chấm đúng rõ ràng hơn may rủi (kiểm trước, quy tắc 34).

## Vòng 10 (lần 33), 14/12/2026: máy ghi giả lập, qua 4 trong 5 điều kiện, KHÔNG nhận

Script: `scripts/experiments/round10_recorder_aug.py` (16 phút, có GPU để tính lại đặc trưng). Bảng: `reports/tables/round10_recorder_aug.csv`, `round10_recorder_aug_runs.csv`. Đây là ý 4 trong hàng chờ, học từ các hệ thống DCASE (tài liệu mục 7).

Cách làm: mỗi bản ghi của tổ huấn luyện được cho qua hai "máy ghi" ngẫu nhiên (đáp ứng tần số, nhiễu nền 5 đến 30 dB, cắt đỉnh mềm, 8 đến 12 bit), tính lại đặc trưng từ âm thanh, rồi huấn luyện công thức đang xuất trên bản sạch cộng hai bản đó. Chấm luôn trên bản sạch. Không có nhánh nhãn mềm (quy tắc 21, 22).

| Điều kiện đặt trước | C0 đang xuất | Có máy ghi giả lập | Kết quả |
| --- | --- | --- | --- |
| 1. Robust hơn ít nhất 0,03 | 0,605 | 0,700 | Đạt |
| 2. Không tình huống nào tụt quá 0,01 (tổ lạ / máy lạ) | 0,781 / 0,605 | 0,815 / 0,700 | Đạt |
| 3. Bulić không tụt quá 0,01 | 0,660 | 0,652 | Đạt |
| 4. Không tụt quá 0,02 ở ít nhất 2 trong 3 tổ (máy lạ) | S1 0,583; S3 0,333; S4 0,973 | S1 0,697; S3 0,554; S4 0,998 | Đạt |
| 5. Máy lạ: hơn trong ít nhất 90 % lần lấy mẫu lại theo ngày | | 82,0 %; chênh +0,087 [−0,046; +0,231] | **Hỏng** |

Độ lệch giữa 3 hạt giống: 0,003 đến 0,006. Mô tả thêm: đặc trưng motion lệch 0,36 độ lệch chuẩn khi đổi máy ghi giả lập (không bất biến như tên gọi); mô hình cũ nghe bản thử qua máy giả lập cho tổ lạ 0,809 và máy lạ 0,646, tức là nhiễu thêm vào không làm nó kém đi.

### Đọc kết quả

1. **Đây là lần gần nhất trong 33 lần thử**, và khác vòng 8 ở ba chỗ: không thêm đặc trưng nào, cả ba tổ cùng tăng, trại ngoài không tụt.
2. **Vẫn không nhận, vì hai lý do.** Luật ghi trước đòi 90 % và chỉ được 82 %. Và ở trại ngoài Bulić, nơi máy ghi lạ thật, không có gì cải thiện (0,652 so với 0,660): thứ được cho là chữa bệnh "máy lạ" lại không giúp ở máy lạ thật.
3. **Khoảng tin cậy rộng là do số ngày ít, không phải do phương pháp.** Thêm bản giả lập hay thêm hạt giống không làm nó hẹp lại; chỉ thêm tổ và thêm ngày mới làm được.
4. Không được chạy lại vòng này với luật nới ra hay với cấu hình chỉnh cho đến khi qua (quy tắc 5, 31).

Điều này đổi cái gì: ý 4 không đóng. Nó là ứng viên đầu tiên đáng chạy lại **khi có thêm tổ**, với đúng luật này.

*Sửa sau vòng 12 (cùng ngày):* lý do thứ hai ở ý 2 không đứng được: 0,652 với 0,660 trên Bulić không nói gì về máy lạ thật, vì bộ này không phân xử được giữa hai mô hình. Lý do còn lại là điều kiện 5, và nó đủ. Khi chạy lại với thêm tổ, điều kiện 3 về Bulić chỉ còn là phép thử khói.

## Vòng 9 (lần 32), 14/12/2026: "tổ mất chúa to hơn" KHÔNG lặp lại được

Script: `scripts/experiments/round9_loudness.py` (vài giây, không huấn luyện gì). Bảng: `reports/tables/round9_loudness.csv`.

Nguồn ý: bài Nectar 2026 (tài liệu mục 12) thấy tổ mất chúa to hơn 1 đến 3 dB. Mình đo độ to của mỗi giờ so với 12 giờ đầu của chính tổ, trung bình 24 giờ, chiều cố định trước (to hơn = báo động). Luật: là tín hiệu nếu số yếu nhất ≥ 0,65 và câu mất chúa trong mọi tổ > 0,55.

| Điểm | Mất chúa | Hồi phục | S1 | S3 | S4 | Chênh dB khi mất chúa (S1 / S3 / S4) |
| --- | --- | --- | --- | --- | --- | --- |
| Độ to chung | 0,505 | 0,647 | 0,508 | 0,760 | 0,690 | −0,16 / +0,99 / +0,20 |
| 6 dải mel thấp nhất | 0,451 | 0,620 | 0,534 | 0,611 | 0,272 | −0,16 / +0,72 / −0,45 |

Kết luận: không mang sang được. Chỉ S3 to lên gần 1 dB; S1 không đổi, S4 dải thấp còn nhỏ đi. Mức 1 đến 3 dB của họ là trung bình trên hàng trăm cặp đã ghép theo cỡ đàn; trong một tổ theo thời gian, độ to còn đổi theo cỡ đàn và thời tiết.

### Kết quả tìm kiếm ngày 14/12 (chi tiết ở tài liệu mục 12 đến 15)

- Không có bộ dữ liệu công khai mới nào theo dõi cùng một tổ qua lúc có chúa và mất chúa.
- Nhóm có 3.285 tổ cũng chỉ đạt 0,63 ở trại chưa nghe và cũng thấy mô hình học sẵn không giúp.
- Việc duy nhất còn mở mà không cần huấn luyện: nhờ người mở trang Kaggle của bộ "with Queen and without Queen" xem có mã tổ và ngày ghi không.

## Vòng 8 (lần 31), 14/12/2026: tập hợp 5 mô hình KHÔNG được xác nhận, giữ mô hình đang xuất

Script: `scripts/experiments/round8_big_confirm.py` (5 phút). Bảng: `reports/tables/round8_big_confirm.csv`, `round8_big_confirm_runs.csv`, `round8_big_confirm_bootstrap.csv`.

Câu hỏi duy nhất: con số 0,675 thấy tình cờ ở vòng 7 có thật không. Không chưng cất, không chọn lựa. Luật đặt trước: phải đạt cả bốn điều.

| Điều kiện | C0 đang xuất | BIG 5 mô hình | Kết quả |
| --- | --- | --- | --- |
| 1. Robust hơn ít nhất 0,03 (3 hạt giống) | 0,605 | 0,677 | Đạt |
| 2. Không tình huống nào tụt quá 0,01 (tổ lạ / máy lạ) | 0,781 / 0,605 | 0,805 / 0,677 | Đạt |
| 3. Máy lạ: hơn trong ít nhất 90 % lần lấy mẫu lại theo ngày | | 83,7 %; chênh +0,058 [−0,054; +0,203] | **Hỏng** |
| 4. Trại ngoài Bulić không tụt quá 0,01 | 0,660 | 0,519 | **Hỏng** |

Chỉ để mô tả (không dùng để chọn), robust / Bulić của từng phần: motion logistic 0,541 / 0,650; motion rừng 0,528; motion LightGBM 0,496 / 0,495; CNN14 LightGBM 0,618 / 0,383; CNN14 logistic 0,577 / 0,516; ba mô hình motion 0,563 / 0,588; hai mô hình CNN14 0,624 / 0,409.

Câu mất chúa trong từng tổ (máy lạ): C0 là S1 0,583, S3 0,333, S4 0,973; BIG là S1 0,503, S3 0,673, S4 0,954. Toàn bộ mức tăng đến từ một tổ (S3).

### Bài học

1. **Mức tăng +0,07 trên SBCM là thật về mặt số học nhưng không mang đi được.** Ở trại ngoài, BIG gần như đoán mò (0,519), còn công thức đang xuất giữ 0,660.
2. **CNN14 đảo chiều trên máy ghi ESP32** (0,383 đến 0,409, dưới 0,5). "Máy ghi lạ" trong SBCM chỉ là loại máy thứ hai của cùng một thí nghiệm; nó không đại diện cho máy lạ thật. CNN14 mắc đúng bệnh của họ màu âm (lần 6).
3. **Mức tăng dồn vào một tổ** (S3 từ 0,33 lên 0,67) nên khoảng tin cậy của hiệu trùm qua 0.
4. **Phép thử ở trại ngoài là thứ đã chặn một lần đổi mô hình sai.** Nếu chỉ nhìn SBCM thì BIG đã qua điều kiện 1 và 2.

*Sửa sau vòng 12 (cùng ngày):* ý 4 nói quá. BIG đã hỏng điều kiện 3 ngay trên SBCM (83,7 %), nên không cần Bulić cũng không nhận. Và vòng 12 cho thấy Bulić không phân biệt được hai mô hình: chênh 0,660 với 0,519 nằm trong khoảng hai phiên cùng trạng thái có thể lệch nhau. Ý 1 và ý 2 chỉ còn là quan sát.

Hệ quả cho hàng chờ: ý 1, 2, 3 và 6 bên dưới đều dựa vào thầy có CNN14 hoặc biểu diễn học sẵn, nay đóng lại. Còn ý 4 và 5, cả hai đều cần dữ liệu mới.

## Vòng 7 (lần 30 trong nhật ký huấn luyện), 14/12/2026: KHÔNG đạt, giữ mô hình đang xuất

Script: `scripts/experiments/round7_distill.py` (chạy 27 phút, CPU). Bảng: `reports/tables/round7_distill.csv` (tóm tắt), `round7_distill_runs.csv` (từng hạt giống), `round7_distill_teachers.csv` (chất lượng nhãn mềm).

### Luật đặt trước khi chạy

- Trò = công thức đang xuất (motion, logistic C = 0,01 + rừng lá 15), học trên 0,5 × nhãn mềm của thầy + 0,5 × nhãn cứng.
- Hai thầy: `self` (chính công thức đang xuất), `big` (5 mô hình: motion × {logistic, rừng, LightGBM} + CNN14 × {LightGBM, logistic}).
- Bốn kiểu nhãn mềm: `in` (thầy chấm lại thứ đã học), `oof` (thầy chấm tổ thầy chưa nghe), `own` (oof rồi trừ mốc của tổ), `ctx` (oof, trừ mốc, trung bình 24 giờ).
- Chấm như sản phẩm: mốc 12 giờ + trung bình 24 giờ; tổ chưa nghe và máy ghi chưa nghe; số yếu nhất giữa câu mất chúa và câu hồi phục; `robust` = số thấp hơn của hai tình huống; 3 hạt giống.
- Phương án chính `big/ctx` chỉ được nhận nếu robust ≥ đối chứng + 0,03, không tình huống nào tụt quá 0,01, và trại ngoài Bulić không tụt quá 0,01. Bảy phương án còn lại chỉ là phụ.

### Kết quả (AUROC, trung bình 3 hạt giống)

| Mô hình | Tổ lạ: mất chúa | Tổ lạ: hồi phục | Máy lạ: mất chúa | Máy lạ: hồi phục | Robust | So với C0 | Bulić |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **C0 công thức đang xuất** | 0,781 | 0,823 | 0,605 | 0,716 | **0,605** | | 0,661 |
| C1 đường trò, nhãn cứng 2 lớp | 0,746 | 0,816 | 0,553 | 0,753 | 0,553 | −0,052 | 0,643 |
| self/in | 0,763 | 0,818 | 0,554 | 0,757 | 0,554 | −0,051 | 0,658 |
| self/oof | 0,738 | 0,847 | 0,581 | 0,841 | 0,581 | −0,024 | 0,694 |
| self/own | 0,706 | 0,844 | 0,560 | 0,818 | 0,560 | −0,045 | 0,683 |
| self/ctx | 0,752 | 0,823 | 0,555 | 0,783 | 0,555 | −0,050 | 0,654 |
| big/in | 0,769 | 0,821 | 0,559 | 0,763 | 0,559 | −0,046 | 0,652 |
| big/oof | 0,708 | 0,854 | 0,520 | 0,858 | 0,520 | −0,085 | 0,684 |
| big/own | 0,697 | 0,832 | 0,497 | 0,838 | 0,497 | −0,108 | 0,661 |
| **big/ctx (phương án chính)** | 0,757 | 0,807 | 0,548 | 0,802 | 0,548 | **−0,057** | 0,635 |
| Thầy `big` dùng thẳng làm mô hình (1 hạt giống) | 0,803 | 0,797 | 0,675 | 0,726 | 0,675 | +0,070 | chưa đo |

Độ lệch giữa các hạt giống: 0,001 đến 0,014. Đối chứng C0 khớp `reports/final.json` (0,778 và 0,606 ở hạt giống 42).

Quyết định theo luật: **big/ctx thua, giữ mô hình đang xuất.** Không phương án phụ nào vượt ngưỡng.

### Vì sao hỏng

1. **Thầy không biết gì hơn nhãn cứng ở mức đoạn ghi.** Nhãn mềm `oof` chỉ xếp đúng 0,58 đến 0,60 trong tổ thầy chưa nghe; `ctx` 0,72 đến 0,77. Trộn thứ đó vào nhãn là thêm nhiễu, không thêm kiến thức.
2. **Nhãn mềm ngoài tổ đẩy câu hồi phục lên, kéo câu mất chúa xuống.** Máy lạ: hồi phục 0,75 lên 0,84 đến 0,86, mất chúa 0,55 xuống 0,50 đến 0,52. Thầy ở tổ lạ chủ yếu thấy "đầu mùa khác cuối mùa" (bẫy lần 9) và dạy lại đúng cái đó.
3. **Nhãn mềm `in` gần như là nhãn cứng** (xếp đúng 0,95 đến 0,99): trò bằng C1, không học thêm gì.
4. **Đường trò tự nó đã thua 0,05.** Trò học 2 lớp (có vấn đề hay không) và cân lớp bằng trọng số; công thức đang xuất học 3 trạng thái. So với C1, chưng cất chỉ xê dịch trong mức nhiễu ở câu mất chúa. Lần 25 đo ở đơn vị 10 giây thấy 2 lớp và 3 lớp ngang nhau; ở thiết lập sản phẩm thì không ngang.
5. **Trò không lấy được lợi thế của thầy lớn.** Thầy `big` tự nó đạt 0,675 trên máy lạ, trò của nó 0,50 đến 0,56. Lợi thế nằm ở đặc trưng CNN14 mà trò không có.

### Tín hiệu để lại (chưa phải kết quả)

- Thầy `big` dùng thẳng: robust 0,675 so với 0,605. Đây là quan sát ngoài luật, một hạt giống, và cần mạng CNN14 327 MB khi chạy (lần 5 đã bỏ vì lý do này). Muốn dùng phải khai báo một vòng riêng: 3 hạt giống, quy trình lồng nhau, tính đặc trưng CNN14 cho Bulić để chấm trại ngoài.
- `self/oof` cho Bulić 0,694 so với 0,661, nhưng thua trên SBCM. Ba nhóm của Bulić quá ít để tin.

## Hàng chờ ý tưởng (chưa thử, theo thứ tự đáng làm)

| # | Ý tưởng | Từ bài | Điều kiện trước khi thử |
| --- | --- | --- | --- |
| 1 | Xác nhận tập hợp `big` làm mô hình (không chưng cất), rồi mới tính chuyện thu nhỏ | 2 | Khai báo trước; đo riêng từng thành viên chỉ để mô tả, không để chọn; cân nhắc 327 MB **ĐÃ ĐÓNG sau vòng 8** |
| 2 | Trò 3 trạng thái: nhãn mềm là phân phối 3 lớp của thầy, để không mất 0,05 của đường 2 lớp | 1 | Chỉ đáng làm nếu ý 1 xác nhận thầy hơn thật **ĐÃ ĐÓNG sau vòng 8** |
| 3 | Trò học cả đặc trưng CNN14 nén (PCA) thay vì chỉ motion | 7 | Như trên; khi đó là đổi đặc trưng, không còn là chưng cất **ĐÃ ĐÓNG sau vòng 8** |
| 4 | Giả lập máy ghi lạ cho thầy (đáp ứng xung micro, Freq-MixStyle) | 7 | Phải tính lại đặc trưng từ âm thanh gốc; kiểm trước xem lỗi trên máy lạ có phải do micro **ĐÃ THỬ ở vòng 10: +0,095 trên SBCM, Bulić không đổi, bootstrap 82 %. Chờ thêm tổ rồi chạy lại đúng luật cũ** |
| 5 | Chấm nhãn mềm cho bản ghi không nhãn của tổ khác (học trò ồn) | 2, 8, 9 | Cần tổ không nhãn ngoài SBCM và ngoài Bulić **ĐÃ THỬ ở vòng 11 với NU-Hive: phương án chính +0,012, không đạt; nhãn thầy chấm chỉ đúng 48,6 %. Đóng với dữ liệu hiện có** |
| 6 | Thầy là bộ mã hoá âm thanh sinh vật (BioME) | 11 | Kiểm giấy phép và kích thước; lần 4, 5 cho thấy biểu diễn chung không hơn **ĐÃ ĐÓNG sau vòng 8** |

Ý nào cũng bị chặn bởi cùng một giới hạn: 4 tổ. Thêm tổ có trạng thái đổi theo thời gian, ở trại khác, vẫn là việc cần nhất, trước hết để làm trọng tài; vòng 14 cho thấy đường "thêm tổ thì tăng" (lần 13) phần lớn nhờ tổ cùng máy ghi và tổ cùng đợt (quy tắc 41).
