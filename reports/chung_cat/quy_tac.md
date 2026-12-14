# Quy tắc: những việc không được làm

Mỗi quy tắc đến từ một lần làm sai hoặc một lần thử đã có số. Đọc tệp này **trước** khi đổi bất cứ thứ gì trong khâu huấn luyện. Khi một lần thử mới hỏng, thêm một quy tắc vào đây, ghi rõ lần nào và số nào.

"Lần N" là dòng N trong [nhật ký huấn luyện](../nhat_ky_huan_luyen.md). Cách người khác làm chưng cất: [tai_lieu.md](tai_lieu.md). Các lần thử chưng cất: [nhat_ky_chung_cat.md](nhat_ky_chung_cat.md).

## A. Chấm điểm

1. **Không chấm bằng cách chia ngẫu nhiên.** Lần 1: độ đúng 0,82 khi chia ngẫu nhiên, 0/35 khi để riêng phiên ghi. Lần 2: ngẫu nhiên 0,97 đến 1,00, tổ chưa nghe 0,49 đến 0,52. Chỉ tin số trên tổ, máy ghi hoặc trại chưa nghe.
2. **Không gộp "chúa cũ" và "chúa mới đã nhận" thành một câu hỏi.** Lần 9: mô hình đạt 0,86 nhờ phân biệt đầu mùa với cuối mùa, còn câu "mất chúa" chỉ 0,53. Luôn báo riêng `loss` (status 0 so với 1+2) và `recovery` (status 3 so với 1+2), lấy số thấp hơn.
3. **Không báo một con số mà không nói nó đo ở thiết lập nào.** Lần 27 và 29: cùng một mô hình ra 0,81 (đoạn 1 phút, mốc, 24 giờ) và 0,49 (đơn vị 10 giây). Mọi so sánh phải chạy lại mô hình đối chứng trong đúng thiết lập đó.
4. **Không coi chênh lệch dưới 0,03 là cải thiện.** Lần 27: hai thước đo trên cùng 4 tổ lệch nhau nhiều hơn khoảng cách giữa các mô hình.
5. **Không đổi luật quyết định sau khi thấy số.** Ngưỡng nhận hay bỏ phải ghi trong đầu tệp script trước khi chạy (lần 29 và vòng 7 làm đúng cách này).

## B. Dữ liệu

6. **Không đưa nhiệt độ, độ ẩm, áp suất vào mô hình.** Lần 3: ngẫu nhiên 1,00, tổ và đợt chưa nghe 0,38. Chúng đi theo lịch thí nghiệm.
7. **Không thêm tổ mà mỗi trạng thái chỉ có một ngày.** Lần 20: thêm NU-Hive làm giảm điểm, một tổ đảo chiều (0,34), vì nhãn trùng với ngày.
8. **Không huấn luyện trên bộ Bulić.** Bộ này không ghi giấy phép và là trại ngoài duy nhất để chấm. Dùng nó để học, kể cả không nhãn, là mất luôn phép thử ngoài.
9. **Không dùng bộ dữ liệu giấy phép phi thương mại (MSPB) cho sản phẩm.**

## C. Đặc trưng và mô hình

10. **Không dùng họ đặc trưng màu âm (acoustic) cho mô hình xuất, cũng không cho làm thầy.** Lần 6: máy ghi lạ đảo chiều 0,15 đến 0,33.
11. **Không chuẩn hoá hay trừ mốc ở mức đặc trưng.** Lần 8, 24: xếp hạng trong tổ từ 0,651 xuống 0,573. Mốc chỉ trừ ở mức điểm.
12. **Không thử lại mạng sâu hay biểu diễn học sẵn cỡ lớn khi mới có 4 tổ.** Lần 4: 0,45. Lần 5: không hơn đặc trưng tự làm mà nặng 327 MB.
13. **Không mở rộng tìm kiếm mô hình hay siêu tham số.** Lần 12: 41 phương án cho câu mất chúa 0,71, thấp hơn 24 phương án (0,76). Chọn giữa nhiều thứ trên 3 tổ là chọn may.
14. **Không kết luận từ một đoạn ghi lẻ, không bỏ mốc.** Lần 15: 0,57. Lần 18: ở trại mới mức tuyệt đối lệch hẳn, mọi phiên quanh 0,7.
15. **Không đổi cách gộp điểm theo giờ, không đổi mục tiêu học.** Lần 25, 28: không hơn.

## D. Chưng cất

16. **Thầy không được nghe tổ đem chấm.** Thầy được huấn luyện lại trong từng lượt, chỉ trên các tổ huấn luyện của lượt đó. Vi phạm điều này là vi phạm quy tắc 1 qua đường vòng.
17. **Không lấy nhãn mềm từ thầy chấm lại chính dữ liệu thầy đã học mà coi đó là kiến thức mới.** Xem số của kiểu `in` trong nhật ký chưng cất. Nhãn mềm phải do thầy chấm trên tổ thầy chưa nghe.
18. **Không chọn "phương án chưng cất tốt nhất" trong một bảng nhiều phương án rồi đem xuất.** Chỉ phương án chính khai báo trước mới được nhận; phương án phụ vượt ngưỡng chỉ là tín hiệu, phải xác nhận ở vòng sau (theo quy tắc 13).
19. **Không chưng cất khi thầy không hơn trò ở đúng phép thử cần cải thiện.** Trước khi dạy trò, chấm thầy như một mô hình; thầy thua thì dừng.
20. **Không dùng thầy có họ đặc trưng đã biết là đảo chiều** (quy tắc 10): trò sẽ học luôn cái đảo chiều.

21. **Không trộn nhãn mềm của thầy chấm tổ lạ vào nhãn huấn luyện.** Vòng 7: nhãn `oof` chỉ xếp đúng 0,58 đến 0,60 trong tổ; trò tụt câu mất chúa (máy lạ 0,605 xuống 0,50 đến 0,58) và chỉ tăng câu hồi phục, tức là học lại bẫy mùa của quy tắc 2.
22. **Không đổi trò sang học 2 lớp "có vấn đề hay không".** Vòng 7, đối chứng C1: robust 0,553 so với 0,605 của công thức 3 trạng thái, dù chưa chưng cất gì. Trò phải giữ đúng mục tiêu và cách cân lớp của công thức đang xuất, nếu không sẽ không tách được lỗi do đường trò với lỗi do chưng cất.
23. **Không mong trò lấy được lợi thế nằm ở đặc trưng mà trò không có.** Vòng 7: thầy `big` (có CNN14) đạt 0,675 trên máy lạ, trò chỉ nghe motion đạt 0,50 đến 0,56.
24. **Không coi con số của thầy `big` (0,675) là kết quả.** Nó là quan sát ngoài luật, một hạt giống; phải qua một vòng khai báo riêng (quy tắc 5, 18).
25. **Luôn có đối chứng "đường trò, nhãn cứng" (C1) bên cạnh đối chứng công thức đang xuất (C0).** Không có C1 thì vòng 7 đã quy nhầm 0,05 cho chưng cất.
26. **Không đưa CNN14 (hay biểu diễn học sẵn tương tự) vào mô hình xuất hoặc làm thầy.** Vòng 8: tập hợp có CNN14 hơn 0,07 trên SBCM nhưng ở trại ngoài Bulić chỉ 0,519 so với 0,660; riêng các thành viên CNN14 đảo chiều (0,38 đến 0,41).
27. **Không coi phép thử "máy ghi chưa nghe" của SBCM là đủ.** Nó chỉ có hai loại máy của cùng một thí nghiệm. Mọi lần đổi mô hình phải qua trại ngoài (Bulić); vòng 8 qua được SBCM mà hỏng ở trại ngoài.
28. **Không nhận một mức tăng dồn vào một tổ.** Vòng 8: toàn bộ +0,07 đến từ tổ S3; lấy mẫu lại theo ngày chỉ hơn trong 83,7 % số lần. Phải xem từng tổ và khoảng tin cậy của hiệu, không chỉ số trung bình.
24b. Quy tắc 24 đã có kết cục: con số 0,675 được chạy xác nhận ở vòng 8 và **không** được xác nhận.
29. **Không dùng độ to (dB) làm dấu hiệu mất chúa, kể cả sau khi trừ mốc của tổ.** Vòng 9: câu mất chúa 0,505 (độ to chung) và 0,451 (dải thấp); chỉ một trong ba tổ to lên. Kết quả trung bình của một bài trên hàng nghìn tổ không tự động đúng cho từng tổ theo thời gian.
30. **Không tải hay ghép một bộ dữ liệu mới khi chưa biết nó có mã tổ, ngày ghi, và cùng một tổ ở cả hai trạng thái trong nhiều ngày.** Thiếu một trong ba thứ là rơi vào quy tắc 1 hoặc 7.
31. **Không chạy lại một vòng suýt qua với luật nới ra, thêm bản sao hay chỉnh tham số cho đến khi qua.** Vòng 10 qua 4 trong 5 điều kiện (robust 0,700 so với 0,605) nhưng bootstrap chỉ 82 %. Chạy lại đến khi qua là chọn theo nhiễu. Chỉ chạy lại khi có dữ liệu mới, với đúng luật cũ.
32. **Không coi một mức tăng trên "máy ghi lạ" của SBCM là đã chữa được máy lạ khi Bulić không tăng.** Vòng 10: SBCM máy lạ +0,095, Bulić −0,008.
33. **Không gọi họ đặc trưng motion là "bất biến với máy ghi".** Vòng 10 đo được: qua một máy ghi giả lập, mỗi đặc trưng lệch trung vị 0,36 độ lệch chuẩn. Nó chỉ bất biến với đáp ứng tần số cố định, không bất biến với nhiễu nền và cắt đỉnh.

## E. Cách làm việc

- **Không chạy lại thứ đã có trong nhật ký.** Tra bảng tổng trước.
- **Không đổi mô hình đang xuất khi luật đặt trước chưa đạt**, kể cả khi con số trông đẹp hơn.
- **Không để một lần thử không có dòng trong nhật ký**, kể cả lần hỏng. Lần hỏng là thứ đáng ghi nhất.
- **Không chạy quá 3 tiến trình CPU và 1 tiến trình GPU** trên máy này; tệp tạm đặt ở ổ D.
