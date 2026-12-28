# Hỏi và đáp phản biện: 44 câu khó

> **Mục tiêu:** trả lời trước những câu mà người có chuyên môn sẽ hỏi, mỗi câu có số và chỗ để tự kiểm.\
> **Điểm nhấn:** mô hình nhận ra được vấn đề trên tổ lạ (AUROC 0,81); chưa chắc ở máy ghi lạ (0,69); **chưa có bằng chứng** ở một đợt thay chúa khác (0,59) hay một trại khác (0,56).

Mọi con số chính ở đây tính lại được bằng một lệnh, chỉ cần Python: `python scripts/check_report.py`.

| Nhóm câu hỏi | Câu |
| --- | --- |
| Phép đo có đúng không | [1. AUROC là gì](#1-auroc-081-nghĩa-là-gì-sao-không-báo-độ-chính-xác) · [2. Rò rỉ dữ liệu](#2-dữ-liệu-kiểm-tra-có-bị-lộ-vào-phần-học-không) · [3. Cỡ mẫu](#3-chỉ-có-bốn-tổ-thì-kết-luận-được-gì) · [4. Khoảng tin cậy](#4-khoảng-95-được-tính-thế-nào-có-lạc-quan-không) · [5. Lỗi trong dữ liệu gốc](#5-dữ-liệu-gốc-có-lỗi-gì-không) · [41. Điểm có phải phần trăm](#41-điểm-của-máy-có-phải-là-phần-trăm-chắc-chắn-không) |
| Mô hình học cái gì | [6. Vì sao tiếng ong đổi](#6-vì-sao-mất-chúa-lại-làm-tiếng-ong-đổi) · [7. Máy nghe thấy gì mà báo](#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa) · [8. Mốc riêng](#8-lấy-mốc-của-chính-tổ-đem-chấm-có-phải-là-nhìn-trước-đáp-án-không) · [9. Học mùa](#9-có-khi-nào-mô-hình-học-mùa-chứ-không-học-ong-chúa) · [10. Học micro](#10-có-khi-nào-mô-hình-học-chiếc-micro) · [11. Cảm biến](#11-vì-sao-bỏ-nhiệt-độ-và-độ-ẩm) · [12. Học sâu](#12-vì-sao-không-dùng-học-sâu) |
| So với bên ngoài | [13. Trại khác](#13-đem-sang-trại-khác-thì-sao) · [14. Bài báo 99%](#14-nhiều-bài-báo-đạt-9599-sao-ở-đây-chỉ-081) · [32. Máy đã bán](#32-ngoài-thị-trường-đã-có-máy-theo-dõi-tổ-ong-máy-này-khác-gì) |
| Có chọn số đẹp không | [15. Mô hình điểm cao hơn](#15-trong-bảng-có-mô-hình-điểm-cao-hơn-sao-không-dùng) · [16. Chọn mô hình](#16-thử-nhiều-lần-thì-có-phải-chỉ-công-bố-lần-đẹp-nhất) · [17. Luật ghi trước](#17-luật-ghi-trước-có-kiểm-chứng-được-không) · [18. Mốc 3 giờ, 8 bản ghi](#18-hình-cho-thấy-mốc-3-giờ-tốt-hơn-12-giờ-sao-không-đổi) · [39. Trung bình hay trung vị](#39-mốc-là-trung-bình-của-mười-hai-giờ-sao-không-lấy-trung-vị-cho-bền) · [40. Lấy mốc lúc khác](#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không) |
| Dùng được không | [19. Nhắc nhầm](#19-thực-tế-sẽ-nhắc-nhầm-bao-nhiêu) · [20. Phần dạy mở tổ](#20-phần-dạy-mở-tổ-lấy-ở-đâu-đã-ai-kiểm-chưa) · [21. Không có tiếng ong](#21-bước-nhận-ra-không-có-tiếng-ong-tốt-tới-đâu) · [22. Trình duyệt và Python](#22-trang-web-và-bản-python-có-cho-cùng-kết-quả) · [23. Tái lập](#23-người-khác-chạy-lại-có-ra-đúng-số-không) · [24. Mỗi giờ ghi bao lâu](#24-mỗi-giờ-ghi-bao-lâu-thì-đủ) · [25. Tệp nén](#25-máy-ghi-lưu-tệp-nén-mp3-m4a-thì-đèn-còn-đúng-không) · [26. Bắt đầu muộn vài giây](#26-máy-ghi-bắt-đầu-muộn-vài-giây-thì-đèn-có-đổi-không) · [27. Mưa gió](#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không) · [28. Lấy tiếng lúc khỏe mới](#28-mở-tổ-thấy-khỏe-có-nên-lấy-tiếng-mới-làm-chuẩn-không) · [29. Tự chỉnh âm lượng](#29-máy-ghi-tự-chỉnh-âm-lượng-thì-đèn-có-còn-đúng-không) · [30. Đáng tiền không](#30-gắn-máy-cho-mọi-tổ-thì-có-đáng-tiền-không) · [31. Điều gì đổi kết luận](#31-điều-gì-sẽ-làm-nhóm-đổi-kết-luận) · [33. Đàn bỏ đi](#33-đàn-bỏ-đi-hay-chết-thì-máy-có-biết-không) · [34. Ong nội](#34-nuôi-ong-nội-thì-dùng-được-không) · [35. Ai xem được](#35-ai-xem-được-sổ-và-nghe-được-tiếng-của-trại) · [36. Không có tin là sao](#36-không-có-tin-thì-là-trại-yên-hay-máy-hỏng) · [37. Ong trét keo](#37-ong-trét-keo-bịt-micro-thì-đèn-có-còn-đúng-không) · [38. Máy nổ, đường xe, loa](#38-trại-cạnh-đường-cạnh-máy-nổ-nhà-có-loa-thì-đèn-có-còn-đúng-không) · [42. Đổi micro](#42-đổi-micro-hay-mua-micro-loại-khác-thì-đèn-có-còn-đúng-không) · [43. Quay mật, dời trại, chia đàn](#43-quay-mật-dời-trại-chia-đàn-thay-chúa-thì-đèn-có-còn-dùng-được-không) · [44. Sóng Wi-Fi và ong](#44-sóng-wi-fi-của-máy-ghi-có-hại-ong-không) |

## Phép đo có đúng không

> **Mục tiêu:** kiểm chính cái thước trước khi tin con số.\
> **Điểm nhấn:** bốn tổ, hai ngày bắt chúa. Đây là giới hạn lớn nhất, và không mô hình nào sửa được nó.

### 1. AUROC 0,81 nghĩa là gì, sao không báo độ chính xác?

**Lấy ngẫu nhiên một giờ tổ có vấn đề và một giờ yên ổn, máy cho giờ có vấn đề điểm cao hơn 81 trên 100 lần.** Đoán mò được 50.

Độ chính xác dễ gây hiểu lầm khi hai nhóm lệch nhau. Ở đây 65% số giờ được chấm là yên ổn, nên một chương trình luôn nói "ổn" đã đúng 65% mà không phát hiện được gì. Ở mức theo dõi, máy đúng 76%, tức chỉ hơn cách nói bừa đó 11 điểm. Vì vậy báo cáo nêu AUROC, rồi nêu riêng tỉ lệ bắt được và tỉ lệ nhắc nhầm.

*Tự kiểm:* `check_report.py`, ba bảng đầu và hai bảng "Mức theo dõi", "Mức báo động".

### 2. Dữ liệu kiểm tra có bị lộ vào phần học không?

**Tổ đem chấm không bao giờ nằm trong phần học. Nhưng ở phép thử giữ riêng từng tổ, "người anh em" của nó thì có, và nhóm nói rõ điều đó.**

- Mọi bước chuẩn hóa được tính lại trong từng lượt, chỉ từ các tổ dùng để học.
- Hai vạch nhắc của mỗi tổ được đặt từ ba tổ còn lại.
- S1 và S4 bị bắt chúa trong cùng một buổi chiều, S3 và S5 vào một ngày khác, vì tác giả tráo chúa giữa hai tổ ([câu 5](#5-dữ-liệu-gốc-có-lỗi-gì-không)). Giữ riêng S4 thì S1 vẫn ở phần học. Đó là lý do phải có phép thử thứ ba: giấu cả hai tổ cùng đợt, điểm còn **0,59**.
- Mỗi máy ghi cũng dùng cho hai tổ. Giấu cả hai tổ của một máy, điểm còn **0,69**.

*Tự kiểm:* cách chia ở [`src/beehive/protocols.py`](../src/beehive/protocols.py); học lại cả ba phép thử bằng `python scripts/check_training.py`.

### 3. Chỉ có bốn tổ thì kết luận được gì?

**Kết luận được rất ít, và báo cáo giữ đúng mức đó.** 1.184 giờ được chấm nghe thì nhiều, nhưng chỉ có 4 tổ và 2 ngày bắt chúa.

Nhóm kiểm bằng **phép dịch thời gian**: giữ nguyên điểm của máy, trượt nhật ký ong chúa của mỗi tổ dọc theo thời gian, rồi xem điểm thật có nổi hơn các lần trượt không. Bảng dưới là AUROC trong từng tổ, ở câu yếu hơn của tổ đó.

| Phép thử | S1 | S3 | S4 | S5 | p một phía | Đọc là |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Giữ riêng từng tổ | 0,72 | 0,72 | 0,86 | 0,86 | **0,017** | Khó giải thích bằng may rủi |
| Giữ riêng máy ghi | 0,59 | **0,33** | 0,80 | 0,82 | **1,00** | Chưa chắc: S3 xếp ngược |
| Giữ riêng cả đợt | 0,39 | 0,62 | 0,59 | 0,82 | **0,121** | May rủi vẫn giải thích được |

Hai điều cần nói thẳng:

- **p = 1,00 là số suy biến.** S3 thấp hơn mọi lần trượt nên p của riêng nó bằng 1, và cách gộp đã ghi trước biến cả phép thử thành 1. Nhóm không đổi cách gộp sau khi đã thấy. Vì vậy 0,69 ở máy ghi lạ chỉ được đọc là *chưa chắc*, dù khoảng 95% của nó nằm trên 0,50.
- **p = 0,017 cũng có giới hạn.** Một điểm giả chỉ tăng đều theo giờ cũng cho S3 p = 0,006. Riêng S1 và S4, nơi điểm giả kiểu đó không qua được, p là 0,06.

Vì vậy trang này không viết "phát hiện mất chúa", chỉ viết "nhắc kiểm tra".

*Tự kiểm:* bảng "Phép dịch thời gian" của `check_report.py`; [`round14_claims_placebo.csv`](../reports/tables/round14_claims_placebo.csv), luật ở đầu tệp [`round14_claims.py`](../scripts/experiments/round14_claims.py).

### 4. Khoảng 95% được tính thế nào, có lạc quan không?

**Lấy mẫu lại 1.000 lần theo từng ngày của từng tổ, vì các giờ trong một ngày giống nhau. Có, khoảng này vẫn lạc quan.** Nó giữ nguyên bốn tổ và hai máy ghi, nên không tính phần dao động khi gặp tổ khác. Hãy đọc nó như cận dưới của độ bất định.

Với cỡ dữ liệu này, chênh lệch dưới 0,03 giữa hai cách làm được coi là nhiễu. Một ví dụ: chỉ làm tròn các đặc trưng xuống 16 bit, một việc không liên quan gì tới ong, đã làm điểm ở máy ghi lạ đổi từ 0,691 thành 0,703.

*Tự kiểm:* `bootstrap_ci` trong [`evaluation.py`](../src/beehive/evaluation.py); [`round16_noise_column.csv`](../reports/tables/round16_noise_column.csv).

### 5. Dữ liệu gốc có lỗi gì không?

**Có hai lỗi, nhóm mới tìm ra ngày 26/12/2026: phút lặp và tiếng bật máy.**

**Cứ sáu phút thì có một phút là một đoạn 4,2 giây lặp lại.** Mỗi bản ghi theo giờ của bộ Smart Bee Colony Monitor dài khoảng 304 giây, được cắt thành các tệp 60 giây; 4,2 giây còn thừa bị lặp lại cho đủ tệp cuối. Tổng cộng 1.135 trong 7.100 phút.

| AUROC của điểm ngày | Tổ lạ | Máy ghi lạ | Đợt lạ | Trại mới |
| --- | ---: | ---: | ---: | ---: |
| Bản phát hành (học và chấm trên mọi phút) | 0,81 | 0,69 | 0,59 | 0,56 |
| Bản phát hành, chấm khi bỏ các phút lặp | 0,78 | 0,64 | 0,60 | – |
| Học lại khi bỏ các phút lặp | **0,90** | 0,73 | 0,56 | **0,57** |

- Lỗi làm mô hình *kém đi* trên bốn tổ, không làm nó đẹp lên. Con số 0,81 vẫn đúng với mô hình đang phát hành; chấm lại trên phần dữ liệu sạch, nó được 0,78.
- Bản học lại trông tốt hơn hẳn trên bốn tổ, nhưng ở trại mới thì y như cũ: hơn 0,001, khoảng −0,034 đến +0,033. Theo luật ghi trước khi chấm, phép đo này chưa cho biết được, nên **mô hình không đổi**.
- Nhóm không đưa 0,90 lên trang đầu, vì nó là lần thứ hai một con số đẹp trên bốn tổ không mang ra ngoài được (lần đầu ở [câu 15](#15-trong-bảng-có-mô-hình-điểm-cao-hơn-sao-không-dùng)).

**Bản ghi nào cũng mở đầu bằng 0,4 giây tiếng bật máy,** to hơn hẳn tiếng ong. Nó chỉ nằm ở đoạn đầu của phút đầu và không mách đáp án: bỏ nó ra, AUROC của phút đầu là 0,71, còn nguyên thì 0,70. Nhưng nó kéo điểm của phút đó xuống chừng 0,08 ([câu 26](#26-máy-ghi-bắt-đầu-muộn-vài-giây-thì-đèn-có-đổi-không)).

**Ngoài hai lỗi đó, cách làm thí nghiệm có bốn giới hạn**, theo [trang của bộ dữ liệu](https://www.kaggle.com/datasets/annajyang/beehive-sounds) và [lời kể của tác giả](https://www.beekeepingtodaypodcast.com/davidson-fellow-2023-scholarship-recipient-anna-yang-queen-assessment-s6-e33/):

| Điều cần biết | Vì sao quan trọng |
| --- | --- |
| Tổ bị mở mỗi ngày trong lúc chờ đàn nhận chúa; bảng dữ liệu không ghi giờ mở | Một phần tiếng "có vấn đề" có thể là tiếng đàn bị quấy rầy. Bốn tổ này không tách được hai thứ |
| "Chúa mới" là chúa của tổ kia: tác giả tráo chúa giữa hai tổ | Mỗi đợt có đúng hai tổ, và hai tổ đó không độc lập với nhau |
| "Đàn đã nhận chúa" do một giáo sư xem phim quay lồng chúa mà định, mỗi ngày một lần | Mốc này chỉ đúng tới khoảng một ngày; nó nặng bao nhiêu thì đo ở dưới |
| Hai máy ghi cùng một thiết kế (ESP32, micro INMP441, cảm biến BME280); không ghi máy nằm ở đâu trong thùng | "Máy ghi lạ" ở đây là chiếc khác cùng kiểu, không phải kiểu khác ([câu 10](#10-có-khi-nào-mô-hình-học-chiếc-micro)) |

**Giờ "đàn đã nhận chúa" sai một ngày thì 0,81 còn bao nhiêu?** Ba tổ có giờ đó. Nhóm dời nó đi, chấm lại các điểm đã công bố, rồi học lại từ đầu (vòng 26, luật lên GitHub trước: [`7b2151c`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/7b2151c)).

| Nếu đàn thật ra nhận chúa | Chấm lại | Học lại rồi chấm |
| --- | ---: | ---: |
| Sớm hơn sổ ghi 24 giờ | 0,81 | 0,81 |
| Muộn hơn 12 giờ | 0,79 | 0,76 |
| Muộn hơn 24 giờ | **0,76** | **0,63** |

- **Sớm hơn thì không đổi gì,** vì bộ dữ liệu bỏ trống từ 26 đến 51 giờ ngay trước giờ đó: không có bản ghi nào để đổi nhãn. Mỗi ngày chỉ xem một lần thì sổ dễ ghi muộn hơn thật, tức là rơi vào hướng này.
- **Muộn hơn thì tụt quá mức 0,03 mà luật cho phép,** nên nó nằm trong [phần giới hạn của README](../README.md#giới-hạn): con số 0,81 dựa vào việc người xem phim không ghi vội.
- **Có dấu hiệu là không vội.** Trong 24 giờ đầu sau giờ đó, S1 và S5 đã kêu như lúc khỏe: điểm trung bình −0,16 và −0,02, dưới vạch 0,12. S4 thì chưa: 0,18. Đây là lời của chính máy, nên chỉ là dấu hiệu.
- **Khoảng trống đó cũng làm bài dễ hơn:** không có bản ghi nào của lúc đàn đang ngả dần sang nhận chúa.

*Tự kiểm:* nguồn và cách đọc ở [mục 26 của ghi chú tài liệu](../reports/chung_cat/tai_lieu.md#26-bộ-smart-bee-colony-monitor-được-ghi-thế-nào); [`round18_repeated_minutes.csv`](../reports/tables/round18_repeated_minutes.csv), [`round18_repeated_minutes_urban.csv`](../reports/tables/round18_repeated_minutes_urban.csv); luật ở đầu tệp [`round18_repeated_minutes.py`](../scripts/experiments/round18_repeated_minutes.py), nằm trong một commit trước commit có kết quả. Dời giờ nhận chúa: `python scripts/experiments/round26_hour_of_acceptance.py` (khoảng mười phút, không cần âm thanh), [`round26_hour_of_acceptance.csv`](../reports/tables/round26_hour_of_acceptance.csv), [`round26_verdict.csv`](../reports/tables/round26_verdict.csv).

## Mô hình học cái gì

> **Mục tiêu:** hiểu vì sao tiếng ong đổi, rồi loại dần những thứ mô hình có thể học thay cho ong chúa: đáp án, mùa, micro, lịch.\
> **Điểm nhấn:** màu âm học mùa và micro, cảm biến học lịch. Độ dao động bớt được hai thứ đầu nhưng chưa hết hẳn.

### 6. Vì sao mất chúa lại làm tiếng ong đổi?

**Vì cả đàn đổi cách hoạt động, và điều này đã được một nhóm khác đo.** [Kanelis và cộng sự 2023](https://doi.org/10.3390/biology12111392) bắt chúa ra khỏi 5 đàn ở Thessaloniki, Hy Lạp, rồi ghi âm liên tục. Tiếng ong đổi ngay trong giờ đầu, mạnh dần trong 5 giờ rồi giữ nguyên; phần đổi rõ nhất nằm dưới khoảng 1.080 Hz.

| Bài đó thấy | Bốn tổ của nhóm |
| --- | --- |
| Đổi trong 1 đến 5 giờ | S4 được nhắc sau 4 giờ, S3 sau 18 giờ. S1 phải 48 giờ, chỉ 4 giờ trước khi chúa mới được thả vào |
| Đàn ồn hơn | Không lặp lại được: độ to chỉ đạt AUROC 0,505 ([vòng 9](../reports/chung_cat/nhat_ky_chung_cat.md)) |
| Trả chính chúa cũ về, 9–10 ngày sau tiếng ong mới như trước | Ở đây là chúa mới. S4 gần giống: mọi lần nhắc nhầm sau khi đàn nhận chúa đều nằm trong 6 ngày đầu. S1 thì không |

Ba điều cần biết khi dùng bài này làm chỗ dựa:

- Bài so bằng hình, không đưa độ chính xác hay phép kiểm thống kê, và cũng chỉ đo ở một trại.
- Chính bài đó dẫn một nhóm khác (Cejrowski) thấy điều ngược lại: 15 ngày sau khi thả chúa mới, tiếng ong vẫn chưa như cũ.
- Bắt chúa phải mở tổ, và bốn tổ của nhóm còn bị mở mỗi ngày trong lúc chờ đàn nhận chúa. Tiếng đàn bị quấy rầy vì vậy lẫn vào phần "có vấn đề" ([câu 5](#5-dữ-liệu-gốc-có-lỗi-gì-không)).

*Tự kiểm:* bài báo đọc được toàn văn trên [PubMed Central](https://pmc.ncbi.nlm.nih.gov/articles/PMC10669568/); thêm ở [mục 24 của ghi chú tài liệu](../reports/chung_cat/tai_lieu.md#24-tiếng-ong-khi-mất-chúa-và-khi-sắp-chia-đàn-kanelis-2023-ramsey-2020).

### 7. Máy báo vì nghe thấy gì, lý do đó đã thử chưa?

**Vì dải 300–600 Hz, và phép thử cho thấy lý do đó có thật: trả riêng dải này về như lúc tổ khỏe thì 97 trên 100 giờ đèn đỏ tắt.** Trả bất cứ dải nào khác về, nhiều nhất 31 giờ tắt.

Cách tìm lý do: chia 522 đặc trưng thành sáu dải tần và một nhóm đọc cả phổ, rồi hỏi chính mô hình phát hành mỗi nhóm góp bao nhiêu vào điểm (quy tắc Shapley, bảy phần cộng lại đúng bằng điểm). Không học thêm mô hình nào để giải thích. Mọi số dưới đây đến từ bản mô hình chưa từng nghe tổ đang xét.

| Phép thử | Kết quả |
| --- | --- |
| Dải nào góp nhiều nhất vào đèn đỏ | 300–600 Hz ở cả 160 giờ báo đúng, và ở 74 trong 77 giờ báo nhầm |
| Chỉ để dải này như đã nghe, trả mọi thứ khác về lúc khỏe | 91 trên 100 giờ vẫn đỏ |
| Bỏ đoạn 5 giây được tô sáng khỏi phút của nó | Điểm giảm 0,18; bỏ một đoạn bất kỳ, giảm 0,004 |
| Bỏ các phút lặp lại ([câu 5](#5-dữ-liệu-gốc-có-lỗi-gì-không)) rồi thử lại | Vẫn dải này: 94 trên 100 giờ tắt |

**Câu nói với người nuôi có đúng với số đo không?** Trang nói "tiếng rì thường kém đều, lúc to lúc nhỏ". Số đo ứng với câu đó là độ chênh giữa mười hai đoạn 5 giây của một phút, trong dải 300–600 Hz:

| Có vấn đề so với yên ổn, trong từng tổ | S1 | S3 | S4 | S5 |
| --- | ---: | ---: | ---: | ---: |
| AUROC từng phút | 0,64 | 0,63 | 0,71 | 0,66 |
| AUROC của trung bình 24 giờ | 0,84 | 0,89 | 0,86 | 0,86 |

Năm điều phải nói kèm:

- **Một chỗ không đủ để kết luận.** Lấy riêng những đoạn 5 giây đáng ngờ nhất, chỉ 44 trên 100 đoạn đúng là lúc có vấn đề, trong khi chọn bừa đã được 35. Nghe cả ngày mới được 68.
- **Lần nhầm cũng vì chính dải này.** Lý do cho biết máy dựa vào đâu, không chứng minh tổ đã mất chúa.
- **Dải này cũng đổi theo giờ trong ngày.** Một nghiên cứu năm 2025 đoán được giờ ghi chủ yếu từ hai dải quanh 100–150 Hz và 300–500 Hz ([mục 27 của ghi chú tài liệu](../reports/chung_cat/tai_lieu.md#27-micro-trong-tổ-máy-ngoài-vách-keo-ong-pin-và-thẻ-nhớ)). Vì vậy kết luận phải theo trung bình 24 giờ, để giờ nào cũng góp mặt như nhau.
- **Chưa có người chuyên môn nghe để gọi tên các tiếng này.** Trang không gọi chúng là "tiếng ong chúa" hay "tiếng ong thợ kêu".
- **Cả bốn tổ này nhóm đã xem rất nhiều lần.** Số trong bảng mô tả dữ liệu đang có, không phải lời hứa ở trại khác.

**Vậy một con số của dải này có thay được cả mô hình không?** Ở tổ lạ thì không. Ở máy ghi lạ thì hai bên ngang nhau. Nhóm thử ba lần, lần nào luật cũng lên GitHub trước ([câu 17](#17-luật-ghi-trước-có-kiểm-chứng-được-không)):

| AUROC của trung bình 24 giờ, một vạch cho mọi tổ | Tổ lạ | Máy ghi lạ | Đợt lạ | Montréal |
| --- | ---: | ---: | ---: | ---: |
| Mô hình phát hành, 522 số | 0,81 | 0,69 | 0,59 | 0,56 |
| Một con số, chọn *sau khi* nhìn cả bốn tổ | 0,86 | 0,86 | 0,86 | 0,50 |
| Một con số, chọn *không nhìn* tổ đem chấm | 0,67 | 0,69 | 0,66 | 0,50 |

- **Hàng giữa là cái bẫy.** Con số ấy là chính số đo của câu nói với người nuôi: mười hai đoạn của một phút chênh nhau bao nhiêu. Nó gần như không học gì mà hơn cả mô hình, nhưng nhóm chọn nó khi đã nghe hết bốn tổ. Nhìn trước thì cái gì cũng dễ đẹp: chọn một trong 24 cột *nhiễu ngẫu nhiên* trên bốn tổ này cũng được 0,71, một phần hai mươi số lần được từ 0,77 trở lên.
- **Hàng cuối bỏ phần nhìn đi.** Mỗi tổ được chấm bằng con số chọn trên các tổ còn lại, trong 24 con số: sáu dải tần, bốn cách đo. Ở tổ lạ nó kém mô hình 0,14 (khoảng 95%: 0,02 đến 0,27). Mô hình cũng được chọn giữa 24 cấu hình; tính cả bước chọn đó thì nó được 0,77 ([câu 16](#16-thử-nhiều-lần-thì-có-phải-chỉ-công-bố-lần-đẹp-nhất)), vẫn hơn. Vậy riêng việc nhìn trước đã thổi điểm của con số đơn giản lên 0,19.
- **Chỗ mô hình chưa hơn.** Gặp máy ghi lạ hay đợt thay chúa lạ, 522 số không hơn một số chọn mù. Ở Montréal không cách nào hơn đoán mò.

Trại đầu tiên có ngày mất chúa ghi rõ sẽ được chấm bằng cả hai cách, và nếu con số đơn giản không kém thì nhóm dùng nó ([câu 31](#31-điều-gì-sẽ-làm-nhóm-đổi-kết-luận)).

*Tự kiểm:* `python scripts/10_why.py` (khoảng hai phút, không cần âm thanh); [`why.json`](../reports/why.json), [`why_bands.csv`](../reports/tables/why_bands.csv); mã ở [`explain.py`](../src/beehive/explain.py). Một con số so với mô hình: `python scripts/experiments/round29_number_chosen_blind.py` (dưới một phút, không cần âm thanh), [`round29_number_chosen_blind.csv`](../reports/tables/round29_number_chosen_blind.csv), [`round28_known_number.csv`](../reports/tables/round28_known_number.csv), [`round29_noise.csv`](../reports/tables/round29_noise.csv).

### 8. Lấy mốc của chính tổ đem chấm, có phải là nhìn trước đáp án không?

**Có dùng một thông tin, và đó là thông tin người nuôi thật sự có: lúc lắp máy, tổ đang ổn.** Mốc là trung bình 12 giờ đầu, trước khi bắt chúa. Các giờ làm mốc không được tính vào điểm. Sau đó máy không biết gì về trạng thái của tổ.

- Tổ S5 mất chúa sớm nên mốc chỉ có 2 giờ.
- Trung bình 24 giờ chỉ nhìn về quá khứ, không dùng giờ sau.
- Trong lúc đánh giá, cửa sổ 24 giờ có chứa vài giờ làm mốc; trong sổ trên trang web thì không. Tính đúng như sổ, điểm trên tổ lạ là 0,805 thay vì 0,811, làm tròn đều là 0,81. Hai phép thử kia gần như không đổi: 0,692 thay vì 0,691 và 0,595 thay vì 0,594.
- Nếu người nuôi lấy mốc lúc tổ *đã* mất chúa thì sổ sẽ sai. Trang web nhắc điều này ngay ở ô đánh dấu mốc.

*Tự kiểm:* các dòng "tính đúng như sổ" của `check_report.py`; `baseline_mask` và `add_scores` trong [`experiment.py`](../src/beehive/experiment.py).

### 9. Có khi nào mô hình học mùa chứ không học ong chúa?

**Có một phần, và nhóm đo được phần đó.** Nhãn "có chúa" gồm hai giai đoạn: chúa cũ đầu mùa và chúa mới cuối mùa. Mô hình chỉ cần phân biệt đầu mùa với cuối mùa là đã trông có vẻ giỏi.

| Mô hình, trên tổ chưa nghe | Mất chúa so với đầu mùa | Mất chúa so với cuối mùa | Đầu mùa so với cuối mùa, đều ổn (lý tưởng 0,50) |
| --- | ---: | ---: | ---: |
| Mô hình phát hành | 0,78 | 0,82 | **0,64** |
| LightGBM trên màu âm | 0,42 | 0,93 | **0,97** |

![Hai câu hỏi và phép kiểm mùa cho cả 16 mô hình](../reports/figures/season.png)

Mô hình thứ hai đạt 0,84 khi chấm gộp nhưng thật ra chỉ nghe ra mùa. Nhóm chọn mô hình theo câu trả lời *yếu hơn* trong hai câu để tránh bẫy này. Mô hình phát hành vẫn còn 0,64 ở cột cuối, nên phần học mùa chưa hết hẳn.

*Tự kiểm:* [`season_check.csv`](../reports/tables/season_check.csv) có đủ ba cột cho cả 15 mô hình.

### 10. Có khi nào mô hình học chiếc micro?

**Có, nếu dùng màu âm, nên mô hình phát hành không dùng.** Khi đổi máy ghi, năm mô hình học từ màu âm đều xếp *ngược chiều* trong từng tổ (AUROC 0,36 đến 0,44). Đặc trưng dao động giữ được chiều đúng (0,54 đến 0,58 khi chấm từng bản ghi).

Dao động không miễn nhiễm hẳn:

- Cho tiếng ong đi qua một máy ghi giả lập, mỗi đặc trưng lệch trung vị 0,36 độ lệch chuẩn.
- Gặp máy ghi lạ, điểm tụt từ 0,81 xuống 0,69, và tổ S3 xếp ngược chiều (0,33, xem [câu 3](#3-chỉ-có-bốn-tổ-thì-kết-luận-được-gì)).
- Ở phép thử này, trừ mốc của tổ không giúp: 0,64 xuống 0,59. Chỉ việc gộp cả ngày mới kéo lên 0,69.

**Phép thử này còn nhẹ hơn tên gọi của nó.** Hai máy ghi của bộ dữ liệu cùng một thiết kế, nên đây là đổi sang một chiếc khác cùng kiểu. Kiểu máy khác thật sự mới chỉ gặp ở Montréal, cùng lúc với trại khác: 0,56 ([câu 13](#13-đem-sang-trại-khác-thì-sao)). Trước ngày 26/12/2026 nhóm viết "loại máy ghi lạ", tức là nói quá; nay đã sửa.

![Đổi máy ghi: màu âm xếp ngược chiều, độ dao động thì không](../reports/figures/recorder.png)

*Tự kiểm:* [`ml_zoo_acoustic.csv`](../reports/tables/ml_zoo_acoustic.csv) và [`ml_zoo_motion.csv`](../reports/tables/ml_zoo_motion.csv), các dòng `device`; ba con số cuối ở [`final.json`](../reports/final.json).

### 11. Vì sao bỏ nhiệt độ và độ ẩm?

**Vì chúng học thuộc lịch thí nghiệm.** Chia ngẫu nhiên, cảm biến đạt AUROC 1,00. Sang tổ lạ còn 0,46, sang tổ và đợt lạ còn 0,38, tệ hơn đoán mò. Ngày nào nóng, ngày nào mất chúa đều do lịch quyết định, nên mô hình nhớ ngày chứ không nhớ ong. Ứng dụng chỉ hiện số đo cạnh kết luận để người nuôi đối chiếu.

![Cảm biến học thuộc lịch](../reports/figures/environment.png)

Ghép cảm biến vào âm thanh cũng không giúp: trên tổ lạ được 0,51, còn chỉ âm thanh được 0,52 (cùng một mô hình LightGBM, chấm từng bản ghi, chưa trừ mốc). Có một con số trông khá hơn, 0,65 ở máy ghi lạ. Nhưng ở phép thử đó, tổ bị bắt chúa cùng ngày vẫn nằm trong phần học, nên lịch vẫn lọt vào.

*Tự kiểm:* [`env_ablation.csv`](../reports/tables/env_ablation.csv) có đủ sáu cách chia.

### 12. Vì sao không dùng học sâu?

**Đã thử cả hai kiểu, và chưa kiểu nào đứng vững ngoài bốn tổ.**

- *Học từ đầu* (EfficientNet-B0 trên phổ âm): 0,45 trên tổ lạ khi chấm từng bản ghi, 0,37 sau khi trừ mốc và gộp ngày. Bốn tổ quá ít: mạng học nhanh nhất là "đây là tổ nào".
- *Biểu diễn học sẵn* (CNN14, đã nghe hai triệu đoạn âm thanh): tùy bộ phân loại đặt lên trên, đạt 0,63 đến 0,84 trên tổ lạ. Bản tốt nhất rơi về 0,47 ở trại mới, xem [câu 15](#15-trong-bảng-có-mô-hình-điểm-cao-hơn-sao-không-dùng).

*Tự kiểm:* [`deep.csv`](../reports/tables/deep.csv), [`season_check.csv`](../reports/tables/season_check.csv).

## So với bên ngoài

> **Mục tiêu:** đặt kết quả cạnh trại khác và cạnh các bài đã công bố, cùng cách chấm.\
> **Điểm nhấn:** ở nơi mô hình chưa từng nghe, chấm cùng kiểu: bài lớn nhất 0,63, Nghe Tổ 0,50.

### 13. Đem sang trại khác thì sao?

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

### 14. Nhiều bài báo đạt 95–99%, sao ở đây chỉ 0,81?

**Vì cách chia dữ liệu, không phải vì mô hình.** Cũng dữ liệu này, chia ngẫu nhiên thì mô hình của nhóm đạt 0,92, còn LightGBM trên toàn bộ đặc trưng đạt 1,00. Khi đó phút kế bên của cùng bản ghi nằm trong phần học.

![Cách chia dữ liệu quyết định điểm số](../reports/figures/ladder.png)

Muốn so công bằng phải cùng cách chia và cùng đơn vị chấm. Bài lớn nhất về chủ đề này (3.285 tổ, 47 trại) đạt **0,63** ở trại chưa nghe, chấm từng đoạn 15 giây. Con số cùng kiểu của Nghe Tổ, từng bản ghi một phút không có mốc ở trại mới, là **0,50**, tức là đoán mò. Con số 0,81 có thêm mốc riêng và gộp cả ngày nên không được đặt cạnh số của các bài.

![Ở trại lạ, bài tốt nhất tìm được đạt 0,63; Nghe Tổ đạt 0,50](../reports/figures/published.png)

*Tự kiểm:* [bảng so sánh với 13 nguồn](../reports/chung_cat/moc_cong_bo.md); [`published_auroc.csv`](../reports/tables/published_auroc.csv) ghi rõ từng số đọc ở đâu.

## Có chọn số đẹp không

> **Mục tiêu:** cho thấy con số công bố không phải con số may mắn nhất.\
> **Điểm nhấn:** có mô hình điểm cao hơn trên bốn tổ. Nó rơi về 0,47 ở trại mới.

### 15. Trong bảng có mô hình điểm cao hơn. Sao không dùng?

**Vì đã đem nó ra trại mới, và lợi thế đó biến mất.** Biểu diễn CNN14 với rừng ngẫu nhiên hơn mô hình phát hành ở cả ba phép thử trên bốn tổ, rồi xuống dưới mức đoán mò ở Montréal.

| Phép thử | CNN14 + rừng ngẫu nhiên | Mô hình phát hành |
| --- | ---: | ---: |
| Tổ lạ | **0,84** | 0,81 |
| Máy ghi lạ | **0,77** | 0,69 |
| Đợt thay chúa lạ | **0,80** | 0,59 |
| **Trại mới ở Montréal** | 0,47 | **0,56** |

![Mô hình đẹp nhất qua ba phép thử trên bốn tổ rơi về 0,47 ở trại mới](../reports/figures/models.png)

Nhóm chỉ tìm ra nó ngày 25/12/2026, khi chấm lại cả 15 mô hình bằng thước đo của sản phẩm; trước đó nó bị loại vì chỉ được chấm từng bản ghi. Vì nó được tìm thấy *sau khi* nhìn số, nhóm viết luật rồi chấm nó ở trại mới đúng một lần. Ở đó nó kém 0,10 (khoảng −0,25 đến +0,02), nên cũng chưa thể nói nó tệ hơn hẳn. Điều nói được là: thứ hạng trên bốn tổ này không cho biết mô hình nào tốt hơn ở nơi khác.

*Tự kiểm:* bảng cuối của `check_report.py`; [`season_check.csv`](../reports/tables/season_check.csv); [`round17_shelf_candidate.py`](../scripts/experiments/round17_shelf_candidate.py) có luật ở đầu tệp, chạy lại được không cần âm thanh.

### 16. Thử nhiều lần thì có phải chỉ công bố lần đẹp nhất?

**Không. Mô hình phát hành được chọn ở lần thử 11, chưa đổi từ đó, và 53 lần thử đều được công bố.**

- Nhóm so 24 cấu hình, chọn bằng kiểm định lồng nhau: tổ đem chấm không tham gia bước chọn. Tính cả bước chọn, điểm là **0,77**, thấp hơn 0,81. Con số 0,77 mới là giá trị của *cả quy trình*.
- Vòng tìm kiếm rộng hơn, 41 cấu hình, đạt 0,84 chung nhưng câu mất chúa tụt còn 0,71, nên bị loại.
- Mọi lần thử, kể cả lần thua, đều có một dòng trong [nhật ký](../reports/nhat_ky_huan_luyen.md).

*Tự kiểm:* [`ml_nested.csv`](../reports/tables/ml_nested.csv) và [`ml_nested_round2.csv`](../reports/tables/ml_nested_round2.csv), cột `monitor_all`.

### 17. "Luật ghi trước" có kiểm chứng được không?

**Với vòng 15, vòng 19 và mọi vòng từ 21 trở đi thì có, theo đồng hồ của GitHub. Với các vòng khác thì không.** Giờ của commit do máy người viết ghi, ai cũng đặt lại được. Nhưng mỗi lần có bản mới, GitHub tự chạy kiểm thử và ghi lại lúc nhận, và giờ đó thì nhóm không sửa được.

| Vòng | Hỏi gì | Luật lên GitHub, giờ Việt Nam | GitHub ghi lúc nhận |
| --- | --- | --- | --- |
| 15 | Đem sang trại khác ([câu 13](#13-đem-sang-trại-khác-thì-sao)) | 14/12, 21:46, [`a628215`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/a628215) | [14:46 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/49313019790) |
| 19 | Tệp nén ([câu 25](#25-máy-ghi-lưu-tệp-nén-mp3-m4a-thì-đèn-còn-đúng-không)) | 26/12, 17:38, [`2c6aa5a`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/2c6aa5a) | [10:38 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/51935847187) |
| 21 | Bắt đầu ghi muộn vài giây ([câu 26](#26-máy-ghi-bắt-đầu-muộn-vài-giây-thì-đèn-có-đổi-không)) | 26/12, 20:49, [`0df8459`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/0df8459) | [13:49 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/51956730874) |
| 22, 23 | Mưa gió ([câu 27](#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không)); lấy lại tiếng lúc khỏe ([câu 28](#28-mở-tổ-thấy-khỏe-có-nên-lấy-tiếng-mới-làm-chuẩn-không)) | 26/12, 22:29, [`3fe7259`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/3fe7259) | [15:29 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/51968353457) |
| 24 | Biết trước giờ mưa ([câu 27](#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không)) | 26/12, 23:37, [`e884fda`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/e884fda) | [16:37 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/51976433640) |
| 25 | Tự chỉnh âm lượng ([câu 29](#29-máy-ghi-tự-chỉnh-âm-lượng-thì-đèn-có-còn-đúng-không)) | 27/12, 00:28, [`858f977`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/858f977) | [17:28 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/51982636558) |
| 26 | Giờ nhận chúa ([câu 5](#5-dữ-liệu-gốc-có-lỗi-gì-không)) | 27/12, 01:00, [`7b2151c`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/7b2151c) | [18:00 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/51986533103) |
| 27 | Một con số có đủ không ([câu 7](#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa)) | 27/12, 01:17, [`51c0f23`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/51c0f23) | [18:17 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/51988616784) |
| 28 | Con số mạnh nhất đã có sẵn ([câu 7](#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa)) | 27/12, 01:25, [`50b78b1`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/50b78b1) | [18:25 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/51989569724) |
| 29 | Con số chọn mà không nhìn ([câu 7](#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa)) | 27/12, 01:28, [`ca24c50`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/ca24c50) | [18:28 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/51989906417) |
| 30 | Đàn bỏ đi thì có biết không ([câu 33](#33-đàn-bỏ-đi-hay-chết-thì-máy-có-biết-không)) | 27/12, 12:04, [`222bf10`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/222bf10) | [05:04 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/52060396001) |
| 31 | Tiếng cao như ong nội ([câu 34](#34-nuôi-ong-nội-thì-dùng-được-không)) | 27/12, 12:50, [`38cda9d`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/38cda9d) | [05:50 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/52065026464) |
| 32 | Một máy ghi chia cho mấy tổ ([câu 30](#30-gắn-máy-cho-mọi-tổ-thì-có-đáng-tiền-không)) | 27/12, 13:34, [`a7e629d`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/a7e629d) | [06:34 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/52069558238) |
| 33 | Lưới micro bị keo bịt ([câu 37](#37-ong-trét-keo-bịt-micro-thì-đèn-có-còn-đúng-không)) | 27/12, 13:43, [`d8e67df`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/d8e67df) | [06:43 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/52070522414) |
| 34 | Máy nổ, đường xe, loa ([câu 38](#38-trại-cạnh-đường-cạnh-máy-nổ-nhà-có-loa-thì-đèn-có-còn-đúng-không)) | 27/12, 14:50, [`c12bae2`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/c12bae2) | [07:50 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/52077418168) |
| 35 | Lẫn giờ ồn vào tiếng khỏe; trung vị ([câu 39](#39-mốc-là-trung-bình-của-mười-hai-giờ-sao-không-lấy-trung-vị-cho-bền)) | 27/12, 15:32, [`ac4ffe8`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/ac4ffe8) | [08:32 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/52081914808) |
| 36 | Lấy mốc vào lúc khác ([câu 40](#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không)) | 27/12, 15:43, [`be839bc`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/be839bc) | [08:43 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/52083105103) |
| 37 | Đèn nào chắc, đèn nào không ([câu 40](#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không)) | 27/12, 16:10, [`bee1117`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/bee1117) | [09:10 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/52086097291) |
| 38 | Đổi micro, micro loại khác ([câu 42](#42-đổi-micro-hay-mua-micro-loại-khác-thì-đèn-có-còn-đúng-không)) | 27/12, 19:57, [`3050c9a`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/3050c9a) | [12:57 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/52111903671) |

Kết quả của mỗi vòng lên sau luật, trong cùng ngày hay cùng đêm. Riêng vòng 15: phần bổ sung phạm vi dữ liệu lên lúc 22:03 ([`4711ecf`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/4711ecf), [15:03 UTC](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/runs/49316556931)) và không đổi luật; điểm tính xong lúc 22:07, giờ này chỉ có trong máy của nhóm; kết quả lên kho ngày 25/12.

Dấu vết này chứng minh luật có trước lúc *công bố*. Nó không chứng minh nhóm chưa nhìn số ở nhà; muốn chắc tới mức đó thì phải đăng ký trước với một bên thứ ba.

Các vòng 6 đến 14 và vòng 17 cũng ghi luật ở đầu tệp, nhưng luật và kết quả nằm trong cùng một lần đẩy lên. Người ngoài không có cách nào kiểm thứ tự, nên hãy đọc chúng như lời kể của nhóm. Vòng 18 khá hơn một nửa: luật nằm trong một commit riêng, trước commit có kết quả, nhưng cả hai lên GitHub cùng lúc. Cách đáng tin nhất vẫn là đẩy luật lên trước, như các vòng trong bảng.

Một lần nhóm bỏ một câu trong luật của chính mình. Vòng 27 viết "không thử con số thứ tư"; vòng 28 thử, vì con số mạnh nhất nhóm đã có sẵn bị bỏ sót, và nó chỉ có thể làm mô hình kém đi. Kết luận của vòng 27 giữ nguyên.

*Tự kiểm:* mở các commit trong bảng, rồi so với luật ở đầu tệp cùng số trong [`scripts/experiments`](../scripts/experiments/) bây giờ.

### 18. Hình cho thấy mốc 3 giờ tốt hơn 12 giờ, sao không đổi?

**Vì đổi theo hình là chọn theo may rủi.** Mốc 3 giờ đạt 0,83, mốc 12 giờ đạt 0,81, chênh dưới 0,03. Với bốn tổ, thử đủ nhiều cách thì thế nào cũng có một cách trông tốt hơn. Mốc 12 giờ được định từ đầu để phủ gần trọn một nửa ngày đêm. Lấy ba giờ khỏe *khác* ba giờ đầu thì ở giữa chỉ còn 0,72: 0,83 là một lần may ([câu 40](#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không)).

![Có mốc hơn hẳn không có mốc; mốc dài hơn không tốt hơn](../reports/figures/mark_sweep.png)

Cũng vì lý do đó, 8 bản ghi mỗi ngày (0,76) trông tốt hơn 12 bản (0,71) không có nghĩa là nên ghi ít đi. Ghi ít thì kết quả tùy vào giờ ghi: [hình theo số bản ghi mỗi ngày](../reports/figures/per_day.png) vẽ cả khoảng từ tệ nhất tới tốt nhất.

*Tự kiểm:* [`final_sweep.csv`](../reports/tables/final_sweep.csv), [`final_sampling.csv`](../reports/tables/final_sampling.csv).

## Dùng được không

> **Mục tiêu:** biết trước khi dùng thật thì điều gì sẽ xảy ra.\
> **Điểm nhấn:** coi lời nhắc là thứ tự ưu tiên khi đi kiểm tra, không phải kết luận về từng tổ.

### 19. Thực tế sẽ nhắc nhầm bao nhiêu?

**Trên bốn tổ: mức theo dõi nhầm 19% số giờ yên ổn, mức báo động nhầm 11%. Con số này rất khác nhau giữa các tổ.** S3 bị nhắc nhầm 46% số giờ trước khi mất chúa; S1 chỉ 7%. Nhầm nhiều hơn vào buổi tối (27%) và khi trong tổ 25–32 °C (29%).

Tính theo số lần thì dễ hình dung hơn: S1 và S4, hai tổ có hơn 300 giờ yên ổn, mỗi tổ bị nhắc nhầm khoảng **1,5 đợt một tuần**. S3 và S5 có quá ít giờ yên ổn (54 và 25) để tính theo tuần.

**Ngoài đời chắc còn nhầm nhiều hơn một chút.** Các số trên tính cả những phút lặp có sẵn trong dữ liệu gốc ([câu 5](#5-dữ-liệu-gốc-có-lỗi-gì-không)), thứ mà máy ghi thật không tạo ra. Bỏ chúng đi, vẫn hai vạch phát hành, thì trong 100 giờ yên ổn đèn vàng hoặc đỏ sáng nhầm 25 giờ thay vì 20, riêng đèn đỏ 13 thay vì 10 ([câu 24](#24-mỗi-giờ-ghi-bao-lâu-thì-đủ)).

![Trong 100 giờ có vấn đề và 100 giờ yên ổn, máy nhắc bao nhiêu](../reports/figures/per_hundred.png)

![Nhắc nhầm và bắt đúng theo điều kiện lúc ghi](../reports/figures/weather.png)

**Đèn đỏ đúng bao nhiêu lần?** Ở bốn tổ này, 68 trên 100 giờ đèn đỏ là đúng. Nhưng chúa bị bắt ra để thử, nên 35% số giờ có vấn đề, nhiều hơn hẳn một trại bình thường. Giữ nguyên tỉ lệ bắt được và nhắc nhầm, chỉ đổi mức hay gặp:

| Số giờ có vấn đề trong 100 giờ của trại | 35 (dữ liệu này) | 20 | 10 | 5 |
| --- | ---: | ---: | ---: | ---: |
| Trong 100 giờ đèn đỏ, số giờ đúng | 68 | 49 | 30 | 17 |

Vì vậy tin nhắn viết "nghi" và "máy có thể nhầm", và trang có nút ghi lại điều người nuôi thấy khi mở tổ. Người có 20 tổ nên coi lời nhắc là thứ tự ưu tiên khi đi kiểm tra, không phải kết luận về từng tổ. Muốn biết đèn có ích ở trại của mình không thì phải mở cả tổ đèn xanh bốc thăm: [cách thử, với luật chấm viết trước](thu_o_trai.md).

*Tự kiểm:* [`final_replay.csv`](../reports/tables/final_replay.csv); số đợt mỗi tuần ở [`round14_claims_events.csv`](../reports/tables/round14_claims_events.csv); hàng cuối của bảng trên là `right_if_trouble_is` trong [`why.json`](../reports/why.json).

### 20. Phần dạy mở tổ lấy ở đâu, đã ai kiểm chưa?

**Từ 17 trang tài liệu của 13 nơi (trường đại học, khuyến nông, thú y, tạp chí nuôi ong), ghi nguồn ngay dưới từng động tác và từng phiếu việc. Chưa có người nuôi hay cán bộ thú y nào xem lại giúp nhóm.** Phần này là kiến thức nuôi ong sẵn có, không phải kết quả của dự án: mô hình chỉ nghe ra chuyện ong chúa.

| Người có nghề sẽ hỏi | Trang trả lời thế nào |
| --- | --- |
| Đàn tự nuôi chúa, sao hẹn đúng 28 ngày? | Một nguồn cho 21–29 ngày, một nguồn cho 25–35. Trang lấy 28, và dặn chờ thêm một tuần nếu chưa thấy trứng |
| Kéo thành sợi thì đã chắc là thối ấu trùng châu Mỹ chưa? | Chưa. Trang viết "nghi loại nặng", rồi bảo chụp ảnh, gọi thú y trước khi dùng thuốc hay bỏ cầu |
| Mức 3 con ve trên 100 có dùng cho ong nội được không? | Chưa biết. Đó là mức của Hoa Kỳ cho ong ngoại, phiếu ghi rõ điều này và không nói tới tên thuốc |
| Tôi nuôi thùng một tầng có ván ngăn thì sao? | Động tác 4 và phiếu nhập đàn có cách làm riêng, theo tài liệu của Lạng Sơn |
| Mở theo đèn đỏ mà vẫn thấy trứng? | Phiếu nói thẳng là máy báo nhầm, và sổ đếm lần đó là một lần nhầm |
| Hai bàn tay trong hình 3D cầm như vậy có đúng không? | Tài liệu bảo cầm hai đầu thanh trên, nhấc thẳng, dựng đứng rồi mới xoay: hình làm đúng như thế. Ngón nào ở đâu là nhóm tự đặt theo cách cầm thường thấy, chưa có người nuôi nào xem lại |
| Hình trứng, mũ chúa, ve, nắp lõm là ảnh thật à? | Không. Vẽ bằng máy theo lời tả của tài liệu, và trang ghi rõ như vậy. Muốn xem ảnh thật thì bấm nguồn ở cuối mỗi phiếu |

*Tự kiểm:* con số nào lấy từ nguồn nào, đọc tới đâu, chỗ nào nhóm tự đặt: [mục 25 của phần tài liệu](../reports/chung_cat/tai_lieu.md#25-mở-tổ-nhìn-gì-tài-liệu-cho-người-nuôi-và-thú-y). Trang và [bản đọc trên giấy](huong_dan_nguoi_nuoi.md#6-mở-tổ-tám-động-tác) phải khớp từng câu, [`test_page.py`](../tests/test_page.py) giữ điều đó.

### 21. Bước nhận ra "không có tiếng ong" tốt tới đâu?

**Kém. AUROC khoảng 0,68, và chỉ loại được 19% số đoạn không có ong.** Bù lại, nó giữ được 94% số đoạn có ong. Bước này học từ hai tổ NU-Hive vì bốn tổ chính không có đoạn nào vắng ong. Ở trại mới nó còn coi 66% bản ghi tháng 6 của tổ 3693 là vắng ong. Hãy nghe lại bản ghi khi kết luận trông lạ.

Chuyện đàn bỏ đi vì vậy không dựa vào bước này, mà dựa vào độ to của tiếng ong ([câu 33](#33-đàn-bỏ-đi-hay-chết-thì-máy-có-biết-không)).

*Tự kiểm:* [`ml_bee.csv`](../reports/tables/ml_bee.csv).

### 22. Trang web và bản Python có cho cùng kết quả?

**Có. Trên 40 bản ghi thử, hai bên cho cùng kết luận và cùng nhãn từng đoạn 5 giây; điểm lệch nhau nhiều nhất 0,007.** Toàn bộ phần lệch đến từ một cột đặc trưng chỉ chứa nhiễu làm tròn (`spread:mfcc_mean_0`). Bỏ hẳn cột đó rồi học lại, điểm đổi tối đa 0,01, nằm trong mức nhiễu.

- **Trạm và máy chủ đọc đúng tệp mô hình của trang,** chỉ bằng numpy, không cần thư viện đã dùng lúc học. Trên 36 bản ghi, kết luận và nhãn từng đoạn giống hệt bản đầy đủ; điểm lệch nhiều nhất 0,015, cũng do cột nhiễu kia ([`test_light.py`](../tests/test_light.py)).
- **Cùng một cuốn sổ thì trang và trạm sáng cùng một đèn.** Thử 960 tổ dựng ngẫu nhiên, đủ kiểu thiếu tiếng khỏe, đứt quãng, sai giờ, im tiếng: cùng kết luận, cùng điểm, cùng số bản được tính ở cả 960 ([`test_in_browser.py`](../tests/test_in_browser.py)).
- **Trang và trạm cũng đọc một thẻ nhớ giống nhau.** Cùng một thẻ 122 tệp, có tệp dài hai giờ và tệp ghi theo giờ quốc tế, hai bên ra cùng tổ, cùng giờ cho cả 114 bản ghi chung; điểm lệch nhiều nhất 0,01.
- **Đưa chính bản ghi mẫu của trang vào lại thì số khác, vì hai lẽ.** Trang chấm bản mẫu bằng bản mô hình *chưa từng nghe tổ đó*, còn tệp của bạn thì bằng bản phát hành, đã học cả bốn tổ. Và tệp mẫu là bản OGG nén cho nhẹ: cùng một mô hình, điểm lệch 0,09 (trung vị của 29 bản), nhiều nhất 0,45 ([câu 25](#25-máy-ghi-lưu-tệp-nén-mp3-m4a-thì-đèn-còn-đúng-không)).

*Tự kiểm:* [`tests/test_browser_engine.py`](../tests/test_browser_engine.py), [`tests/test_farm.py`](../tests/test_farm.py), [`round16_noise_column.csv`](../reports/tables/round16_noise_column.csv); số cuối ở đầu tệp [`round19_compressed_files.py`](../scripts/experiments/round19_compressed_files.py).

### 23. Người khác chạy lại có ra đúng số không?

**Có.** Ngày 25/12/2026, nhóm huấn luyện lại từ cùng bộ đặc trưng trên một máy khác hệ điều hành (kết quả gốc làm trên Windows, chạy lại trên Linux). Bảy cách chia và bảng theo số tổ học đều khớp từng ô đã công bố.

| Muốn kiểm | Lệnh | Cần gì |
| --- | --- | --- |
| Từ điểm từng giờ ra các con số | `python scripts/check_report.py` | Chỉ Python |
| Từ đặc trưng ra điểm từng giờ | `python scripts/check_training.py` | `requirements.txt`, khoảng 3 phút |
| Từ âm thanh ra đặc trưng | [các bước 01 và 02](quan_ly_van_hanh.md#6-chạy-lại-từ-đầu) | tải 20,7 GB âm thanh |

Bước cuối cùng nhóm mới chạy trên máy gốc, chưa chạy lại trên máy khác.

*Tự kiểm:* hai lệnh đầu trong bảng cũng tự chạy trên GitHub sau mỗi lần đẩy lên: [kết quả các lần chạy](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/workflows/tests.yml).

### 24. Mỗi giờ ghi bao lâu thì đủ?

**Năm phút, ít nhất hai. Và ghi đủ mọi giờ quan trọng hơn ghi lâu.** Con số 0,81 đo trên bản ghi dài khoảng năm phút mỗi giờ. Hướng dẫn của nhóm từng viết "mỗi giờ một phút", một lời khuyên chưa hề được đo; nhóm chỉ nhận ra khi phép thử tệp nén ở câu sau dùng mỗi giờ một phút và ra 0,70.

Bảng dưới bốc ngẫu nhiên một số phút trong mỗi bản ghi, bỏ các phút lặp, mỗi kiểu 200 lần, rồi chấm như sản phẩm trên tổ lạ với hai vạch phát hành:

| Mỗi giờ nghe | AUROC (chín phần mười số lần bốc) | Vàng hoặc đỏ trong 100 giờ có vấn đề | Nhầm vàng hoặc đỏ trong 100 giờ yên ổn | Riêng đỏ nhầm |
| --- | --- | ---: | ---: | ---: |
| 1 phút | 0,74 (0,63–0,83) | 65 | 32 | 18 |
| 2 phút | 0,76 (0,68–0,83) | 66 | 29 | 15 |
| 3 phút | 0,77 (0,73–0,81) | 66 | 27 | 13 |
| 5 phút | 0,78 | 63 | 25 | 13 |
| Như bộ dữ liệu, kể cả phút lặp | 0,81 | 66 | 20 | 10 |

- **Bớt giờ hại hơn bớt phút.** Vẫn 5 phút mỗi bản nhưng chỉ 12 bản một ngày thì còn 0,70, 8 bản thì 0,73.
- **Ghi nhiều phút hơn không bắt được nhiều hơn, mà bớt nhầm đi:** giờ có vấn đề lúc nào cũng bắt được chừng 65, còn giờ nhầm giảm từ 32 xuống 25.
- **Ghi một phút thì kết quả tùy phút đó là phút nào:** khoảng trong ngoặc rộng gấp đôi so với ghi ba phút.
- **Chuyện này không giải thích được 0,56 ở Montréal.** Ở đó nhóm nghe hai phút mỗi giờ, và theo bảng trên thì việc ấy chỉ lấy đi khoảng 0,02.

Phép đo này được viết sau khi đã thấy vài con số đầu, nên nó chỉ sửa lời khuyên, không đổi mô hình hay hai vạch. Tệp dài nhiều giờ nay cũng được nghe năm phút của mỗi giờ thay vì một.

*Tự kiểm:* [`round20_minutes_per_hour.csv`](../reports/tables/round20_minutes_per_hour.csv); [`round20_minutes_per_hour.py`](../scripts/experiments/round20_minutes_per_hour.py) chạy lại được trong nửa phút, không cần âm thanh.

### 25. Máy ghi lưu tệp nén (MP3, M4A) thì đèn còn đúng không?

**Từ 128 kbit/s thì như WAV. Nén mạnh hơn thì đèn có thể đổi màu vì tệp chứ không vì tổ.** Mọi con số của dự án đo trên tiếng không nén, nên nhóm đo riêng chuyện này. Luật đọc kết quả lên GitHub trước khi có con số nào: commit [`2c6aa5a`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/2c6aa5a), đẩy lên lúc 17:38 ngày 26/12/2026.

Phút đầu của 1.222 bản ghi được lưu ra từng loại tệp rồi đọc lại. *Đổi đèn* là số giờ, trong 100 giờ, đèn khác với khi không nén.

| Loại tệp | Nén từ đầu: AUROC | đổi đèn | Đổi giữa chừng: AUROC | đổi đèn | Đọc là |
| --- | ---: | ---: | ---: | ---: | --- |
| WAV 44,1 kHz (đối chứng) | −0,006 | 2 | −0,001 | 5 | Như không nén |
| M4A 128 kbit/s | −0,005 | 2 | −0,006 | 5 | Như không nén |
| MP3 128 kbit/s | −0,002 | 2 | −0,005 | 5 | Như không nén |
| MP3 64 kbit/s | −0,005 | 3 | −0,008 | 6 | Như không nén |
| M4A 64 kbit/s | +0,003 | 3 | −0,020 | 5 | Đừng đổi giữa chừng |
| MP3 32 kbit/s | −0,013 | 5 | −0,093 | 32 | Đừng đổi giữa chừng |
| Opus 32 kbit/s, kiểu tin nhắn thoại | +0,007 | 24 | −0,127 | 35 | Không dùng |
| OGG 8 kHz, kiểu bản mẫu của trang | −0,029 | 13 | +0,023 | 8 | Không dùng |

- **Đổi loại tệp giữa chừng hại hơn nén từ đầu,** vì mốc của tổ vẫn là tiếng của loại tệp cũ.
- **Sao trang nhắc từ dưới 128 mà không phải dưới 64?** Luật ghi trước đọc được hai cách, nhóm lấy cách chặt hơn. Tiếng trong kho chỉ tới 4 kHz nên dễ nén hơn tệp thật: trên 200 bản ghi 16 kHz của trại Montréal, M4A 64 làm điểm lệch 0,058, M4A 128 chỉ 0,013.
- **Giới hạn:** phép so này nghe mỗi giờ một phút và dùng tệp một kênh. Tệp hai kênh phải chia số kbit đó cho cả hai.

Bản mẫu trên trang chỉ để nghe; điểm của chúng tính từ tiếng gốc.

*Tự kiểm:* [`round19_compressed_files.csv`](../reports/tables/round19_compressed_files.csv), [`round19_compressed_files_urban.csv`](../reports/tables/round19_compressed_files_urban.csv); luật ở đầu tệp [`round19_compressed_files.py`](../scripts/experiments/round19_compressed_files.py).

### 26. Máy ghi bắt đầu muộn vài giây thì đèn có đổi không?

**Có, ở khoảng 10 trong 100 giờ, và chín phần mười số giờ đó trang đã ghi "Chưa chắc lắm".** Máy nghe một phút như mười hai đoạn năm giây, cắt từ giây đầu tiên. Bắt đầu muộn hai giây thì đoạn nào cũng khác, dù tiếng ong vẫn thế.

Nhóm gặp chuyện này khi thử chương trình ghi từ micro, rồi viết luật, đưa luật lên GitHub, sau đó mới đo (vòng 21). Phút đầu của 1.222 bản ghi được đọc từ mười giây khác nhau, từ 0 tới 4,5:

| Luật viết trước: bắt đầu ở giây nào cũng được, nếu | Đo được, với mỗi giờ một phút | |
| --- | ---: | --- |
| AUROC đổi nhiều nhất 0,02 so với đọc từ giây 0 | 0,029 | Không đạt |
| Nhiều nhất 10 trong 100 giờ đổi màu đèn | 18 | Không đạt |

Vì vậy nó nằm trong [phần giới hạn của README](../README.md#giới-hạn), đúng như luật đã hẹn. Đọc lại sau khi thấy số, nhóm tìm ra hai nguyên nhân.

**Một là tiếng bật máy.** Bản ghi nào của bộ dữ liệu cũng mở đầu bằng 0,4 giây tiếng bật máy, chỗ to nhất hơn tiếng ong 23 dB. Chỉ khi đọc từ giây 0 mới dính nó, và điểm của phút đó thấp đi chừng 0,08. **Hai là may rủi.** Bỏ tiếng bật máy ra rồi, cùng những giờ ấy ghi hai lần vẫn có lúc ra hai màu đèn:

| Thử 100 lần, mỗi bản ghi bắt đầu ở một giây ngẫu nhiên | Mỗi giờ một phút (đo) | Mỗi giờ năm phút (ước tính) |
| --- | ---: | ---: |
| Hai lần thử ra hai màu đèn, trong 100 giờ | 12 | 10 |
| Trong số đó, trang đã ghi "Chưa chắc lắm" | 66% | 90% |
| Điểm ngày nhảy bao nhiêu (độ lệch chuẩn) | 0,06 | 0,03 |
| Trạm nhắn đủ cả bốn lần mất chúa | 55% số lần thử | 100% số lần thử |
| Lời nhắc trạm gửi ra, trong đó nhầm | 15, nhầm 7 | 18, nhầm 7 |

Hai vạch của đèn là 0,12 và 0,24. Cột năm phút là ước tính: chỉ phút đầu được đọc ở đủ mười giây, nên nhóm lấy điểm đã có của từng phút rồi cho nó nhảy như phút đầu đã nhảy, coi các phút nhảy độc lập với nhau.

- **Vì vậy phải ghi năm phút.** Ghi một phút thì gần một nửa số lần thử có ít nhất một tổ mất chúa mà trạm không nhắn.
- **Vì vậy trạm chờ ba bản ghi liền cùng màu mới nhắn,** và trang nói "Chưa chắc lắm" khi điểm nằm sát vạch.
- Đưa lại đúng tệp cũ thì luôn ra đúng điểm cũ. Cắt bớt đầu tệp thì không.
- Mô hình, hai vạch và cách cắt đoạn không đổi. Riêng chương trình ghi từ micro nay bỏ giây đầu. Nghe mỗi phút hai lần, lệch nhau 2,5 giây, chỉ đưa 18 giờ xuống 15; nhóm ghi lại để dành cho lần được phép đổi mô hình.

*Tự kiểm:* `python scripts/experiments/round21_first_second.py` và `python scripts/experiments/round21b_after.py` (khoảng hai phút, không cần âm thanh); [`round21_verdict.csv`](../reports/tables/round21_verdict.csv), [`round21_two_copies.csv`](../reports/tables/round21_two_copies.csv), [`round21_switch_on.csv`](../reports/tables/round21_switch_on.csv). Luật ở đầu tệp [`round21_first_second.py`](../scripts/experiments/round21_first_second.py).

### 27. Trời mưa to, gió lớn thì đèn có còn đúng không?

**Không. Trong phép thử của nhóm, sáu giờ mưa to ngang tiếng ong đủ làm 53 trong 100 giờ đổi màu đèn; gió thì 16.** Bốn tổ được ghi ở California vào mùa khô, nên trước nay báo cáo không nói gì về mưa. Nhóm cũng không có bản ghi mưa thật nào. Vì vậy hai tiếng này do máy tính dựng: mưa là tiếng rào đều cùng 60 giọt mỗi giây, gió là tiếng ù trầm lúc mạnh lúc yếu. Chúng được phủ lên phút đầu của 1.222 bản ghi thật rồi chấm như sản phẩm. Luật đọc kết quả lên GitHub trước khi chạy: commit [`3fe7259`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/3fe7259), 22:29 ngày 26/12/2026.

Trong 100 giờ, số giờ đèn ra màu khác lúc khô ráo, khi mưa gió to ngang tiếng ong:

| Mưa gió | Mưa | Gió |
| --- | ---: | ---: |
| Kéo dài 1 giờ | 13 | 5 |
| Kéo dài 3 giờ | 30 | 10 |
| Kéo dài 6 giờ (luật: nhiều nhất 10) | **53** | **16** |
| Kéo dài 24 giờ | 66 | 29 |
| Đã tạnh 18 giờ, sau một đợt 6 giờ | 43 | 12 |
| Chỉ lúc ghi tiếng khỏe là có mưa gió | 40 | 39 |

- **Vì vậy hướng dẫn nay nói:** vừa mưa to hay gió lớn thì chờ đủ 24 giờ khô ráo rồi hãy tin đèn, và đừng ghi tiếng lúc khỏe trong mưa gió. Đèn là trung bình 24 giờ, nên tạnh đủ một ngày là đợt mưa ra hết khỏi phép tính.
- **Đã thử cho máy tự bỏ bản ghi có mưa gió; không đạt.** Cách thử: so tiếng rít (2400–4000 Hz) và tiếng ù (50–150 Hz) với lúc tổ khỏe, vượt mức thường thì bỏ. Sáu giờ mưa vẫn còn đổi đèn ở 16 trong 100 giờ, và ngay lúc khô ráo cách này cũng làm 8 trong 100 giờ đổi đèn, trong khi luật cho phép 2.
- **Biết trước giờ mưa rồi bỏ những bản ghi đó thì sao?** Cũng không đạt (vòng 24, luật lên GitHub trước: [`e884fda`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/e884fda)). Sau sáu giờ mưa, đèn khác màu hoặc tắt ở 23 trong 100 giờ, luật cho phép 10. Có một điểm đáng giữ lại: giả sử ngày nào cũng mưa từ 14 tới 18 giờ và bỏ hết các bản ghi đó, trạm vẫn nhắn đủ cả bốn lần mất chúa, muộn thêm nhiều nhất 5 giờ. Nhưng luật đã viết là phải đạt đủ bốn điều, nên sản phẩm chưa làm việc này.
- **Mưa hết ngày này qua ngày khác thì làm gì?** Lúc đó không có 24 giờ khô nào để chờ: đừng dựa vào đèn, mở tổ theo lịch định kỳ.
- **Mưa thật nặng hơn hay nhẹ hơn?** Chưa biết. Micro nằm giữa các cầu, dưới nắp thùng, nên có thể nghe mưa nhỏ hơn nhiều. Khi mưa gió nhỏ hơn tiếng ong 10 dB thì gió chỉ còn đổi 6 trong 100 giờ, mưa vẫn 42.
- **So với những thứ khác thì sao?** Trong mười bảy thứ đã thử với cùng một thước đo, mưa to đứng thứ ba; nặng hơn nó là [máy nổ chạy đúng lúc ghi tiếng khỏe, và đường xe ồn suốt ngày đêm](#38-trại-cạnh-đường-cạnh-máy-nổ-nhà-có-loa-thì-đèn-có-còn-đúng-không). [Cả mười bốn thứ trong một hình](../reports/figures/misleads.png).

*Tự kiểm:* `python scripts/experiments/round22_rain_and_wind.py` và `python scripts/experiments/round24_known_rain.py` (không cần âm thanh, đọc điểm đã lưu); [`round22_verdict.csv`](../reports/tables/round22_verdict.csv), [`round22_rain_and_wind.csv`](../reports/tables/round22_rain_and_wind.csv), [`round24_verdict.csv`](../reports/tables/round24_verdict.csv). Luật ở đầu tệp [`round22_rain_and_wind.py`](../scripts/experiments/round22_rain_and_wind.py).

### 28. Mở tổ thấy khỏe, có nên lấy tiếng mới làm chuẩn không?

**Không. Trang từng mời làm việc này; chạy lại trên bốn tổ thật thì máy bỏ sót nhiều hơn hẳn, nên nhóm đã gỡ lời mời.** Trước đêm 26/12/2026, khi người nuôi bấm "thấy chúa hoặc trứng mới", trang hỏi có lấy 24 giờ vừa qua làm tiếng lúc khỏe mới không, và hướng dẫn cũng khuyên vậy. Chưa ai đo lời khuyên đó.

Nhóm cho bốn tổ chạy lại từng giờ, có một người nuôi giả lập làm đúng lời khuyên: đèn đỏ thì hôm sau mở; tổ ổn thì lấy 24 giờ trước đó làm chuẩn mới; tổ có vấn đề thì bảy ngày sau mở lại. Luật lên GitHub trước khi chạy, cùng lúc với luật của [câu 27](#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không).

| Trên cùng những giờ đó | Giữ tiếng ban đầu | Lấy tiếng mới | Luật viết trước cho "lấy tiếng mới" | |
| --- | ---: | ---: | --- | --- |
| Giờ yên ổn mà đèn sáng, trong 767 giờ | 144 | 126 | Phải bớt ít nhất một phần tư | Không đạt |
| Giờ có vấn đề mà đèn sáng, trong 417 giờ | 271 | 219 | Bớt nhiều nhất 3 điểm phần trăm; đo được 12,5 | Không đạt |
| Lần mất chúa được trạm nhắn | 4 | 4 | Đủ cả bốn | Đạt |
| Được nhắn muộn thêm nhiều nhất | | 8,7 giờ | Nhiều nhất 6 giờ | Không đạt |

- **Vì sao hại?** Người ta mở tổ vì đèn đỏ, tức là đúng lúc tổ đang kêu lạ. Lấy ngày đó làm chuẩn thì tiếng lạ thành chuyện thường. Ở tổ S3, chuẩn mới cao hơn chuẩn cũ 0,11, gần bằng cả vạch vàng (0,12); số giờ có vấn đề mà đèn sáng tụt từ 83 xuống 31 trong 123.
- **Khi nào thì phải ghi lại?** Khi đổi sang micro loại khác, dời chỗ micro hay đổi loại tệp: tiếng cũ do một cái tai khác nghe. Lúc đó lập lại như một tổ mới. Đổi loại tệp giữa chừng thì đã đo là hại ([câu 25](#25-máy-ghi-lưu-tệp-nén-mp3-m4a-thì-đèn-còn-đúng-không)), đổi loại micro cũng vậy; thay micro cùng loại, đúng chỗ cũ thì không phải ghi lại ([câu 42](#42-đổi-micro-hay-mua-micro-loại-khác-thì-đèn-có-còn-đúng-không)). Dời chỗ micro thì nhóm suy ra, chưa đo.
- **Đàn đã nhận chúa mới mà đèn vẫn sáng?** Cứ chờ, đừng thay tiếng. Từ lúc đàn nhận chúa, ở S5 đèn xanh luôn; ở S1 đèn chỉ sáng lại 9 giờ trong bốn ngày đầu; ở S4 đèn còn sáng tới ngày thứ năm.
- **Tiếng lúc khỏe dùng được bao lâu?** Dữ liệu chỉ trả lời tới ngày thứ 30. Từ ngày 14 tới ngày 30, đèn sáng ở 5 trong 100 giờ yên ổn (397 giờ, hai tổ S1 và S4, khi đã có chúa mới): chưa thấy tiếng cũ làm đèn nhầm nhiều hơn. Nhưng lúc đó điểm của S4 thấp hơn lúc khỏe 0,2, nên tiếng phải lệch nhiều hơn mới đủ sáng đèn. Lâu hơn một tháng, hay sang mùa khác, thì chưa ai đo.
- **Giới hạn.** Bốn tổ, hai ngày bắt chúa: đủ để thấy hại, khó mà chứng minh lợi.

*Tự kiểm:* `python scripts/experiments/round23_healthy_sound_again.py` (vài giây, không cần âm thanh); [`round23_healthy_sound_again.csv`](../reports/tables/round23_healthy_sound_again.csv), [`round23_verdict.csv`](../reports/tables/round23_verdict.csv). Luật ở đầu tệp [`round23_healthy_sound_again.py`](../scripts/experiments/round23_healthy_sound_again.py). Tuổi của tiếng lúc khỏe: `python scripts/experiments/healthy_sound_age.py`, [`healthy_sound_age.csv`](../reports/tables/healthy_sound_age.csv).

### 29. Máy ghi tự chỉnh âm lượng thì đèn có còn đúng không?

**Còn, trong phép thử bằng máy tính: đèn ra màu khác ở 9 trong 100 giờ.** Đó là chưa tới mức 12 mà chính cái đèn đã nhảy khi cùng một tổ được ghi hai lần ([câu 26](#26-máy-ghi-bắt-đầu-muộn-vài-giây-thì-đèn-có-đổi-không)). Nhiều máy ghi tự vặn to lúc tổ yên, vặn nhỏ lúc tổ ồn, mà mô hình lại nghe độ đều của tiếng ù, nên nhóm đo riêng chuyện này. Luật đọc kết quả lên GitHub trước khi chạy: commit [`858f977`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/858f977), 00:28 ngày 27/12/2026.

Phút đầu của 1.222 bản ghi, kể cả lúc tổ khỏe, đi qua một máy như vậy. Máy được dựng theo bảng thông số của MAX9814, một loại bo micro tự chỉnh âm lượng có bán sẵn ([ghi chú tài liệu 28](../reports/chung_cat/tai_lieu.md#28-máy-ghi-tự-chỉnh-âm-lượng-bảng-thông-số-của-max9814)). Nó ép tiếng lúc khỏe xuống 10 dB; gặp tiếng to thì ép thêm, rồi thả dần: 20 dB trong 4,4 giây (kiểu chậm) hay 0,7 giây (kiểu nhanh).

| | Để nguyên | Kiểu chậm | Kiểu nhanh | Luật viết trước | |
| --- | ---: | ---: | ---: | --- | --- |
| Giờ đèn ra màu khác hoặc tắt, trong 100 giờ | | 9,1 | 9,4 | Nhiều nhất 10 | Đạt |
| AUROC, mỗi giờ một phút | 0,700 | 0,715 | 0,699 | Giảm nhiều nhất 0,02 | Đạt |
| Giờ yên ổn mà đèn sáng | 23% | 22% | 22% | | |
| Giờ có vấn đề mà đèn sáng | 53% | 50% | 46% | | |

- **Vì vậy hướng dẫn không đòi gì thêm:** có tự chỉnh âm lượng hay không đều dùng được. Bật tắt giữa chừng thì chưa đo, nên đã chọn kiểu nào thì giữ kiểu đó.
- **Đạt, nhưng sát vạch.** 9,1 và 9,4 không xa mức 10. Tổ khó nhất, S3, tụt từ 0,59 xuống 0,52 và 0,50, trong khi S1 lại tăng. Kiểu nhanh còn làm bớt 7 trong 100 giờ có vấn đề mà đèn sáng.
- **Máy có tự nhận ra loại này được không?** Chưa. Dấu hiệu thử trong cùng lượt chạy, là tiếng đều bất thường từ giây này sang giây khác, không bắt được kiểu chậm lần nào và bắt được kiểu nhanh ở 75 trong 100 giờ. Luật đòi 80 ở cả hai kiểu, nên trang và trạm không nhắc gì.
- **Giới hạn.** Đây là bảng thông số, không phải máy thật trong tổ thật. Điện thoại và máy ghi âm bỏ túi chỉnh theo kiểu riêng mà hãng không công bố, và tiếng nền chúng kéo to lên lúc yên thì chưa có trong phép thử. Vì vậy khi ghi thẳng trên trang, trang vẫn xin điện thoại đừng tự chỉnh.

*Tự kiểm:* `python scripts/experiments/round25_automatic_volume.py` (vài giây, không cần âm thanh); [`round25_automatic_volume.csv`](../reports/tables/round25_automatic_volume.csv), [`round25_verdict.csv`](../reports/tables/round25_verdict.csv). Luật ở đầu tệp [`round25_automatic_volume.py`](../scripts/experiments/round25_automatic_volume.py).

### 30. Gắn máy cho mọi tổ thì có đáng tiền không?

**Nếu chỉ kể công đỡ được: đáng khi máy dưới khoảng 170.000 đến 300.000 đồng một tổ, không đáng với máy mua sẵn hơn hai triệu.** Phần có thể đáng giá hơn nhiều là đàn cứu được nhờ biết sớm, nhưng nhóm chưa đo được.

| Tính cho một tổ | Con số | Lấy ở đâu |
| --- | ---: | --- |
| Công đỡ được trong một năm | 2,9 đến 5,0 giờ | Phép tính trên [trang](../web/static/index.html), mục "Tiết kiệm bao nhiêu công": mỗi lần mở 12 phút, 4 lượt một tháng, đều quanh năm, trừ một phút lấy thẻ mỗi lượt |
| Tiền công một giờ | 30.000 đồng | Nhóm đặt, kéo được trên trang. Từ 1/1/2027 lương tối thiểu là 19.400 đến 27.400 đồng một giờ, tùy vùng ([Nghị định 399/2026/NĐ-CP](https://datafiles.chinhphu.vn/cpp/files/vbpq/2026/11/399_2026_nd-cp_02112026_6-signed.signed.pdf)) |
| Công ấy đáng, sau hai năm | **170.000 đến 300.000 đồng** | Nhân hai dòng trên |
| Bốn mạch để [tự ráp một máy ghi](may_ghi_tu_rap.md) | 307.000 đồng | [Bo ESP32](https://hshop.vn/kit-rf-thu-phat-wifi-ble-esp32-nodemcu-32s-ch340-ai-thinker) 175.000, [micro INMP441](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone) 45.000, [đồng hồ](https://dientu24hvn.com/san-pham/module-thoi-gian-thuc-rtc-ds3231/) 75.000, [khe thẻ](https://nshopvn.com/product/mach-ghi-doc-the-micro-sd) 12.000 |
| Máy mua sẵn AudioMoth Dev | 2,3 triệu đồng | [89,99 đô la](https://groupgets.com/collections/all/products/audiomoth-dev), đổi theo [26.100 đồng một đô la](https://www.qdnd.vn/kinh-te/tin-tuc/ty-gia-usd-hom-nay-26-12-dong-usd-khep-lai-tuan-giao-dich-voi-trien-vong-tich-cuc-1070644), giá Vietcombank bán ra ngày 26/12/2026 |

Sau hai năm, tiền công trả được 56 đến 98% tiền bốn mạch tự ráp, nhưng chỉ 7 đến 13% tiền máy mua sẵn. Cả hai giá đều chưa có thẻ nhớ, nguồn, hộp, tiền gửi và công lắp, nên thật ra còn kém hơn thế. Hai năm là mốc nhóm chọn. Giá xem ngày 27/12/2026.

- **Vì vậy** nhóm không khuyên mua máy hai triệu cho từng tổ chỉ để đỡ công. Vài máy như thế đáng mua cho việc khác: [thử ở một trại thật](thu_o_trai.md).
- **Ít tiền thì một hộp máy chia cho nhiều tổ được không?** Được, tới bốn tổ, đổi lại biết chậm hơn. Micro 45.000 đồng để yên trong từng tổ; hộp 262.000 đồng rút ra, mỗi ngày sang tổ kế ([vòng 32](../reports/chung_cat/nhat_ky_chung_cat.md#vòng-32-lần-56-27122026-một-máy-ghi-đi-vòng-nhiều-tổ-thì-mấy-ngày-mới-biết), luật viết trước):

| Một hộp cho | Tiền mạch một tổ | Tiền công hai năm trả được | Mất chúa, trung bình biết sau | Không có tin nào |
| ---: | ---: | ---: | ---: | ---: |
| 1 tổ, đứng yên | 307.000 đồng | 56 đến 98% | 27 giờ | 0% |
| 2 tổ | 176.000 đồng | 23 đến 97% | 46 giờ | 6% |
| 3 tổ | 132.000 đồng | 76 đến 100% | 68 giờ | 20% |
| 4 tổ | 111.000 đồng | trả hết | 83 giờ | 29% |

  Chia hai là dở nhất: tiền mạch giảm gần nửa, nhưng cách một ngày lại phải ra dời hộp, nên công đỡ được mất gần hết. Chia bốn thì tiền công trả hết tiền mạch. Con số chậm đo trên bốn tổ thật với mọi cách xếp lịch; lần không có tin tính là 168 giờ, vì người mở cả trại mỗi tuần thì tới lúc đó cũng thấy. Đầu cắm micro ở vách thùng thì nhóm chưa ráp thử.

- **Muốn gắn cả trại thì máy phải rẻ.** Bộ tự ráp là hướng đi: kho đã có [sơ đồ nối dây và chương trình](may_ghi_tu_rap.md), chạy trọn một tuần trong máy giả lập, nhưng chưa ráp chiếc nào thật. Gặp chiếc máy chưa từng nghe thì mô hình cũng kém chắc hơn ([câu 3](#3-chỉ-có-bốn-tổ-thì-kết-luận-được-gì)).
- **Cái chưa tính được.** Ở Hưng Yên, một đàn cho [1,2 đến 2,5 triệu đồng một năm](https://baomoi.com/nang-tam-gia-tri-tu-nghe-nuoi-ong-c55772085.epi). Giữ được một đàn đáng hơn toàn bộ công đỡ được ở tổ đó trong hai năm. Nhưng máy giữ được bao nhiêu đàn thì phải đếm ở trại thật, và nhóm chưa có con số nào.

*Tự kiểm:* giá, nơi bán và ngày xem nằm trong [`web/page/prices.json`](../web/page/prices.json); phép tính là hàm `labour` trong [`web/build_page.py`](../web/build_page.py), kéo thử ngay trên trang.

### 31. Điều gì sẽ làm nhóm đổi kết luận?

**Thêm sự kiện độc lập, không phải thêm mô hình.** Nhóm đã tự đặt luật: không thay mô hình cho tới khi có ít nhất 5 lần mất chúa mới, có ghi ngày, ở những ngày và trại khác nhau. UrBAN góp 2 lần: đợt tháng 6 chung cho cả ba tổ, và ngày 12/7 ở tổ 6. Nếu bạn có bản ghi theo giờ kèm sổ kiểm tra tổ và muốn góp, hãy mở một [issue](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/issues). Cách làm từ lúc đặt máy tới lúc chấm nằm ở [thử máy ở một trại thật](thu_o_trai.md).

**Và nếu một con số đơn giản làm tốt không kém thì nhóm bỏ mô hình.** Trại đầu tiên có ngày mất chúa ghi rõ sẽ được chấm cùng lúc bằng mô hình phát hành và hai con số đơn giản của vòng 27 và 28 ([câu 7](#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa)). Con số nào không kém mô hình ở đó thì nhóm dựng tiếp trên con số ấy, vì nó dễ hiểu và dễ kiểm hơn nhiều. Câu này viết ngày 27/12/2026, khi chưa có trại nào như vậy.

**Cách lấy tiếng khỏe cũng có luật sẵn.** Mốc mười hai bản là chỗ yếu nhất hiện nay ([câu 40](#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không)). Khi có mười tổ mới, nếu ở tổ đứng giữa hai mươi bốn bản bớt được ít nhất 5 giờ đèn khác màu trong 100 thì mô hình kế tiếp đổi sang hai mươi bốn bản ([luật và lệnh chấm](thu_o_trai.md#5-câu-hỏi-thứ-hai-tiếng-khỏe-ghi-bao-lâu-thì-vững)).

*Tự kiểm:* quy tắc 40 trong [bộ quy tắc](../reports/chung_cat/quy_tac.md), có trong kho từ commit [`1c50329`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/1c50329), trước luật và kết quả của vòng 15.

### 32. Ngoài thị trường đã có máy theo dõi tổ ong, máy này khác gì?

**Khác ở chỗ nghe tiếng để đoán riêng chuyện ong chúa, và công bố cả những phép thử thua. Kém ở chỗ chưa chạy ở một trại thật nào.** Nhóm xem ba sản phẩm có tài liệu đọc được công khai, ngày 27/12/2026:

| | Đo gì | Nói gì về ong chúa | Con số đã công bố | Giá |
| --- | --- | --- | --- | --- |
| [BroodMinder-T2](https://perfectbee.com/?p=158913) | Nhiệt độ giữa cầu | Không nói thẳng. Nhiệt độ rời khỏi vùng nuôi ấu trùng thì người nuôi tự mở xem | Nhóm không tìm thấy | 43 đô la một tổ |
| [BEEP base](https://github.com/beepnl/BEEP), mã nguồn mở | Cân nặng, nhiệt độ, tiếng | Nhóm không tìm thấy kết luận về ong chúa trong tài liệu đã đọc | Nhóm không tìm thấy | [299 euro](https://newatlas.com/good-thinking/beep-base-bee-hive-monitor) lúc gọi vốn |
| [Bee Health Guru](https://beeculture.com/?p=31589), ứng dụng điện thoại | 30 giây tiếng ở cửa tổ | Tám tình trạng, có mất chúa | "86–98%", do chính nhóm làm ra đo; bài viết không cho biết bao nhiêu tổ, chia dữ liệu ra sao | Bài viết không nêu |
| **Nghe Tổ** | Tiếng trong tổ, mỗi giờ 5 phút | Xanh, vàng, đỏ, so với lúc chính tổ đó khỏe, kèm lý do | AUROC 0,81 ở tổ lạ, 0,69 ở máy ghi lạ, 0,59 ở đợt lạ, 0,56 ở trại lạ | Phần mềm miễn phí; bốn mạch tự ráp máy ghi 307.000 đồng |

- **Tiếng có thể báo sớm hơn nhiệt độ.** Mất chúa mà còn ấu trùng thì đàn vẫn giữ ấm, nên nhiệt độ chậm đổi. Trong [một ca có ghi ngày](https://beeculture.com/?p=56306) dùng BroodMinder, ngày 17/6 tổ còn trứng, giữa tháng 7 nhiệt độ mới tụt dần, ngày 22/7 mở ra thì không còn chúa. Ở ba tổ đo được độ trễ, Nghe Tổ nhắc sau 4, 18 và 48 giờ ([README](../README.md#hai-mức-nhắc)). Một ca và ba tổ chưa đủ để kết luận; đây là lý do để thử, không phải kết quả.
- **Vì sao không ghép thêm nhiệt độ?** Trên bộ dữ liệu này, nhiệt độ học thuộc lịch thí nghiệm ([câu 11](#11-vì-sao-bỏ-nhiệt-độ-và-độ-ẩm)). Trại thật nào có cả tiếng lẫn nhiệt độ thì nên so hai cách trên cùng một tổ.
- **Chỗ thua là thật.** Những máy kia đã bán và chạy ngoài trại nhiều năm; Nghe Tổ mới qua phép thử trên máy tính. Muốn biết hơn hay kém thì chỉ có cách [chấm ở một trại thật](thu_o_trai.md).

*Tự kiểm:* bốn đường dẫn trong bảng, và bảng "Hai mức nhắc" của README. Các kết quả nghiên cứu, khác với sản phẩm bán ra, nằm ở [so với các kết quả đã công bố](../reports/chung_cat/moc_cong_bo.md).

### 33. Đàn bỏ đi hay chết thì máy có biết không?

**Máy có báo, nhưng mới đo được một nửa. Trên bảy đàn còn đông ong, 76 ngày ghi âm, chưa lần nào báo nhầm. Bắt trúng được bao nhiêu thì chưa biết,** vì nhóm chưa có bản ghi nào của một thùng đã trống.

| Nơi | Tổ | Bản ghi | Ngày có ghi | Lúc yên nhất so với lúc khỏe | Lần báo nhầm |
| --- | ---: | ---: | ---: | ---: | ---: |
| California | 4 | 1.184 | 48 | −6,0 dB | 0 |
| Montréal | 3 | 1.354 | 29 | −6,0 dB | 0 |

- **Vì sao phải có.** Đàn đi rồi máy vẫn ghi. Bước tìm tiếng ong lại kém ([câu 21](#21-bước-nhận-ra-không-có-tiếng-ong-tốt-tới-đâu)), nên trước vòng 30 trạm nhắn "không có bản ghi, xem lại pin", sai hẳn. Mà bốc bay là chuyện thường ở ta: [tài liệu nuôi ong của Lạng Sơn](https://sokhcn.langson.gov.vn/upload/105367/20240411/flatten-3__Tai_lieu_huong_dan_ky_thuat_nuoi_ong_83a7d.pdf) dành hẳn một mục, hay gặp vào tháng 1–4 và tháng 6–9.
- **Máy dựa vào gì.** Không phải mô hình. Chỉ là độ to của dải tiếng ong, 150–600 Hz, so với lúc chính tổ đó khỏe. Nhiều con ong kêu không cùng nhịp thì công suất tiếng tỉ lệ với số con. Nhỏ đi 10 dB là còn một phần mười công suất, chừng bằng tiếng của một phần mười số ong. Ba bản ghi liền cùng nhỏ như vậy thì máy báo.
- **Con số 0 không có nghĩa là không bao giờ.** Không lần nào trong 76 ngày thì sự thật vẫn có thể tới 3,9 lần trong 100 ngày của một tổ (khoảng 95%).
- **Vạch 10 dB lấy từ lý lẽ, không lấy từ dữ liệu.** Luật viết và nằm trên GitHub trước khi đo. Đo ra thì đàn còn ong chưa lần nào tới gần vạch hơn 4 dB.
- **Độ to không nói gì về ong chúa.** Đem nó đoán mất chúa thì được AUROC 0,505, bằng đoán mò. Vì vậy đây là một lời nhắc riêng, không sửa đèn của mô hình.
- **Chỗ còn hở.** Nơi đặt ồn thì thùng trống cũng chưa chắc nhỏ hơn được 10 dB. Máy ghi tự chỉnh âm lượng giấu mất dấu hiệu này ([câu 29](#29-máy-ghi-tự-chỉnh-âm-lượng-thì-đèn-có-còn-đúng-không)). Micro rơi hay bị bít keo thì trông y như đàn bỏ đi, nên lời nhắc nêu cả hai và bảo ra xem, không nói chắc.

*Tự kiểm:* [`round30_silent_hive.csv`](../reports/tables/round30_silent_hive.csv), [`round30_how_soft.csv`](../reports/tables/round30_how_soft.csv); luật ở đầu [`round30_silent_hive.py`](../scripts/experiments/round30_silent_hive.py).

### 34. Nuôi ong nội thì dùng được không?

**Dùng được sổ, phiếu việc, lịch mở và lời báo khi tổ im tiếng. Đèn xanh, vàng, đỏ thì không, nên chọn "Ong nội" là trang và trạm thôi thắp đèn.** Mô hình chưa từng nghe một con ong nội nào, và phép thử duy nhất nhóm làm được cho kết quả xấu.

| Kéo tiếng lên cao | Đèn đổi màu | AUROC cả bốn tổ | AUROC từng tổ: S1 · S3 · S4 · S5 |
| --- | ---: | ---: | --- |
| Không kéo | – | 0,67 | 0,69 · 0,56 · 0,83 · 0,97 |
| 1,15 lần, nửa đường | 33 trong 100 giờ | 0,64 | 0,35 · 0,34 · 0,91 · 0,75 |
| **1,30 lần, như ong nội** | **27 trong 100 giờ** | 0,73 | 0,71 · 0,98 · 0,84 · 0,36 |

- **Vì sao kéo 1,30 lần.** Ong nội nặng chừng 44 mg, ong ngoại 77 mg; ong nội [đập cánh 306 lần một giây, ong ngoại 235](https://doi.org/10.1186/1471-2164-16-1) (bảng 1 của bài). Tiếng rì vì thế cao hơn chừng 1,3 lần, mà mô hình lại nhìn tiếng rì nằm ở dải nào.
- **Đèn đổi màu ở 27 trong 100 giờ, luật viết trước cho phép 10.** AUROC cả bốn tổ không giảm, nhưng đó không phải tin mừng: tổ S5 từ 0,97 rơi xuống 0,36, tổ S3 từ 0,56 vọt lên 0,98. Từng tổ nhảy như vậy thì con số chung chỉ là may rủi.
- **Phép thử này chỉ nói được một chiều.** Tiếng ong ngoại kéo cao không phải là ong nội: tiếng nền cũng cao theo, và cách một đàn ong nội phản ứng khi mất chúa không có trong đó. Kết quả xấu đủ để nói "đừng tin đèn"; kết quả tốt cũng chưa đủ để nói "tin được".
- **Sao không hạ tiếng ong nội xuống rồi mới cho mô hình nghe?** Trên máy tính, cách đó chỉ gỡ lại đúng thứ vừa làm nên không chứng minh được gì. Đó là việc đầu tiên phải thử khi có bản ghi ong nội thật.
- **Ong nội còn khác ở những chuyện khác.** Theo PubMed: trời nóng thì ong nội [quạt sớm hơn ong ngoại](https://doi.org/10.1016/j.jinsphys.2009.12.011); bị ong bắp cày lớn tấn công thì tiếng ra hiệu trong tổ [tăng bảy, tám lần](https://doi.org/10.1098/rsos.211215) (ghi ở Hà Nội); mất chúa thì số ong thợ biết đẻ [nhiều khác thường](https://doi.org/10.1007/s00359-012-0710-9); bệnh nặng nhất là [ấu trùng túi](https://doi.org/10.1016/j.jip.2017.04.001). Phiếu việc có dòng riêng cho ong nội ở từng chỗ này.
- **Lời báo im tiếng cũng chưa thử trên ong nội.** Nó chỉ so độ to với chính tổ đó nên không cần biết giống ong ([câu 33](#33-đàn-bỏ-đi-hay-chết-thì-máy-có-biết-không)), nhưng chưa có bản ghi nào để đo.
- **Muốn có đèn cho ong nội thì cần gì.** Bản ghi của ít nhất năm lần mất chúa có ghi ngày, ở những đàn khác nhau, cùng vài tổ khỏe để so ([cách làm](thu_o_trai.md)). Tìm trên PubMed ngày 27/12/2026 thì không thấy nghiên cứu nào ghi tiếng ong nội kèm tình trạng chúa.

*Tự kiểm:* [`round31_higher_hum.csv`](../reports/tables/round31_higher_hum.csv), [`round31_verdict.csv`](../reports/tables/round31_verdict.csv); luật ở đầu [`round31_higher_hum.py`](../scripts/experiments/round31_higher_hum.py), lên GitHub trước khi có con số nào.

### 35. Ai xem được sổ và nghe được tiếng của trại?

**Chỉ dùng trang thì không ai ngoài bạn: tiếng được nghe ngay trong máy, không gửi đi đâu. Có trạm thì những điện thoại cùng Wi-Fi đã nhập đúng mã sáu số.** Hỏi câu này là đúng, vì micro trong thùng nghe được cả người nói bên cạnh.

| Dùng gì | Tiếng nằm ở đâu | Ai tới được |
| --- | --- | --- |
| Trang, không có trạm | Trong trình duyệt của máy đó | Người cầm máy |
| Trạm ở trại | Thư mục của trại trên máy trạm | Ai mở được thư mục đó; điện thoại cùng Wi-Fi đã nhập mã |
| Tin nhắn chữ | Máy chủ của ntfy, Zalo hoặc Telegram | Ai biết tên kênh ntfy; những điện thoại đã nối với bot Zalo; người trong nhóm Telegram |
| Mười giây tiếng kèm tin | Như trên | Như trên. Mặc định tắt |

- **Trang tự khóa đường ra.** Lời "không gửi đi đâu" không chỉ là lời hứa: trong trang có một dòng dặn trình duyệt chặn đường gửi sang nơi khác (Content-Security-Policy), kể cả khi một thư viện bị cài mã xấu. Một [phép thử](../tests/test_in_browser.py) mở trang thật rồi tìm cách gửi tiếng ra ngoài bằng sáu đường và chèn thêm một đoạn mã lạ; tất cả bị chặn. Hai đường thì không dòng dặn nào chặn được: đưa cả trang sang địa chỉ khác, mà như vậy người xem thấy ngay, và gọi thẳng từ máy này sang máy kia. Mã của trang không dùng cả hai, cũng do phép thử đó kiểm.
- **Vì sao mới có mã.** Tới sáng 27/12/2026, trang của trạm không khóa: ai cùng Wi-Fi cũng xem được sổ, nghe được bản ghi và ghi được một lần mở tổ. Tài liệu có nói, nhưng nói không thay được khóa.
- **Mã làm việc thế nào.** Sáu số, mỗi điện thoại nhập một lần; sai mười lần trong mười phút thì thôi nhận máy mới. Dò hết một triệu mã theo nhịp đó mất gần hai năm. Nhãn dán thùng không mang mã, nên người đi ngang chụp nhãn cũng không vào được.
- **Mã không làm được gì.** Trang chạy bằng `http`, không mã hóa. Ai nghe lén được mạng Wi-Fi thì đọc được cả mã lẫn sổ. Nó chặn người tò mò, không chặn người rành mạng.
- **Người trong trại phải được báo trước** là có micro. Nghe xong thì xóa tệp cũng được: sổ vẫn giữ điểm của từng bản. Trạm không tự xóa, vì bản ghi quanh ngày mất chúa là thứ quý nhất để kiểm lại máy.
- **Chưa ai ngoài nhóm soi phần này.** Nhóm tự thử những cách vào quen thuộc: giả làm máy trạm, trang web lạ trỏ tên miền về máy trạm, dò mã, đường dẫn bỏ quên.

*Tự kiểm:* [`src/beehive/door.py`](../src/beehive/door.py); [mười phép thử](../tests/test_door.py), trong đó một phép đếm mọi đường dẫn của máy chủ và đòi mỗi đường phải nằm sau khóa, hoặc được kể tên kèm lý do.

### 36. Không có tin thì là trại yên, hay máy hỏng?

**Khâu nào im thì khâu sau phải báo. Khâu cuối cùng là máy trạm: nó tắt thì chính điện thoại báo, sau 12 giờ.** Đây là chỗ hỏng nguy hiểm nhất của mọi máy canh: hỏng rồi thì trông y như yên ổn.

| Hỏng ở đâu | Ai báo | Sau bao lâu |
| --- | --- | --- |
| Máy ghi hết pin, thẻ đầy hay rời ra | Trạm: không có bản ghi | 36 giờ |
| Tệp vẫn tới mà không nghe ra tiếng ong | Trạm: không nghe rõ ong | 36 giờ. Cả hai dòng này còn nằm trong danh sách mỗi sáng tới khi máy nghe lại được |
| Micro cắm máy tính bị tuột, hỏng, tiếng vỡ | Trạm: cần xem lại micro | Hai bản ghi, chừng 2 giờ |
| Đồng hồ máy ghi chạy sai | Trạm: ngày giờ bị sai | Ngay bản ghi đầu tiên |
| Ổ đĩa của trạm sắp đầy | Trạm | Trước ba ngày |
| Thư mục của trại không đọc được | Trạm: không nghe được trại | Ba lượt, chừng 15 phút |
| Chỉ một tổ không đọc được | Trạm: không mở được thư mục của tổ đó, các tổ khác vẫn nghe | Ba lượt, chừng 15 phút |
| **Máy trạm mất điện, mất mạng, bị tắt** | **Điện thoại: trạm im từ mấy giờ** | **12 giờ; rơi vào ban đêm thì chờ tới 6 giờ 15 sáng** |
| Trang mở sẵn mà trạm không trả lời | Dòng nhắc trên trang: đèn là của lúc mấy giờ | Một phút |

- **Máy đã tắt thì báo bằng cách nào.** Mỗi giờ trạm gửi sẵn cho ntfy một tin hẹn 12 giờ sau mới phát, và tin sau thay tin trước. Trạm còn chạy thì tin ấy luôn bị hoãn. Trạm tắt thì không còn ai hoãn nó nữa. Cách này có từ máy xe lửa: người lái buông tay là tàu tự hãm.
- **Vì sao 12 giờ.** Ngắn hơn thì mỗi lần cúp điện vài tiếng, hay một máy tính nhà tắt ban đêm, đều thành báo nhầm. Đèn cần cả ngày bản ghi mới đổi màu, nên biết muộn nửa ngày không làm lỡ việc.
- **Chỗ còn hở.** Zalo và Telegram không cho hẹn tin, nên trại chỉ dùng hai đường đó thì phải dựa vào tin mỗi sáng: sáng nào không có là ra xem máy. Lúc đặt Zalo, trạm nói rõ điều này và mời đặt thêm ntfy. Điện thoại tắt tiếng hay chặn thông báo của ntfy thì không ai biết. Máy chủ ntfy.sh miễn phí và không hứa hẹn gì.
- **Trạm qua bão lỗi có quên gì không.** Phép thử [`test_storm.py`](../tests/test_storm.py) cho một trại sáu tổ sống sáu ngày hai lần. Một lần mọi thứ chạy tốt. Lần kia ổ đĩa, mạng và điện hỏng ngẫu nhiên hơn hai trăm lần, ngay giữa lúc trạm đang làm việc. Bão tan, sổ của trạm, các lần mở tổ và tin cuối cùng về từng tổ phải giống hệt lần yên ổn. Lần chạy đầu tiên, 9 trong 12 cơn bão làm mất tin, có cả tin "ong chúa có vấn đề": trạm ghi là đã báo trước khi báo. Đã sửa ngày 28/12/2026; 100 cơn bão sau đó không mất tin nào.
- **Máy tốt, tin thông, mà vẫn im thì chưa chắc tổ yên.** Trong trại dựng từ bản ghi thật, máy để sót sáu tổ có chuyện. Đèn xanh không thay được lịch mở định kỳ.

*Tự kiểm:* `pytest tests/test_station.py -k "power or stopped or cut or keep or away"` cho cúp điện ở sáu giờ khác nhau trong ngày. Mỗi lần đẩy mã lên, GitHub còn thử với một máy chủ ntfy thật ([`tests/test_ntfy_that.py`](../tests/test_ntfy_that.py)).

### 37. Ong trét keo bịt micro thì đèn có còn đúng không?

**Không, và máy chưa tự nhận ra được. Lưới bọc micro bịt tới khi còn một trong hai mươi lỗ thì đèn đã đổi màu ở 47 trong 100 giờ.** Vì vậy cạo lưới là một phần của mỗi lần mở tổ, không phải việc khi nào rảnh thì làm.

| Lỗ lưới còn hở | Tiếng cao hơn mức này khó lọt vào | Đèn đổi màu | Trong 100 giờ yên ổn, đèn vàng hoặc đỏ | AUROC |
| ---: | ---: | ---: | ---: | ---: |
| Cả 1.950 lỗ | – | – | 25 giờ | 0,70 |
| 97, một phần hai mươi | 1.900 Hz | **47%** | 57 giờ | 0,60 |
| 10 | 600 Hz | **64%** | 82 giờ | 0,49 |
| 1 | 190 Hz | **37%** | 39 giờ | 0,70 |

- **Đo thế nào.** Khung bọc micro là một căn phòng nhỏ, mỗi lỗ lưới còn hở là một cái cổ chai: bớt lỗ thì tiếng cao khó vào, tiếng trầm vẫn vào. Tính bằng kích thước khung trong [hướng dẫn](huong_dan_nguoi_nuoi.md#1-đặt-máy-ghi), cộng nhiễu theo thông số của micro, rồi cho bản ghi thật của bốn tổ đi qua. Tiếng lúc khỏe thì lấy khi lưới còn mới, như ngoài đời ([vòng 33](../reports/chung_cat/nhat_ky_chung_cat.md#vòng-33-lần-57-27122026-ong-trét-keo-bịt-micro-thì-đèn-sai-từ-lúc-nào), luật viết trước).
- **Đã thử cho máy tự nhận ra, chưa được.** Dấu hiệu đem thử: tiếng cao nhỏ đi 10 dB so với tiếng rì, ba bản ghi liền. Trên bảy đàn ở hai nước nó chưa báo nhầm lần nào. Nhưng nó chỉ bắt được lúc còn 10 lỗ (97% số giờ); lúc còn 97 lỗ được 3%, lúc còn một lỗ được 11%. Luật đòi bắt được cả ba mức, nên nhóm không đưa vào trang.
- **Cái làm đèn sai là sự thay đổi, không hẳn là tấm lưới.** Nếu tiếng lúc khỏe cũng thu qua đúng tấm lưới còn 97 lỗ thì đèn chỉ đổi màu ở 14 trong 100 giờ. Phần này xem thêm sau khi có kết quả, không dùng để quyết định gì.
- **Làm gì.** Lưới hai mặt, càng rộng càng lâu bịt. Mỗi lần mở tổ thì cạo: việc này nằm trong [động tác thứ tám](huong_dan_nguoi_nuoi.md#6-mở-tổ-tám-động-tác). Một nghiên cứu năm 2025 để micro trong vỏ lưới như vậy [ghi được 29 ngày](https://doi.org/10.3390/s25144424), nên mỗi tháng một lượt là vừa. Đèn đỏ mà mở ra tổ vẫn khỏe thì xem lưới trước.
- **Chưa biết.** Chưa ai ghi lại một tấm lưới bị ong bịt thật. Lớp keo mỏng còn rung theo tiếng như mặt trống, nên ngoài đời có thể nhẹ hơn. Micro trần bị trét ngay ở miệng là chuyện khác, chưa thử.

*Tự kiểm:* `python scripts/experiments/round33_sealed_microphone.py`; bảng `round33_*.csv`.

### 38. Trại cạnh đường, cạnh máy nổ, nhà có loa thì đèn có còn đúng không?

**Không, nếu trong thùng tiếng ồn to ngang tiếng ong. Nặng nhất là lỡ ghi tiếng lúc khỏe khi máy nổ đang chạy: về sau đèn sai ở 74 trong 100 giờ.** Trong mười bốn thứ đã thử, không thứ nào hại bằng, kể cả mưa to.

Trong 100 giờ, số giờ đèn ra màu khác lúc yên (luật cho phép 10):

| Tiếng ồn nghe trong thùng | Máy nổ, máy bơm | Xe chạy trên đường | Người nói, loa |
| --- | ---: | ---: | ---: |
| To ngang tiếng ong, sáu giờ liền | **21** | **27** | **22** |
| Nhỏ hơn 10 dB, sáu giờ liền | 10 | 14 | 17 |
| Nhỏ hơn 20 dB, sáu giờ liền | 2 | 2 | 4 |
| To ngang tiếng ong, tối nào cũng ba giờ | 10 | 19 | 15 |
| To ngang tiếng ong, suốt ngày đêm | 29 | **56** | 40 |
| To ngang tiếng ong, chỉ lúc ghi tiếng khỏe | **74** | **66** | **60** |

- **Làm gì.** Chọn chỗ xa máy nổ, loa và đường xe. Trước khi đặt hẳn, ghi thử một phút lúc đang ồn rồi nghe lại, so với ba tiếng mẫu ở cuối mục *Đặt máy* trên trang: tiếng ồn to ngang tiếng ong là quá gần. Dời máy nổ ra xa gấp ba thì tiếng nhỏ đi chừng 10 dB, vừa đủ; loa và đường xe phải xa gấp mười. Đã lỡ ồn mấy giờ thì chờ đủ 24 giờ yên rồi hãy tin đèn. **Lúc ghi tiếng khỏe thì tắt máy nổ, tắt loa.**
- **Ồn đều mỗi ngày thì máy có quen không?** Không. Dễ nghĩ rằng tiếng ồn có mặt cả lúc ghi tiếng khỏe thì sẽ tự trừ đi. Thử ra thì không: sát đường ồn suốt ngày đêm, đèn sai 56 trong 100 giờ dù tiếng khỏe cũng ghi trong đúng tiếng ồn ấy. Chỗ như vậy thì đừng đặt máy ghi, mở tổ theo lịch.
- **Vì sao tiếng khỏe lại quan trọng hơn cả?** Một ngày ồn chỉ làm sai ngày đó. Tiếng khỏe mà sai thì mọi ngày sau đều đem so với một cái mốc sai. Chỉ một giờ ồn lẫn vào mười hai giờ ấy cũng phải ghi lại ([câu 39](#39-mốc-là-trung-bình-của-mười-hai-giờ-sao-không-lấy-trung-vị-cho-bền)).
- **Đo thế nào.** Ba tiếng do máy tính dựng: máy một xi-lanh bốn kỳ, 3.000 vòng mỗi phút; xe máy chạy qua, trung bình tám chiếc một phút; tiếng nói có phổ trung bình của giọng người. Cả ba đi qua vách thùng rồi phủ lên phút đầu của 1.222 bản ghi thật, to bằng tiếng ong lúc chính tổ đó khỏe, và đọc như sản phẩm đọc. Luật lên GitHub trước khi chạy: commit [`c12bae2`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/c12bae2), 14:50 ngày 27/12/2026.
- **Sao không cho máy tự nhận ra tiếng ồn?** Ba lần đi tìm một dấu hiệu tự nhận (mưa, máy tự chỉnh âm lượng, keo ong) đều không đạt luật. Tìm thêm một dấu hiệu nữa trên đúng bốn tổ này thì chỉ là chọn cho vừa.
- **Chưa biết.** Nhóm chưa có bản ghi thật nào của một thùng có máy nổ chạy bên cạnh. Vách thùng thật chặn tiếng nhiều hay ít hơn thì chưa đo. Muốn biết ở trại mình: ghi một ngày có chạy máy và một ngày không, rồi so hai đèn.

*Tự kiểm:* `python scripts/experiments/round34_noise_of_people.py` (không cần âm thanh, đọc điểm đã lưu); bảng `round34_*.csv`.

### 39. Mốc là trung bình của mười hai giờ. Sao không lấy trung vị cho bền?

**Vì trung vị đọc kém hơn hẳn: AUROC 0,58 thay vì 0,70 trên cùng bản ghi sạch, mà cũng không chịu nổi một giờ ồn.** Câu hỏi này đáng hỏi: trung bình thì chỉ một giờ hỏng cũng kéo lệch được.

| Trong mười hai giờ ghi tiếng khỏe | Mốc trung bình, đang dùng | Mốc trung vị |
| --- | ---: | ---: |
| Lẫn một giờ ồn | 5 đến 13 | 4 đến 17 |
| Lẫn ba giờ ồn | 11 đến 34 | 9 đến 40 |
| Lẫn sáu giờ ồn | 23 đến 53 | 26 đến 51 |

*Trong 100 giờ, số giờ đèn ra màu khác lúc tiếng khỏe sạch; luật cho phép 10. Khoảng là từ thứ nhẹ nhất tới thứ nặng nhất trong năm thứ: gió lớn, đường xe, người nói và loa, máy nổ, mưa to.*

- **Vậy lỡ ồn một giờ thì sao?** Ghi lại. Ba trong năm thứ tiếng vượt mức cho phép dù chỉ lẫn vào một giờ. Ở trạm thì xóa đúng bản ấy trong thư mục `khoe`; trên trang thì bấm *Ghi lại tiếng khỏe*.
- **Cái mốc là chỗ yếu nhất của cách làm này.** Không có tiếng ồn nào, chỉ bỏ bớt một trong mười hai giờ mốc, đèn cũng đã đổi màu ở 9 trong 100 giờ. Tức là một phần tin nhầm đến từ việc mười hai giờ nào tình cờ được lấy làm mốc; đo đủ mọi cách lấy thì ra [câu 40](#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không).
- **Sao không đi tìm cách lấy mốc tốt hơn ngay?** Bốn tổ này đã xem quá nhiều lần để còn chọn được gì ([câu 16](#16-thử-nhiều-lần-thì-có-phải-chỉ-công-bố-lần-đẹp-nhất)). Cách lấy mốc nằm trong con số 0,81 đã công bố, nên nó chỉ đổi cùng mô hình kế tiếp, khi có tổ mới để chấm.
- **Đo thế nào.** Đọc lại điểm đã lưu của các vòng trước, không nghe thêm gì. Giờ ồn nằm liền nhau, thử đủ mọi chỗ trong mười hai giờ rồi lấy trung bình. Mỗi giờ nghe một phút nên bản sạch là 0,70, không phải 0,81 ([câu 24](#24-mỗi-giờ-ghi-bao-lâu-thì-đủ)). Luật lên GitHub trước khi chạy: commit [`ac4ffe8`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/ac4ffe8), 15:32 ngày 27/12/2026.
- **Một chỗ luật viết sót.** Luật nói "mười hai giờ đầu của mỗi tổ", mà tổ S5 mất chúa sau hai giờ. Tính riêng ba tổ có đủ mười hai giờ thì một giờ ồn làm sai 5 đến 14 trong 100 giờ: kết luận không đổi.

*Tự kiểm:* `python scripts/experiments/round35_few_noisy_hours.py` (không cần âm thanh, vài giây); bảng `round35_*.csv`.

### 40. Ghi tiếng khỏe vào hôm khác thì đèn có còn như vậy không?

**Không hẳn: hai lần ghi tiếng khỏe của cùng một tổ, mỗi lần đủ mười hai bản, cho đèn khác màu ở 36 trong 100 giờ.** Đây là giới hạn phải nhớ mỗi khi nhìn đèn. Đèn cho biết nên mở tổ nào trước; tổ có chuyện hay không thì phải mở ra nhìn.

| Số bản ghi tiếng khỏe | AUROC ở giữa | 90% số cách chọn | Hai lần ghi, đèn khác màu trong 100 giờ |
| ---: | ---: | ---: | ---: |
| 3 | 0,72 | 0,55–0,84 | 48 |
| 6 | 0,75 | 0,60–0,84 | 40 |
| **12, đang dùng** | **0,76** | **0,64–0,84** | **36** |

- **Vậy 0,81 có phải là may không?** Có phần may. Con số đã công bố dùng mười hai giờ đầu của mỗi tổ, đúng như người nuôi sẽ làm. Thử cả 66.330 cách lấy mười hai giờ khỏe liền nhau thì 79 trong 100 cách cho điểm thấp hơn. Nó vẫn nằm trong khoảng thường gặp, ở nửa trên.
- **Người nuôi làm gì với điều này?** Ghi đủ mười hai bản, mỗi giờ một bản. Trước đây trang, trạm và hướng dẫn cho bắt đầu từ ba bản. Luật viết trước nói: nếu ba bản sai nhiều hơn mười hai bản từ 5 giờ trở lên thì phải đổi lời; đo được 12. Nay dưới sáu bản thì trang và tin của trạm nói thẳng là đèn chưa chắc.
- **Vì sao khác nhau nhiều như vậy?** Điểm của từng giờ khỏe đã lên xuống 0,3 đến 0,5, trong khi vạch vàng chỉ cách mốc 0,12. Ở tổ S3, ban ngày cao hơn ban đêm 0,35, nên mốc ban ngày và mốc ban đêm là hai mốc khác nhau.
- **Sao không lấy mốc cả ngày đêm?** Hai tổ có đủ giờ để thử thì trả lời ngược nhau: với hai mươi bốn bản, S3 chỉ còn khác màu 7 trong 100 giờ, S1 vẫn 58. AUROC cũng không cao hơn (ở giữa 0,75). Chừng ấy không đủ để chọn, nên câu này để dành cho tổ mới. Luật đã viết sẵn, và một lệnh trả lời được từ chính cuốn sổ của trại ([thử máy ở một trại thật, mục 5](thu_o_trai.md#5-câu-hỏi-thứ-hai-tiếng-khỏe-ghi-bao-lâu-thì-vững)).
- **Sao máy không nói luôn đèn nào chắc, đèn nào không?** Nhóm đã thử, luật viết trước, và không đạt. Gọi một đèn là *chắc* khi điểm cách vạch hơn hai lần sai số của mốc. Trong những giờ được gọi là chắc, mốc khác vẫn đổi màu 15 trong 100 giờ (luật cho phép 10). Đèn đỏ *chắc* còn đúng ít hơn: 4 trong 11 giờ, so với 64 trong 100 giờ của đèn đỏ còn lại. Các giờ liền nhau kêu giống nhau, nên sai số tính theo công thức nhỏ hơn sai số thật. Vì vậy trang không gắn nhãn *chắc* cho đèn nào.
- **Đo thế nào.** Dùng điểm đã công bố, không nghe hay học lại gì. Mốc là các bản liền nhau bất kỳ lúc tổ còn khỏe, trừ khỏi trung bình 24 giờ. Màu đèn so ở các giờ sau đó, giữa hai mốc không chung bản nào. Tổ S5 chỉ có hai giờ khỏe nên luôn giữ hai giờ ấy. Luật lên GitHub trước khi chạy: commit [`be839bc`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/be839bc), 15:43 ngày 27/12/2026.

*Tự kiểm:* `python scripts/experiments/round36_other_healthy_hours.py` (chừng nửa phút) và `round37_firm_lamps.py`; bảng `round36_*.csv`, `round37_*.csv`.

### 41. Điểm của máy có phải là phần trăm chắc chắn không?

**Không, nên trang chỉ cho màu đèn, không ghi "chắc bao nhiêu phần trăm".** Nhóm có thử đổi điểm ngày sang phần trăm: học cách đổi ở ba tổ, đem chấm ở tổ thứ tư, lần lượt cả bốn tổ. Phần trăm ấy lệch với thực tế trung bình 13 điểm.

| Máy nói tổ có chuyện | Số giờ | Thật sự có chuyện, trong 100 giờ |
| --- | ---: | ---: |
| Dưới 30% | 379 | 2 |
| 30 đến 70% | 547 | 44 |
| 70 đến 90% | 127 | 76 |
| **Từ 90%** | **131** | **56** |

- **Chỗ máy chắc nhất lại đúng ít hơn chỗ máy chắc vừa.** Ở hàng cuối có 57 giờ sai thì 56 giờ là của tổ S4, trong bốn ngày đầu sau khi đàn đã nhận chúa mới. Chuyện đã qua nhưng tiếng chưa kịp trở lại như cũ, nên đèn còn đỏ thêm mấy ngày.
- **Điểm dùng được vào việc gì?** Xếp giờ nào lạ hơn giờ nào, rồi so với hai vạch. Đó cũng là điều duy nhất mà AUROC đo ([câu 1](#1-auroc-081-nghĩa-là-gì-sao-không-báo-độ-chính-xác)).
- **Phần trăm còn đổi theo trại.** Ở đây 35 trong 100 giờ được chấm là có chuyện. Trại bình thường ít hơn nhiều, nên cùng một điểm ở đó còn ít chắc hơn nữa ([câu 19](#19-thực-tế-sẽ-nhắc-nhầm-bao-nhiêu)). Muốn biết đèn đỏ ở trại mình đúng mấy lần thì mở tổ, ghi điều đã thấy; sổ tự đếm.
- **Chương trình có con số tên là `p_alarm`.** Mô hình cho ra số từ 0 đến 1 và mã nguồn gọi nó là xác suất theo thói quen của ngành. Đọc nó như một điểm, đừng đọc như phần trăm.

*Tự kiểm:* bảng `final_calibration.csv`, dòng `ece` trong [`final.json`](../reports/final.json); phép đổi là hàm `nested_probability` trong [`05_analysis.py`](../scripts/05_analysis.py).

### 42. Đổi micro, hay mua micro loại khác, thì đèn có còn đúng không?

**Thay micro cùng loại, đúng chỗ cũ: còn, không phải ghi lại tiếng khỏe. Đổi sang loại khác: không, phải ghi lại.** Trước đây hướng dẫn bảo đổi micro nào cũng ghi lại từ đầu. Lời đó do nhóm suy ra; nay đã thử bằng máy tính, và một nửa là thừa.

| Micro mới | Thay giữa chừng | Dùng từ đầu |
| --- | ---: | ---: |
| Cùng loại, năm chiếc khác nhau: chiếc ở giữa | **7** | 3 |
| Không nghe được tiếng dưới 100 Hz | 16 | 15 |
| Không nghe được tiếng dưới 200 Hz | 18 | 18 |
| Không nghe được tiếng dưới 300 Hz | 22 | 20 |
| Chỉ thu giọng nói, như tai nghe gọi điện | 20 | 18 |
| Nghe tiếng cao to hơn | 14 | 3 |
| Nghe tiếng cao nhỏ hơn | 23 | 8 |
| Tiếng quanh 2.500 Hz trội hẳn lên | 17 | 5 |
| Tiếng xì to | 17 | 11 |

*Trong 100 giờ, số giờ đèn ra màu khác lúc dùng micro cũ; luật cho phép 10.*

- **Micro hỏng thì thay thế nào?** Mua đúng loại đang dùng, gắn vào đúng chỗ cũ, rồi ghi tiếp. Trong năm chiếc dựng thử, một chiếc vẫn vượt mức (13), nên thay xong mà đèn đổi màu ngay thì nghi micro trước, rồi mới nghi tổ.
- **Đổi sang loại khác thì sao?** Cả tám loại đều vượt mức, nhẹ nhất cũng 14. Tiếng khỏe cũ do một cái tai khác nghe, nên phải lấy lại từ đầu như một tổ mới.
- **Vậy mua micro nào?** Loại đã ghi ra dữ liệu học là INMP441, 45.000 đồng. Mua loại khác thì xem tờ thông số: dải tần phải bắt đầu từ 70 Hz hay thấp hơn. Năm chiếc cùng loại ở trên bắt đầu từ 46 đến 74 Hz, và chiếc nào dùng từ đầu cũng ổn; loại bắt đầu từ 100 Hz thì không.
- **Bỏ tiếng trầm mà xếp hạng lại đúng hơn?** Đúng là vậy: AUROC 0,74 đến 0,77, còn micro cũ 0,70. Nhóm thấy điều này *sau* khi chạy, trên đúng bốn tổ đã xem quá nhiều lần, nên không đổi gì ([câu 16](#16-thử-nhiều-lần-thì-có-phải-chỉ-công-bố-lần-đẹp-nhất)). Muốn dùng thì phải viết luật trước, rồi thử trên tổ mới.
- **Đo thế nào.** Phút đầu của 1.222 bản ghi được coi như tiếng thật trong tổ, cho đi qua từng loại micro dựng bằng bộ lọc, rồi cộng tiếng xì của chính micro: nhỏ hơn tiếng ong 40 dB, loại xì to thì 25 dB. Phút để nguyên cho lại đúng 0,700 của [câu 29](#29-máy-ghi-tự-chỉnh-âm-lượng-thì-đèn-có-còn-đúng-không), nên lần chạy này được tính. Luật lên GitHub trước khi chạy: commit [`3050c9a`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/3050c9a), 19:57 ngày 27/12/2026.
- **Chưa biết.** Nhóm chưa từng đặt hai micro cạnh nhau trong một tổ thật. Micro thật còn méo tiếng và bắt nhiễu từ dây, những thứ không có ở đây. Dời micro sang chỗ khác trong tổ thì chưa thử, nên cứ ghi lại tiếng khỏe.

*Tự kiểm:* `python scripts/experiments/round38_another_microphone.py` (không cần âm thanh, đọc điểm đã lưu); bảng `round38_*.csv`.

### 43. Quay mật, dời trại, chia đàn, thay chúa thì đèn có còn dùng được không?

**Chưa đo được, nên trang chọn cách chắc: cho đèn nghỉ, hoặc lấy lại tiếng khỏe.** Dữ liệu không ghi giờ nào tổ bị quay mật hay chở đi. Nhưng một năm nuôi ong có đủ những việc ấy, và sau mỗi việc tiếng của tổ đổi vì lý do khác, không phải vì mất chúa.

| Vừa làm gì | Đèn | Vì sao |
| --- | --- | --- |
| Quay mật, cho ăn, thêm hay rút cầu, đặt thuốc trị ve | Nghỉ 24 giờ, rồi sáng lại như cũ | Đàn xáo động. Cho ăn đã được thấy là làm tiếng đổi, ở ong nội ([Yu và cộng sự 2023](https://doi.org/10.1007/s11356-022-23322-z), theo PubMed) |
| Thay chúa | Vẫn sáng, có thể đỏ; bảy ngày không ai bị giục | Đàn chưa nhận chúa kêu như lúc mất chúa: đó chính là điều mô hình đã học. Tiếng khỏe cũ giữ nguyên ([câu 28](#28-mở-tổ-thấy-khỏe-có-nên-lấy-tiếng-mới-làm-chuẩn-không)) |
| Dời trại, chia đàn, nhập đàn | Tắt, tới khi có tiếng khỏe mới | Chỗ khác, hoặc đàn khác: tiếng cũ không còn là của nó |

- **Người nuôi phải làm gì?** Bấm một lần, chọn cả trại, một khu hay một tổ. Trang và trạm tự làm phần còn lại, và tới ngày thì nhắc mở xem.
- **Dời trại bốn lần một năm thì có phải chép lại tệp bốn lần không?** Không. Mở tổ thấy chúa, bấm một nút trên điện thoại; mười hai bản ghi sau đó là tiếng khỏe mới. Lượt mở ấy người nuôi vẫn phải làm, vì chở đi là lúc dễ mất chúa.
- **Đang nghỉ mà tổ bỏ đi thì sao?** Vẫn báo ngay, vì so độ to không cần đèn. Trừ mấy ngày đầu sau khi dời: tiếng cũ đã bỏ nên chưa có gì để so, trang nói rõ là phải tự nhìn.
- **Cái giá.** Tổ mất chúa đúng hôm quay mật thì biết muộn thêm một ngày. Quay mười ngày một lần thì đèn nghỉ một phần mười thời gian.
- **Trang và trạm có nói khác nhau không?** Mỗi bên viết bằng một ngôn ngữ, nên một phép thử dựng 480 tổ có đủ kiểu sổ, đủ mọi việc theo thứ tự lộn xộn, rồi đòi hai bên xếp từng tổ vào cùng một nhóm.
- **Chưa biết.** Xáo động bao lâu thì yên: nhóm tìm trên PubMed ngày 28/12/2026 và không thấy ai đo bằng tiếng. 24 giờ là mượn luật sau mưa to ([câu 27](#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không)); ba ngày sau khi dời và bảy ngày sau khi chia là nhóm tự đặt. Từ nay sổ ghi giờ của từng việc, nên trại đầu tiên dùng thật sẽ trả lời được.

*Tự kiểm:* luật ở [`openings.py`](../src/beehive/openings.py) và [`book.js`](../web/static/book.js); [phép thử của trạm](../tests/test_works.py), phép thử hai bên giống nhau trong [`test_in_browser.py`](../tests/test_in_browser.py).

### 44. Sóng Wi-Fi của máy ghi có hại ong không?

**Chưa ai đo với chiếc máy này. Nghiên cứu sát nhất cho thấy phát lâu dài thì có hại một phần. Vì vậy máy chỉ bật sóng chừng một phút mỗi giờ, và không có Wi-Fi vẫn dùng được trọn vẹn.**

| Người ta đã thử gì | Thấy gì |
| --- | --- |
| Cho cả đàn sống cạnh nguồn phát 2,4 và 5,8 GHz, đúng dải của Wi-Fi ([Treder và cộng sự 2023](https://doi.org/10.1016/j.scitotenv.2023.165211)) | Ong đi kiếm ăn khó tìm đường về hơn. Con non và tuổi thọ ong thợ không đổi |
| Phát hai dải đó vào luống hoa, đếm ong ghé hoa, người đếm không biết lúc nào đang phát ([Treder và cộng sự 2025](https://doi.org/10.1016/j.envpol.2025.126836)) | Ong mật ghé như thường, ong nghệ ghé ít hơn |
| Để điện thoại đang phát, dải 900 MHz, cạnh con non của ong chúa suốt mười bốn ngày ([Odemer và Odemer 2019](https://doi.org/10.1016/j.scitotenv.2019.01.154)) | Chúa nở ít hơn. Con nào giao phối được thì đàn của nó phát triển bình thường |
| Gom các nghiên cứu trên côn trùng ([Thill và cộng sự 2024](https://doi.org/10.1515/reveh-2023-0072)) | Trong phòng thí nghiệm thì rõ là có tác động, ngoài trời mới thấy một phần |

Bốn bài trên tìm trên PubMed ngày 28/12/2026; nhóm mới đọc phần tóm tắt của chúng.

- **Máy này phát bao nhiêu?** Mỗi bản ghi nặng 9,6 MB, gửi chừng một phút rồi tắt sóng: tính ra, chưa đo trên bo thật. Lúc phát thì mạnh: chừng 7 V/m ở giữa thùng, tính cho mức mạnh nhất của bo là 0,1 W, cách 25 cm, coi như không có vách. Cạnh các trại ong ở Bỉ, sóng có sẵn trung bình chỉ 0,06 V/m ([Thielens và cộng sự 2020](https://doi.org/10.1038/s41598-019-56948-0), theo PubMed).
- **Ngại thì làm gì?** Bỏ bốn dòng Wi-Fi trong `may-ghi.txt`: máy không bật sóng lần nào. Lấy thẻ bằng tay, đèn vẫn chấm y như vậy.
- **Còn chiếc micro nằm trong tổ?** Nó chỉ nối dây, không phát sóng.
- **Chưa biết.** Một phút mỗi giờ có làm ong lạc đường hay không. Muốn biết thì kê hai dãy tổ giống nhau, tắt Wi-Fi của một dãy, rồi đếm ong đã đánh dấu bay về.

*Tự kiểm:* máy giả lập đòi sóng phải tắt trước mỗi lần ngủ, và không có dòng `wifi` thì sóng không bật lần nào: [`test_may_ghi.py`](../tests/test_may_ghi.py).
