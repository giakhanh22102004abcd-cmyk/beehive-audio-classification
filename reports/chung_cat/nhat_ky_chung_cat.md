# Nhật ký chưng cất

Mỗi vòng: luật đặt trước, số đo, bài học, và hàng chờ ý tưởng. Cách người khác làm: [tai_lieu.md](tai_lieu.md). Việc không được làm: [quy_tac.md](quy_tac.md).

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
| 5 | Chấm nhãn mềm cho bản ghi không nhãn của tổ khác (học trò ồn) | 2, 8, 9 | Cần tổ không nhãn ngoài SBCM và ngoài Bulić; hiện chưa có nguồn hợp lệ |
| 6 | Thầy là bộ mã hoá âm thanh sinh vật (BioME) | 11 | Kiểm giấy phép và kích thước; lần 4, 5 cho thấy biểu diễn chung không hơn **ĐÃ ĐÓNG sau vòng 8** |

Ý nào cũng bị chặn bởi cùng một giới hạn: 4 tổ. Thêm tổ có trạng thái đổi theo thời gian vẫn là đòn bẩy chính (lần 13).
