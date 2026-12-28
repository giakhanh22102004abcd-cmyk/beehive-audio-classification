# Xem cả dự án trong bảy phút

> **Mục tiêu:** đi một vòng từ bài toán tới giới hạn, mỗi phút mở đúng một chỗ.\
> **Điểm nhấn:** dùng được cả khi trình bày lẫn khi tự xem. Bước cuối tính lại mọi con số ngay trước mặt người xem.

## Chuẩn bị

> **Mục tiêu:** trang mở sẵn, không phải chờ.\
> **Điểm nhấn:** không cần mạng, không cần cài gì trên Windows.

1. [Tải kho về](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/archive/refs/heads/main.zip), giải nén, bấm đúp `mo-trang.cmd`. Máy khác thì theo [phần Dùng thử của README](../README.md#dùng-thử).
2. Bật loa: bước 3 có tiếng ong thật.
3. Mở sẵn một cửa sổ lệnh ở thư mục của kho cho bước 7.

## Bảy bước, mỗi bước một phút

> **Mục tiêu:** người xem tự thấy, không phải nghe kể.\
> **Điểm nhấn:** cột cuối là câu nên nhớ nếu chỉ nhớ một câu.

![Bảy màn hình theo thứ tự: đầu trang với thùng ong 3D và dải đèn của một tổ thật; trại với bảy tổ đỏ được đánh số; hai tiếng của tổ 6; động tác nghiêng cầu tìm trứng; năm khâu từ micro tới tin nhắn; bốn phép thử với khoảng ước lượng; cửa sổ lệnh báo mọi con số tính lại đều khớp](images/bay-phut.jpg)

| Phút | Mở, rồi bấm | Nhìn thấy | Nhớ một câu |
| ---: | --- | --- | --- |
| 1 | Đầu trang, bấm **Chạy** | Ngày giờ của một tổ thật trôi qua: chúa bị bắt ra, đèn từ xanh sang vàng rồi đỏ | Tổ này được nhắc sau 4 giờ; tổ chậm nhất phải 48 giờ |
| 2 | *Trại hôm nay*, bấm **Xếp lượt đi** | 29 lúc ghi thật xếp thành một trại; tổ đỏ được đánh số theo đường đi | Bảy tổ đỏ thì sáu tổ đúng, và máy còn để sót sáu tổ |
| 3 | *Mở tổ* ngay bên dưới, tổ 6 đang mở sẵn: nghe lần lượt hai tiếng | Tiếng lúc tổ khỏe, tiếng lúc máy báo, chỗ tô đỏ là chỗ máy thấy lạ nhất | Máy so tổ với chính nó, không so tổ này với tổ kia |
| 4 | Bấm **Mở tổ, từng động tác** tới động tác 6, rồi mục **Thấy gì, làm gì** | Cầu ong nghiêng dưới nắng để tìm trứng; phiếu việc có đồ cần và ngày xem lại | Máy chỉ nhắc, mở tổ mới biết chắc |
| 5 | Đầu trang, bấm **Kỹ thuật** | Năm khâu từ micro tới tin nhắn, khâu nào đã thử, khâu nào chưa | Chưa ráp máy ghi thật, chưa có người nuôi thật nào dùng |
| 6 | Mục *Kết quả* | Bốn phép thử, mỗi phép có khoảng 95% | **0,81** ở tổ lạ; ở đợt thay chúa lạ và trại lạ thì chưa hơn đoán mò |
| 7 | Cửa sổ lệnh: `python scripts/check_report.py` | Mọi con số chính được tính lại từ điểm từng giờ, khoảng 5 giây | Không phải tin lời ai, kể cả lời nhóm |

*Hình 3D là minh họa. Tiếng, ngày giờ và đèn là của bốn tổ thật trong bộ dữ liệu.*

## Bốn câu hay bị hỏi nhất

> **Mục tiêu:** trả lời gọn, đúng, rồi chỉ chỗ có số.\
> **Điểm nhấn:** câu trả lời thật thà luôn là câu khó bắt bẻ nhất.

- **Chỉ bốn tổ thì kết luận được gì?** Kết luận được rất ít, và nhóm nói đúng mức đó: tiếng ong có mang dấu hiệu khi chúa gặp chuyện, ở bốn tổ này. Chưa kết luận được cho trại khác ([câu 3](phan_bien.md#3-chỉ-có-bốn-tổ-thì-kết-luận-được-gì)).
- **Người ta đạt 95–99%, sao ở đây chỉ 0,81?** Vì cách chia dữ liệu. Chia ngẫu nhiên thì phút kế bên của cùng bản ghi đã nằm trong phần học. Nhóm giấu hẳn cả tổ rồi mới chấm ([câu 14](phan_bien.md#14-nhiều-bài-báo-đạt-9599-sao-ở-đây-chỉ-081)).
- **Đã 0,81 sao lại còn 0,59?** Mỗi đợt có hai tổ bị bắt chúa cùng ngày. Giấu một tổ thì tổ kia vẫn nằm trong phần học; giấu cả hai thì còn 0,59. Nhóm công bố cả hai số ([câu 2](phan_bien.md#2-dữ-liệu-kiểm-tra-có-bị-lộ-vào-phần-học-không)).
- **Một con số đơn giản có thay được cả mô hình không?** Ở tổ lạ thì không: 0,67 so với 0,81. Ở máy ghi lạ thì ngang nhau, cùng 0,69 ([câu 7](phan_bien.md#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa)).

Còn 39 câu nữa, câu nào cũng có số: [hỏi và đáp phản biện](phan_bien.md).

## Còn thời gian thì xem thêm

> **Mục tiêu:** cho người xem chọn thứ họ quan tâm.\
> **Điểm nhấn:** hai phút là thấy cả hệ thống chạy, không cần phần cứng.

| Muốn xem | Mở |
| --- | --- |
| Tự nghe rồi đoán, so với máy: vì sao một phút chưa đủ mà phải ghi cả ngày | Phần *Kỹ thuật*, cuối mục *Kết quả*, bấm **Bắt đầu thi**; chừng ba phút |
| Làm chủ trại thử: xếp lượt đi, ghi điều đã thấy, ghi việc vừa làm cho cả trại | *Trại hôm nay*, bấm **Trại của tôi**, rồi **Mượn trại thử** |
| Bốn máy ghi giả lập gửi tiếng về trạm, trạm nhắn tin, có cả một tổ máy bỏ sót | `python scripts/thu_tron_duong.py`, khoảng một phút |
| Máy ghi giá rẻ: mua gì, nối dây nào | [Máy ghi tự ráp](may_ghi_tu_rap.md) |
| Đem ra trại thật thì chấm sao cho công bằng | [Thử máy ở một trại thật](thu_o_trai.md) |
| Cả câu chuyện trong một phút rưỡi, có tiếng ong thật | Đầu trang, bấm **Phim 95 giây**, hay tải [tệp phim](../web/static/film/gioi-thieu.mp4?raw=true) (6 MB) |
| Cả dự án trên một tờ giấy | [Tóm tắt một trang](tom-tat-mot-trang.pdf) |
