# Bộ quy tắc: những việc không được làm

> **Mục tiêu:** mỗi sai lầm chỉ mắc một lần.\
> **Điểm nhấn:** 62 quy tắc, quy tắc nào cũng đến từ một lần làm sai hoặc một lần thử đã có số.

Đọc trước khi đổi bất cứ thứ gì trong khâu huấn luyện. "Lần N" là dòng N trong [nhật ký huấn luyện](../nhat_ky_huan_luyen.md#bảng-tổng); "vòng N" có chi tiết trong [nhật ký từng vòng](nhat_ky_chung_cat.md).

*Trong các mục trước chiều 26/12/2026, "loại máy ghi" là hai chiếc máy cùng một thiết kế ([câu 10 phần phản biện](../../docs/phan_bien.md#10-có-khi-nào-mô-hình-học-chiếc-micro)).*

## Đọc nhanh: tám quy tắc quan trọng nhất

> **Mục tiêu:** nếu chỉ nhớ tám điều thì nhớ tám điều này.\
> **Điểm nhấn:** bảy trong tám điều nói về cách chấm và cách quyết định, không phải về mô hình.

| Quy tắc | Nói gọn | Vì sao biết |
| --- | --- | --- |
| 1 | Không chia ngẫu nhiên | Ngẫu nhiên 0,97–1,00, tổ lạ 0,49–0,52 |
| 2 | Tách câu "mất chúa" khỏi câu "hồi phục" | Mô hình 0,86 thật ra chỉ nghe ra mùa |
| 4 | Chênh dưới 0,03 là nhiễu | Hai thước đo trên cùng bốn tổ lệch nhau nhiều hơn thế |
| 5 | Viết luật trước khi thấy số | Vòng 15: luật nằm trên GitHub trước khi có điểm |
| 6 | Không đưa cảm biến vào mô hình | Ngẫu nhiên 1,00, tổ và đợt lạ 0,38 |
| 39 | Hai tổ mất chúa cùng ngày là *một* sự kiện | Giữ riêng tổ 0,81, giữ riêng cả đợt 0,59 |
| 40 | Chưa có 5 lần mất chúa mới thì chưa đổi mô hình | Bốn tổ không phân biệt được hai mô hình |
| 45 | Đẹp nhất trên bốn tổ không có nghĩa là tốt nhất | 0,84 trên bốn tổ, 0,47 ở trại mới |

## A. Chấm điểm

> **Mục tiêu:** con số nói đúng điều người đọc nghĩ nó nói.\
> **Điểm nhấn:** chỉ tin số trên tổ, máy ghi hoặc trại mà mô hình chưa từng nghe.

- **1. Không chấm bằng cách chia ngẫu nhiên.** Lần 1: độ đúng 0,82 khi chia ngẫu nhiên, 0/35 khi để riêng phiên ghi. Lần 2: ngẫu nhiên 0,97 đến 1,00, tổ chưa nghe 0,49 đến 0,52. Chỉ tin số trên tổ, máy ghi hoặc trại chưa nghe.
- **2. Không gộp "chúa cũ" và "chúa mới đã nhận" thành một câu hỏi.** Lần 9: mô hình đạt 0,86 nhờ phân biệt đầu mùa với cuối mùa (0,88), còn câu "mất chúa" chỉ 0,58. Luôn báo riêng `loss` (status 0 so với 1+2) và `recovery` (status 3 so với 1+2), lấy số thấp hơn.
- **3. Không báo một con số mà không nói nó đo ở thiết lập nào.** Lần 27 và 29: cùng một mô hình ra 0,81 (đoạn 1 phút, mốc, 24 giờ) và 0,49 (đơn vị 10 giây). Mọi so sánh phải chạy lại mô hình đối chứng trong đúng thiết lập đó.
- **4. Không coi chênh lệch dưới 0,03 là cải thiện.** Lần 27: hai thước đo trên cùng 4 tổ lệch nhau nhiều hơn khoảng cách giữa các mô hình.
- **5. Không đổi luật quyết định sau khi thấy số.** Ngưỡng nhận hay bỏ phải ghi trong đầu tệp script trước khi chạy (lần 29 và vòng 7 làm đúng cách này).

## B. Dữ liệu

> **Mục tiêu:** không học nhầm lịch thí nghiệm, không dùng sai phép.\
> **Điểm nhấn:** một nguồn chỉ dùng được khi có mã tổ, ngày ghi, và cùng một tổ ở cả hai trạng thái.

- **6. Không đưa nhiệt độ, độ ẩm, áp suất vào mô hình.** Lần 3: ngẫu nhiên 1,00, tổ và đợt chưa nghe 0,38. Chúng đi theo lịch thí nghiệm.
- **7. Không thêm tổ mà mỗi trạng thái chỉ có một ngày.** Lần 20: thêm NU-Hive làm giảm điểm, một tổ đảo chiều (0,34), vì nhãn trùng với ngày.
- **8. Không huấn luyện trên bộ Bulić.** Bộ này không ghi giấy phép và là trại ngoài duy nhất để chấm. Dùng nó để học, kể cả không nhãn, là mất luôn phép thử ngoài.
- **9. Không dùng bộ dữ liệu giấy phép phi thương mại (MSPB) cho sản phẩm.**
- **30. Không tải hay ghép một bộ dữ liệu mới khi chưa biết nó có mã tổ, ngày ghi, và cùng một tổ ở cả hai trạng thái trong nhiều ngày.** Thiếu một trong ba thứ là rơi vào quy tắc 1 hoặc 7.

## C. Đặc trưng và mô hình

> **Mục tiêu:** giữ lại thứ mang được sang tổ khác và máy ghi khác.\
> **Điểm nhấn:** độ dao động của âm thanh, không phải màu âm; mốc trừ ở mức điểm, không phải ở mức đặc trưng.

- **10. Không dùng họ đặc trưng màu âm (acoustic) cho mô hình xuất, cũng không cho làm thầy.** Lần 6: gặp máy ghi lạ thì đảo chiều, 0,24 đến 0,30 ở bốn trong năm mô hình.
- **11. Không chuẩn hóa hay trừ mốc ở mức đặc trưng.** Lần 8, 24: xếp hạng trong tổ từ 0,651 xuống 0,573. Mốc chỉ trừ ở mức điểm.
- **12. Không thử lại mạng sâu hay biểu diễn học sẵn cỡ lớn khi mới có 4 tổ.** Lần 4: 0,45. Lần 5: CNN14 với LightGBM không hơn đặc trưng tự làm mà nặng 327 MB. Lần 40, 41: CNN14 với rừng ngẫu nhiên hơn trên bốn tổ nhưng rơi về 0,47 ở trại mới.
- **13. Không mở rộng tìm kiếm mô hình hay siêu tham số.** Lần 12: 41 phương án cho câu mất chúa 0,71, thấp hơn 24 phương án (0,76). Chọn giữa nhiều thứ trên 3 tổ là chọn may.
- **14. Không kết luận từ một đoạn ghi lẻ, không bỏ mốc.** Lần 15: 0,57. Lần 18: ở trại mới mức tuyệt đối lệch hẳn, mọi phiên quanh 0,7.
- **15. Không đổi cách gộp điểm theo giờ, không đổi mục tiêu học.** Lần 25, 28: không hơn.
- **29. Không dùng độ to (dB) làm dấu hiệu mất chúa, kể cả sau khi trừ mốc của tổ.** Vòng 9: câu mất chúa 0,505 (độ to chung) và 0,451 (dải thấp); chỉ một trong ba tổ to lên. Kết quả trung bình của một bài trên hàng nghìn tổ không tự động đúng cho từng tổ theo thời gian.
- **33. Không gọi họ đặc trưng motion là "bất biến với máy ghi".** Vòng 10 đo được: qua một máy ghi giả lập, mỗi đặc trưng lệch trung vị 0,36 độ lệch chuẩn. Nó chỉ bất biến với đáp ứng tần số cố định, không bất biến với nhiễu nền và cắt đỉnh.

## D. Chưng cất và ghép mô hình

> **Mục tiêu:** chỉ dạy lại thứ mà "thầy" thật sự biết.\
> **Điểm nhấn:** trên tổ lạ, thầy chỉ đúng 0,58 đến 0,60 ở mức đoạn ghi, nên không có gì để dạy.

- **16. Thầy không được nghe tổ đem chấm.** Thầy được huấn luyện lại trong từng lượt, chỉ trên các tổ huấn luyện của lượt đó. Vi phạm điều này là vi phạm quy tắc 1 qua đường vòng.
- **17. Không lấy nhãn mềm từ thầy chấm lại chính dữ liệu thầy đã học mà coi đó là kiến thức mới.** Xem số của kiểu `in` trong nhật ký chưng cất. Nhãn mềm phải do thầy chấm trên tổ thầy chưa nghe.
- **18. Không chọn "phương án chưng cất tốt nhất" trong một bảng nhiều phương án rồi đem xuất.** Chỉ phương án chính khai báo trước mới được nhận; phương án phụ vượt ngưỡng chỉ là tín hiệu, phải xác nhận ở vòng sau (theo quy tắc 13).
- **19. Không chưng cất khi thầy không hơn trò ở đúng phép thử cần cải thiện.** Trước khi dạy trò, chấm thầy như một mô hình; thầy thua thì dừng.
- **20. Không dùng thầy có họ đặc trưng đã biết là đảo chiều** (quy tắc 10): trò sẽ học luôn cái đảo chiều.
- **21. Không trộn nhãn mềm của thầy chấm tổ lạ vào nhãn huấn luyện.** Vòng 7: nhãn `oof` chỉ xếp đúng 0,58 đến 0,60 trong tổ; trò tụt câu mất chúa (máy lạ 0,605 xuống 0,50 đến 0,58) và chỉ tăng câu hồi phục, tức là học lại bẫy mùa của quy tắc 2.
- **22. Không đổi trò sang học 2 lớp "có vấn đề hay không".** Vòng 7, đối chứng C1: robust 0,553 so với 0,605 của công thức 3 trạng thái, dù chưa chưng cất gì. Trò phải giữ đúng mục tiêu và cách cân lớp của công thức đang xuất, nếu không sẽ không tách được lỗi do đường trò với lỗi do chưng cất.
- **23. Không mong trò lấy được lợi thế nằm ở đặc trưng mà trò không có.** Vòng 7: thầy `big` (có CNN14) đạt 0,675 trên máy lạ, trò chỉ nghe motion đạt 0,50 đến 0,56.
- **24. Không coi con số của thầy `big` (0,675) là kết quả.** Nó là quan sát ngoài luật, một hạt giống; phải qua một vòng khai báo riêng (quy tắc 5, 18). Vòng 8 đã làm đúng việc đó và **không** xác nhận được nó.
- **25. Luôn có đối chứng "đường trò, nhãn cứng" (C1) bên cạnh đối chứng công thức đang xuất (C0).** Không có C1 thì vòng 7 đã quy nhầm 0,05 cho chưng cất.
- **26. Không đưa CNN14 (hay biểu diễn học sẵn tương tự) vào mô hình xuất hoặc làm thầy.** Vòng 8: tập hợp có CNN14 hơn 0,07 trên SBCM nhưng ở trại ngoài Bulić chỉ 0,519 so với 0,660; riêng các thành viên CNN14 đảo chiều (0,38 đến 0,41). Lần 41 cho cùng kết luận ở một trại khác: 0,47 ở Montréal.
- **27. Không coi phép thử "máy ghi chưa nghe" của SBCM là đủ.** Nó chỉ có hai loại máy của cùng một thí nghiệm. Mọi lần đổi mô hình phải qua trại ngoài (Bulić); vòng 8 qua được SBCM mà hỏng ở trại ngoài.
- **28. Không nhận một mức tăng dồn vào một tổ.** Vòng 8: toàn bộ +0,07 đến từ tổ S3; lấy mẫu lại theo ngày chỉ hơn trong 83,7% số lần. Phải xem từng tổ và khoảng tin cậy của hiệu, không chỉ số trung bình.
- **31. Không chạy lại một vòng suýt qua với luật nới ra, thêm bản sao hay chỉnh tham số cho đến khi qua.** Vòng 10 qua 4 trong 5 điều kiện (robust 0,700 so với 0,605) nhưng bootstrap chỉ 82%. Chạy lại đến khi qua là chọn theo nhiễu. Chỉ chạy lại khi có dữ liệu mới, với đúng luật cũ.
- **32. Không coi một mức tăng trên "máy ghi lạ" của SBCM là đã chữa được máy lạ khi Bulić không tăng.** Vòng 10: SBCM máy lạ +0,095, Bulić −0,008.

## E. Bộ chấm và so với bài đã công bố

> **Mục tiêu:** biết phép đo phân biệt được gì trước khi tin nó.\
> **Điểm nhấn:** với bốn tổ, một mức tăng thật phải cỡ 0,15 mới thấy được.

- **34. Không học từ nhãn giả khi chưa đo thầy đúng bao nhiêu trên chính nguồn đó.** Vòng 11: nhãn thầy chấm cho NU-Hive đúng 48,6%, ngang tung đồng xu; trò một lượt +0,012 trên Bulić, không đạt. Các bài về tự học (tài liệu mục 18) cùng nói: thầy phải đúng rõ hơn may rủi trên nguồn mới thì trò mới có gì để học.
- **35. Không dùng Bulić để phân xử giữa hai mô hình.** Vòng 12: chỉ có hai cặp phiên so sạch (cùng tổ, cùng máy ghi, cùng vị trí, khác trạng thái), 0,730 và 0,636, mỗi cặp nhiễu khoảng ±0,1 ngay cả khi coi các tệp độc lập. Khi máy ghi chuyển sang vị trí kia mà trạng thái không đổi, điểm đã tách 0,874 (một nhóm ba phiên; cặp cùng trạng thái sạch duy nhất là 0,425); 79% số tệp của máy esp32-03 là phiên mất chúa, ở hai máy kia 13 đến 14%; tài liệu không ghi đàn đã mất chúa bao lâu; và bảng phiên không đọc được thành một nửa tổ cố định. Nhiễu của hiệu hai mô hình chấm trên cùng tệp thì chưa đo, và vị trí, máy ghi đi cùng nhãn, nên không chênh lệch nào từng đọc trên Bulić (0,008 đến 0,14) là bằng chứng mô hình này phát hiện mất chúa tốt hơn mô hình kia. Bulić chỉ còn là phép thử khói: bắt được mô hình sụp hẳn (hai cặp sạch rơi dưới 0,5), không đo được mô hình nào tốt hơn.
- **36. Không chạy một vòng mới khi chưa tính bộ chấm phân biệt được mức tăng nào.** Vòng 12: độ lệch chuẩn của "câu yếu nhất" khi lấy mẫu lại theo ngày là 0,073 (tổ lạ) và 0,113 (máy lạ); chênh lệch giữa hai mô hình có độ lệch khoảng 0,07, nên luật 90% chỉ nhận được mức tăng thật cỡ +0,15. Ghi khoảng tin cậy bên cạnh mọi con số chính.
- **37. Không đặt con số của sản phẩm cạnh con số của bài báo khi hai bên chấm khác cách.** Vòng 12: cùng một bộ dự đoán, tổ lạ, cho 0,574 khi chấm từng đoạn 1 phút, 0,601 từng bản ghi một giờ, 0,662 sau khi trừ mốc của tổ và 0,816 sau khi gộp 24 giờ. Các bài chấm từng đoạn hoặc từng tệp, không mốc (Bee Together: đoạn 2 giây, độ đúng); so với họ phải dùng 0,57 đến 0,60 (đoạn 1 phút đến bản ghi một giờ), không phải 0,82.
- **38. Không gạch một nguồn dữ liệu khi chưa liệt kê hết nội dung của nó.** Lần 19 ghi "TBON trùng NU-Hive"; vòng 12 liệt kê lại kho thì thấy thêm ba lát ngày của tổ N3 và bốn tổ OSBH (một tổ chỉ có 1 đơn vị). Với Bulić cũng vậy: phải đọc bảng phiên trước khi dùng nó làm trọng tài.
- **39. Không coi ngày-tổ là bằng chứng độc lập về sự kiện mất chúa.** Vòng 14: 4 tổ SBCM chỉ là 2 ngày lấy chúa, mỗi ngày hai tổ. Để riêng tổ thì tổ cùng ngày vẫn ở lúc học (0,81); để riêng cả đợt thì 0,59 và p = 0,12 so với dịch thời điểm. Từ nay mọi vòng phải báo cả ba phép thử: để riêng tổ, để riêng loại máy ghi, để riêng cả đợt.
- **40. Không đưa ứng viên nào vào luật nhận mô hình khi trọng tài vẫn là SBCM và Bulić, cho tới khi có ít nhất 5 lần mất chúa độc lập mới, có ngày.** Một lần = một ngày mất chúa ở một trại; nhiều tổ đổi cùng ngày cùng trại tính là một. Lý do số học: với độ lệch 0,07 của chênh lệch cặp, một ứng viên tốt thật +0,05 chỉ qua luật cũ 28% số lần, ứng viên vô dụng qua 10%; nếu cứ năm ứng viên mới có một ứng viên tốt thật, một lần "qua" đúng là thật chỉ khoảng 4 trên 10 (nếu một nửa là tốt thì khoảng 7 trên 10). Đường nhận về sau (ghi trước ở vòng 14): thắng một sự kiện khi AUROC mất chúa trong tổ hơn mô hình đang xuất quá 0,01; nhận nếu 5 sự kiện đầu đều thắng, hoặc ít nhất 7 trên 9, và chủ dự án đồng ý. Khi ứng viên không hơn gì, đường này vẫn để lọt khoảng 10% (51/512 nếu mỗi sự kiện là tung đồng xu); cái hơn luật cũ là mỗi sự kiện độc lập và có ngày.
- **41. Không đọc đường "thêm tổ thì tăng" thành "thêm tổ ở đâu cũng tăng".** Vòng 14: tổ cùng loại máy ghi +0,17, tổ cùng đợt +0,10, tổ không liên quan +0,02 (chỉ 4 trên 12 lần tăng). Tổ mới ở trại khác có giá trị lớn nhất khi làm trọng tài, không chắc khi làm dữ liệu học.
- **42. Không dùng một nguồn trước khi đọc chú thích đi kèm của chính nó.** Vòng 13: bảng `TBON.h5` trong kho Bee Together đánh dấu 3.458 trên 13.792 đoạn là "không có tiếng ong"; bộ đệm đầu tiên giữ chúng, 436 trên 2.151 đơn vị, trong đó 38% lớp "có chúa" của tổ N3 ngày 20/7. Mọi số TBON trước khi dựng lại đều hỏng.
- **43. Không mở tệp tải về bằng trình đọc pickle không giới hạn.** `pd.read_hdf` mở khối chữ của một kho HDF bằng pickle, tức là chạy được mã trong tệp. Tệp tải về được đọc bằng h5py, và khối pickle chỉ được mở bằng trình đọc chỉ cho phép lớp mảng của numpy (`tbon_bee_table.py`, kết quả trùng từng dòng với lần đọc cũ).
- **44. Không để một cột bằng 0 theo cách tính trong bộ đặc trưng.** MFCC c0 sau khi trừ mức bằng 0, chỉ còn nhiễu làm tròn (độ lệch chuẩn cỡ 1e-6); StandardScaler phóng nó thành cột phương sai 1, và nhiễu đó khác theo máy ghi. Vòng 13 đã bỏ nó khỏi công thức SVM. Công thức đang xuất vẫn chứa `spread:mfcc_mean_0`: lần 39 đo được ảnh hưởng nhiều nhất 0,012, dưới mức nhiễu, nên không đổi mô hình chỉ vì điều này; bỏ cột đó khi có phiên bản đặc trưng sau.
- **45. Không gọi một mô hình là "tốt nhất" khi mới xem nó trên bốn tổ này.** Lần 40 và 41: CNN14 với rừng ngẫu nhiên hơn mô hình phát hành ở cả ba phép thử (0,84 / 0,77 / 0,80 so với 0,81 / 0,69 / 0,59), rồi ở trại mới chỉ đạt 0,47, dưới mức đoán mò. Thứ hạng trên bốn tổ không mang được sang nơi khác.
- **46. Không bỏ một mô hình khi chưa chấm nó bằng thước đo của sản phẩm.** Lần 5 và 10 chấm từng bản ghi, không mốc, nên bỏ sót một ứng viên suốt hai tuần. Mọi mô hình đem ra so phải có đủ ba phép thử, hai câu hỏi và câu kiểm mùa, trong cùng một bảng (`season_check.csv`).
- **47. Không học trên một bộ dữ liệu khi chưa tìm đoạn lặp trong đó.** Lần 42: 1.135 trong 7.100 phút của SBCM là một đoạn 4,2 giây lặp lại, lỗi có sẵn từ nguồn, lọt qua 41 lần thử vì không ai nhìn phổ của phút cuối. Trước khi học: tính tự tương quan của từng tệp, và xem những tệp mà các đoạn 5 giây giống hệt nhau.
- **48. Không khuyên người dùng làm khác cách đã đo khi chưa đo cách đó.** Lần 44: hướng dẫn bảo "mỗi giờ ghi một phút", trong khi mọi con số đo trên khoảng năm phút mỗi giờ. Đo ra thì một phút chỉ được 0,74 và đỏ nhầm 18 thay vì 13 trong 100 giờ. Trước khi viết một lời khuyên về cách ghi (bao lâu, mấy bản, loại tệp, đặt ở đâu): tìm bảng số đứng sau nó; không có thì đo, hoặc viết rõ là chưa đo.
- **49. Không tin một điểm khi chưa dịch bản ghi đi vài giây rồi chấm lại.** Lần 45: cùng một phút, bắt đầu muộn vài giây thì điểm nhảy 0,18 (trung vị), và với mỗi giờ một phút thì 18% số giờ đổi màu đèn. Một phần vì bản ghi nào của SBCM cũng mở đầu bằng 0,4 giây tiếng bật máy, lọt qua 44 lần thử vì ai cũng nhìn phổ của cả phút. Trước khi học: nghe riêng giây đầu và giây cuối của tệp. Trước khi công bố một phép đo độ bền: phải có cả phép dịch thời gian.
- **50. Không đưa lên trang một nút đổi cách máy so khi chưa cho nút đó chạy lại trên sổ có ngày mất chúa.** Lần 47: trang mời người nuôi lấy tiếng 24 giờ qua làm tiếng lúc khỏe mới mỗi khi mở tổ thấy ổn. Nghe hợp lý, nên không ai đo. Chạy lại thì giờ có vấn đề mà đèn sáng tụt từ 271 xuống 219 trong 417. Mô hình được canh rất chặt, còn thứ làm đổi mốc của nó thì lọt qua. Trước khi thêm một nút, một lời mời hay một cách tự động đổi mốc, đổi vạch, đổi số bản ghi: viết luật, cho bốn tổ chạy lại từng giờ, đếm cả nhắc nhầm lẫn bỏ sót.
- **51. Không để một nhãn do người định đứng yên mà không dời thử.** Lần 50: giờ "đàn đã nhận chúa" do người xem phim ghi, mỗi ngày một lần. Dời muộn hơn một ngày thì 0,81 còn 0,76, học lại còn 0,63; dời sớm hơn thì không đổi, vì bộ dữ liệu bỏ trống hơn một ngày ngay trước giờ đó, chuyện mà 49 lần thử không ai thấy. Với mỗi nhãn do người định: dời nó đúng bằng độ sai đã biết, chấm lại và học lại, ghi mức đổi cạnh điểm; rồi xem quanh mốc đó có thiếu bản ghi không.
- **52. Không khoe một cách làm chọn ra sau khi đã nhìn mọi tổ.** Lần 52: một con số đơn giản được 0,86 trên cả bốn tổ, hơn cả mô hình. Lần 53: chọn lại mà không nhìn tổ đem chấm thì còn 0,67; riêng việc nhìn trước đã thổi điểm lên 0,19. Thấy một cách đơn giản đẹp bất ngờ thì kê ra cả họ những cách tương tự, chọn trong họ đó trên các tổ còn lại, chấm tổ để riêng, rồi mới nói tới nó. Để nhớ vì sao: chọn trong 24 cột nhiễu ngẫu nhiên, trên bốn tổ này, một phần hai mươi số lần được từ 0,77 trở lên.
- **53. Không bỏ một bản ghi ra khỏi phép tính mà không kể rằng nó đã tới.** Lần 54: bản nào không nghe thấy ong thì trạm bỏ ra, đúng luật, nhưng không nói. Đàn bốc bay xong, trạm nhắn "không có bản ghi, xem lại pin", còn trang thì vẫn để đèn xanh của ba hôm trước. Mỗi chỗ lọc dữ liệu phải trả lời được ba câu: bỏ bao nhiêu, vì sao bỏ, và người nuôi thấy gì khi *mọi* bản đều bị bỏ.
- **54. Giống vật nào máy chưa nghe thì không thắp đèn cho giống đó.** Lần 55: kéo tiếng ong ngoại lên cao như ong nội thì đèn đổi màu ở 27 trong 100 giờ, trong khi trang vẫn thắp đèn cho mọi tổ và chỉ nhắc "ong nội chưa đo" ở một dòng chữ nhỏ. Điều kiện để dùng được phải nằm trong cách sản phẩm chạy, không nằm trong chú thích.
- **55. Xem số của bản giữ nguyên trước, rồi mới xem số của bản đem thử.** Lần 55, lần chạy đầu: bản giữ nguyên chỉ được 0,59 trong khi vòng 25 cùng phút đó được 0,70. Hóa ra chương trình đang đọc một tệp âm thanh gần như trống. Bản đối chứng không ra lại được con số đã biết thì mọi con số bên cạnh đều bỏ.
- **56. Tính tiền một cách làm thì tính cả bước chân của người đi làm.** Lần 56: chia một hộp máy cho hai tổ thì tiền mạch giảm gần nửa, nhưng cách một ngày lại phải ra dời hộp, nên công đỡ được mất gần hết. Khi so hai cách, để cạnh nhau cả ba thứ: tiền, công, và cái bị lỡ. Cách rẻ mà lặng lẽ bỏ lỡ 29 trong 100 lần thì phải nói con số 29 ngay cạnh giá.
- **57. Thứ làm đèn sai mà máy không tự biết thì phải thành một bước trong việc thường làm.** Lần 57: lưới micro bị keo bịt còn một trong hai mươi lỗ thì đèn đổi màu ở 47 trong 100 giờ, và dấu hiệu đem thử không bắt được. Trước đó lời dặn cạo lưới chỉ nằm trong bảng xử lý sự cố, tức là chỉ được đọc khi đã có chuyện. Với mỗi điều kiện như vậy, hỏi: người nuôi sẽ làm việc này lúc nào, và lúc đó có gì nhắc không?
- **58. Canh cái mốc kỹ hơn canh số đo hằng ngày.** Lần 58: cùng một tiếng máy nổ, lẫn vào sáu giờ của một ngày thì đèn sai ở 21 trong 100 giờ, lẫn vào tiếng lúc khỏe thì 74. Mốc sai thì mọi phép so về sau đều sai theo, mà nhìn đèn không ai biết. Với mọi thứ làm bẩn được bản ghi, thử riêng trường hợp nó rơi đúng vào lúc lấy mốc, rồi viết điều kiện lấy mốc ra thành việc phải làm.
- **59. Đếm từng tổ trước khi viết luật.** Lần 59: luật viết "mười hai giờ đầu của mỗi tổ", trong khi tổ S5 mất chúa sau hai giờ, điều đã ghi sẵn trong mã và trong câu 8 phần phản biện. Lần chạy vẫn giữ nguyên, bảng tính riêng ba tổ đủ giờ để bên cạnh, và lần này kết luận không đổi. Trước khi viết con số nào vào luật, in ra mỗi tổ có bao nhiêu bản, bao nhiêu giờ, bao nhiêu lần đổi trạng thái.
- **60. Con số nào tựa vào một lựa chọn "đầu tiên" thì đem mọi lựa chọn cùng loại ra thử, rồi hãy công bố.** Lần 60: 0,81 dùng mười hai giờ đầu của mỗi tổ. Thử mọi mười hai giờ khỏe khác thì ở giữa là 0,76, và 79 trong 100 cách thấp hơn con số đã công bố suốt mười chín ngày. Con số cũ không sai, nhưng đứng một mình thì đẹp hơn sự thật. Kể kèm con số giữa và khoảng của nó.
- **61. Đừng lấy sai số chuẩn của những giờ liền nhau làm thước đo độ chắc.** Lần 61: hai lần sai số chuẩn của mười hai giờ mốc đáng lẽ giữ được chừng 95% theo sách, mà mốc khác vẫn đổi màu 15 trong 100 giờ được gọi là chắc. Giờ này giống giờ kế bên, nên mười hai bản không phải mười hai lần đo độc lập. Muốn nói "chắc" thì đo thẳng: ghi lại lần khác xem có ra như cũ không.
- **62. Lời khuyên bắt người nuôi tốn công thì phải có số, kể cả khi nghe hiển nhiên.** Lần 62: hướng dẫn bảo đổi micro nào cũng mở tổ, ghi lại tiếng khỏe từ đầu, vì "một cái tai khác" nghe rất có lý. Đo ra là hai chuyện khác nhau: thay đúng loại thì đèn chỉ lệch 7 trong 100 giờ và không phải làm gì, đổi loại thì lệch 14 đến 23 và phải làm. Trước khi viết "phải làm lại", hỏi: tốn của họ bao nhiêu công, và số nào nói là phải.

**Đọc lại các quy tắc 26, 27 và 32.** Lý do của quy tắc 26, 27 và 32 dựa một phần vào chênh lệch trên Bulić, mà vòng 12 cho thấy nằm trong nhiễu của bộ đó. Các quyết định vẫn giữ, vì vòng 8 và vòng 10 cũng đã hỏng điều kiện lấy mẫu lại trên SBCM (83,7% và 82%, cần 90%), nhưng câu "hỏng ở trại ngoài" trong ba quy tắc đó chỉ còn là quan sát, không phải bằng chứng. Riêng quy tắc 27 đổi vế sau: mọi lần đổi mô hình vẫn phải qua một trại ngoài, nhưng Bulić chỉ dùng được làm phép thử khói (không sụp xuống dưới 0,5); trại ngoài dùng để phân xử phải có cùng tổ ở hai trạng thái qua nhiều ngày (quy tắc 30), như UrBAN.

## F. Cách làm việc

> **Mục tiêu:** người đọc sau dựng lại được mọi quyết định chỉ bằng tệp trong kho.\
> **Điểm nhấn:** lần hỏng là thứ đáng ghi nhất.

- **Không chạy lại thứ đã có trong nhật ký.** Tra bảng tổng trước.
- **Không đổi mô hình đang phát hành khi luật đặt trước chưa đạt**, kể cả khi con số trông đẹp hơn.
- **Không để một lần thử không có dòng trong nhật ký**, kể cả lần hỏng.
- **Không sửa lặng lẽ một con số đã công bố.** Ghi vào mục đính chính: cũ, mới, lấy từ đâu.
- **Không chạy quá 3 tiến trình CPU và 1 tiến trình GPU** trên máy dùng chung.

Cách người khác làm chưng cất và chấm tổ lạ: [ghi chú tài liệu](tai_lieu.md).
