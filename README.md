[![Nghe Tổ · Phân loại âm thanh tổ ong · Đặng Gia Khánh](docs/images/portfolio-cover.jpg)](https://giakhanh22102004abcd-cmyk.github.io/#du-an-hive)

# Nghe Tổ · Phân loại âm thanh tổ ong

[Portfolio](https://giakhanh22102004abcd-cmyk.github.io/) · [Dự án trên website](https://giakhanh22102004abcd-cmyk.github.io/#du-an-hive) · [Nhật ký dự án](https://app.notion.com/p/Ph-n-lo-i-m-thanh-t-ong-71f9a2d45069831b8726812e0b46d84c) · [CV PDF](https://giakhanh22102004abcd-cmyk.github.io/assets/Dang-Gia-Khanh-CV.pdf) · [English](README.en.md)

**Tổ ong nào cần kiểm tra trước?** Nghe Tổ so tiếng ong trong 24 giờ gần nhất với lúc chính tổ đó còn khỏe, rồi báo bốn điều: tổ nào ở khu nào, nghi chuyện gì, vì sao, phải làm gì.

| Nhìn nhanh | Trong một câu |
| --- | --- |
| **Mục tiêu** | Giúp người nuôi mở đúng tổ cần mở, thay vì mở lần lượt mọi tổ. |
| **Điểm nhấn** | So một giờ có vấn đề với một giờ yên ổn của tổ chưa từng nghe, máy xếp đúng **81** trên 100 lần. Ở đợt thay chúa khác và trại khác, **chưa hơn đoán mò** (50). |
| **Nghe ra gì** | Vấn đề về ong chúa: mất chúa, hoặc có chúa mới mà đàn chưa nhận. Bệnh ấu trùng và ve thì phải nhìn bằng mắt. |
| **Dùng thử** | [Trang web](#dùng-thử) chạy trọn trong trình duyệt, không gửi âm thanh đi đâu: [chính trình duyệt chặn đường gửi](docs/phan_bien.md#35-ai-xem-được-sổ-và-nghe-được-tiếng-của-trại); trên Windows bấm đúp là mở. |
| **Tự kiểm chứng** | [Một lệnh, 5 giây](#tự-kiểm-chứng): tính lại mọi con số chính từ điểm từng giờ. |
| **Không dùng để** | Kết luận tổ khỏe, gọi tên bệnh, hoặc thay việc mở tổ. |

**Chỉ có một phút rưỡi?** Tải [phim giới thiệu](web/static/film/gioi-thieu.mp4?raw=true) (6 MB): từ micro trong tổ, tới tin nhắn, tới lúc mở tổ, có tiếng ong thật. Trên trang web thì bấm **Phim 95 giây**.

**Người nuôi ong** đọc [Dùng ở trại](#dùng-ở-trại). **Người làm kỹ thuật** đọc từ [Mục tiêu, và đã tới đâu](#mục-tiêu-và-đã-tới-đâu). **Người chấm** có [đường đi trong bảy phút](docs/xem_trong_7_phut.md) và [một tờ tóm tắt để in](docs/tom-tat-mot-trang.pdf).

**Đặng Gia Khánh** · Trưởng nhóm · Đồ án DPL302, Đại học FPT Đà Nẵng · Phiên bản 2.3.0, mô hình 2.0.0

[![Kiểm thử tự động](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/workflows/tests.yml/badge.svg)](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/actions/workflows/tests.yml)

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/screenshots/trai-hom-nay.jpg">
  <img src="assets/screenshots/thung-ong-3d.webp" alt="Phim ngắn: trại ong 3D có bảy tổ khoanh đỏ. Bấm Xếp lượt đi thì các tổ được đánh số, đường đi vẽ trên cỏ. Bấm tổ 6: nghe tiếng lúc máy báo, xem các động tác mở tổ, nhìn đáy lỗ tìm trứng, rồi tới phiếu việc phải làm">
</picture>

*Đèn, tiếng, ngày giờ và lý do là thật, lấy từ 29 bản ghi của bốn tổ. Thùng, cầu ong, máy ghi và động tác mở tổ là hình minh họa. Tổ 6 trong phim là tổ S4, tổ máy nghe rõ nhất: S4 được nhắc 4 giờ sau khi mất chúa, còn tổ S1 phải 48 giờ.*

## Dùng ở trại

> **Mục tiêu:** sáng ra mở điện thoại là biết đi tới khu nào, mở tổ nào, thấy gì thì làm gì.\
> **Điểm nhấn:** máy chỉ nhắc, mở tổ mới biết chắc. Mở xong bấm điều đã thấy, sổ đếm máy đúng mấy lần ở chính trại đó.

| Đèn | Nghĩa là | Việc cần làm |
| --- | --- | --- |
| 🟢 Xanh | Tiếng vẫn giống lúc tổ khỏe | Chưa cần mở; vẫn giữ lịch mở định kỳ |
| 🟡 Vàng | Tiếng hơi lạ | Ghi âm thêm 1–2 ngày |
| 🔴 Đỏ | Nghi ong chúa có vấn đề | Mở tổ hôm nay hoặc ngày mai: tìm ong chúa, trứng mới, mũ chúa |

1. **Ghi tiếng lúc tổ khỏe, một lần.** Mở tổ thấy chúa và trứng mới, trời khô, tắt máy nổ và loa ở gần rồi mới ghi, mỗi giờ một bản, đủ mười hai bản. Mọi ngày sau đều so với tiếng này, nên [nó sai thì đèn sai theo](docs/phan_bien.md#38-trại-cạnh-đường-cạnh-máy-nổ-nhà-có-loa-thì-đèn-có-còn-đúng-không). Trang có ba tiếng mẫu để tự nghe xem chỗ đặt máy có quá ồn không.
2. **Đưa cả thẻ nhớ vào một lần.** Micro ở trong tổ, pin và thẻ ở hộp ngoài vách, nên lấy thẻ không phải mở tổ; [năm hình làm mẫu cách đặt](docs/huong_dan_nguoi_nuoi.md#1-đặt-máy-ghi). Trang đọc tên thư mục và tên tệp để biết bản nào của tổ nào, khu nào, ghi lúc nào; nghe ngày mới nhất trước để đèn hôm nay sáng sớm.
3. **Nhìn cả trại.** Vừa mở trang, [dòng đầu tiên](docs/huong_dan_nguoi_nuoi.md#5-nhận-lời-nhắc) đã ghi mấy tổ cần mở, ở khu nào. Tổ có vấn đề được khoanh đỏ trên hình 3D, danh sách bên cạnh nói vì sao. *Xếp lượt đi* đánh số tổ mở trước, tổ mở sau. Đã thử với sổ dựng sẵn [100 tổ ở tám khu](docs/huong_dan_nguoi_nuoi.md#4-lập-trại-đưa-cả-thẻ-nhớ-vào-một-lần), 216.000 bản ghi. Tổ đèn xanh mà lâu chưa mở thì trang nhắc theo lịch định kỳ của bạn.
4. **Mở tổ, từng động tác.** Nghe hai tiếng của chính tổ đó, lúc khỏe và lúc máy báo. Trong hình 3D, hai bàn tay đeo găng làm mẫu tám động tác; chữ bên cạnh nói thế nào là đúng, chỗ nào hay sai, và [bị ong đốt thì lúc nào phải gọi 115](docs/huong_dan_nguoi_nuoi.md#6-mở-tổ-tám-động-tác). Đang đeo găng thì bật *Đọc to*: bấm *Tiếp* tới đâu, máy đọc tới đó.
5. **Thấy gì, làm gì.** Tám phiếu việc, [mỗi phiếu có hình để nhận ra](docs/huong_dan_nguoi_nuoi.md#8-thấy-gì-làm-gì-ngày-nào-xem-lại), bước khó bấm vào hình là xem tay làm: cách nhìn lại cho chắc, đồ cần có, từng bước để tích, ngày mở xem lại. Đã hẹn ngày thì trang thôi giục tới ngày đó; trại có trạm thì điện thoại nào cũng thấy tổ nào đã mở, thấy gì.
6. **Nhận tin trên điện thoại,** qua ứng dụng ntfy hoặc [ngay trong Zalo](docs/tram_o_trai.md#4-chạy-trạm). Mỗi tin nói đủ bốn điều; bấm vào là mở đúng tổ đó. Dùng ntfy thì máy trạm mất điện hay mất mạng điện thoại cũng có tin, để [im lặng không bị nhầm là trại yên](docs/phan_bien.md#36-không-có-tin-thì-là-trại-yên-hay-máy-hỏng). Ổ đĩa, mạng hay điện trục trặc giữa chừng thì tin được giữ lại: thử qua 100 cơn bão lỗi, không mất tin nào.
7. **Quay mật, dời trại, chia đàn thì bấm một lần cho cả trại.** Đèn nghỉ một ngày, hoặc tắt tới khi có tiếng khỏe mới, tùy việc; tới ngày trang nhắc mở xem. Lấy tiếng khỏe mới [chỉ bằng một nút trên điện thoại](docs/huong_dan_nguoi_nuoi.md#9-quay-mật-dời-trại-chia-đàn-ghi-một-lần-cho-máy-biết), không phải chép tệp.
8. **Dán nhãn, treo hướng dẫn.** In nhãn số to cho từng thùng, quét mã trên nhãn là mở đúng sổ của tổ; kèm [một tờ A4 treo ở lán](docs/to-treo-o-trai.pdf) cho người làm chưa quen máy, gửi được qua Zalo thành một ảnh, và [một tờ mang theo ngày đặt máy](docs/to-ngay-dat-may.pdf).

![Trại của tôi, 14 tổ ở ba khu trên hình 3D: ba tổ có vòng đỏ, hai tổ có vòng vàng; bên cạnh ghi 217 bản ghi đã vào sổ, 3 tổ cần mở ra xem, 2 tổ cần ghi âm thêm, 8 tổ chưa cần mở, 1 tổ chưa sáng đèn](assets/screenshots/trai-cua-toi.jpg)

*Thẻ nhớ trong ảnh xếp từ bản ghi thật của bốn tổ; tên tổ, tên khu và giờ ghi đặt ra để thử. Hình 3D là minh họa.*

![Mục Mở tổ, động tác 6 trong 8: cầu ong nghiêng trên miệng thùng cho nắng rọi vào đáy lỗ, bên cạnh ghi việc phải làm, đúng khi nào và lỗi hay gặp](assets/screenshots/mo-to.jpg)

![Năm màn hình điện thoại: lượt đi trong ngày, tin nhắc, hai tiếng để nghe so, động tác nhấc cầu giữa đang được đọc to với nút bấm cỡ lớn, và trên nền sáng, tám hình để bấm vào đúng điều vừa thấy trong tổ](assets/screenshots/dien-thoai.jpg)

- **Đỡ được bao nhiêu công?** Trại 40 tổ, mỗi tổ mở 12 phút, 4 lượt mỗi tháng là 32 giờ. Mở theo lời nhắc đỡ khoảng **9,5 đến 17 giờ mỗi tháng**, đã trừ một phút lấy thẻ nhớ ở mỗi tổ mỗi lượt. Đây là ước tính từ tỉ lệ nhắc nhầm đã đo, chưa đo ở trại thật, và vẫn giữ một lượt mở cả trại mỗi tháng.
- **Có đáng tiền mua máy không?** Tính 30.000 đồng một giờ công, sau hai năm số giờ ấy đáng 170.000 đến 300.000 đồng một tổ: bằng 56 đến 98% tiền bốn mạch để [tự ráp một máy ghi](docs/may_ghi_tu_rap.md) (307.000 đồng), nhưng mới bằng 7 đến 13% một máy mua sẵn (2,3 triệu đồng). Cả hai chưa có thẻ nhớ, nguồn và hộp. Một hộp máy đi vòng bốn tổ thì tiền công trả hết, đổi lại mất chúa trung bình 3,5 ngày mới biết thay vì khoảng 1 ngày. Đàn cứu được nhờ biết sớm chưa tính, vì chưa đo ([câu 30](docs/phan_bien.md#30-gắn-máy-cho-mọi-tổ-thì-có-đáng-tiền-không)).
- **Có đúng ở trại của bạn không?** Chưa ai biết. Trang cho bốc thăm cả tổ đèn xanh để mở đối chứng, kèm [luật chấm viết trước](docs/thu_o_trai.md): mở 40 tổ đỏ và 40 tổ xanh là đủ, nếu cứ 10 tổ có 1 tổ gặp chuyện về chúa.
- **Lời nhắc có đúng không?** Chạy lại luật của trạm, với hai vạch phát hành, trên bốn tổ thật: cả bốn lần mất chúa đều được nhắn, chậm nhất sau **45 giờ**; đổi lại, **6 trong 16** lời nhắc là nhầm.

Đọc tiếp: [hướng dẫn cho người nuôi](docs/huong_dan_nguoi_nuoi.md) (đặt máy, đọc đèn, mở tổ, xử lý), [trạm ở trại](docs/tram_o_trai.md) (một máy tính nhỏ nghe mọi tổ rồi tự nhắn; trên Windows bấm đúp `mo-tram.cmd`, trả lời ba câu là chạy).

## Mục tiêu, và đã tới đâu

> **Mục tiêu:** làm ra một bộ theo dõi dùng được cho người nuôi ong, và nói đúng độ tin của nó.\
> **Điểm nhấn:** bốn trong bảy việc đã đạt, hai việc đạt một phần. Việc khó nhất, đúng ở ngày khác và trại khác, **chưa đạt**.

| Việc phải làm được | Đo bằng cách | Tới đâu | Trạng thái |
| --- | --- | --- | --- |
| 1. Nhận ra vấn đề ở **tổ chưa từng nghe** | Học ba tổ, chấm tổ còn lại | AUROC **0,81** (0,70–0,91); lấy mốc lúc khác thì ở giữa là 0,76 | ● Đạt |
| 2. Vẫn đúng khi **đổi máy ghi** | Học trên máy này, chấm trên máy kia (hai chiếc cùng kiểu) | 0,69 (0,56–0,82), nhưng một trong bốn tổ xếp ngược | ◐ Một phần |
| 3. Vẫn đúng ở **ngày khác, trại khác** | Giấu cả đợt thay chúa; đem nguyên mô hình sang Montréal | **0,59** (0,45–0,73) và **0,56** (0,45–0,73) | ○ Chưa đạt |
| 4. **Chọn mô hình** mà không nhìn trộm tổ đem chấm | So 24 cấu hình bằng kiểm định lồng nhau | 0,77 khi tính cả bước chọn | ● Đạt |
| 5. Biết **cảm biến** có giúp không | Học từ nhiệt độ, độ ẩm, chấm trên tổ lạ | Không: chỉ được 0,46, nên không đưa vào mô hình | ● Đạt |
| 6. **Người nuôi dùng được** mà không phải cài gì | Mở trang là biết tổ nào cần mở, vì sao, mở thế nào | Chạy được, cả khi mất mạng; chưa thử với người nuôi thật | ◐ Một phần |
| 7. **Ai cũng kiểm lại được** từng con số | Một lệnh tính lại; học lại trên máy khác | Khớp từng con số; riêng bước từ âm thanh gốc mới chạy trên máy của nhóm | ● Đạt |

*AUROC: lấy một giờ có vấn đề và một giờ yên ổn, máy xếp đúng bao nhiêu lần; 0,50 là đoán mò, 1,00 là đúng hết. Ở dòng 1 đến 3, "đạt" nghĩa là khoảng 95% nằm trên 0,50 và điểm bám đúng ngày bắt chúa thật hơn là các ngày dịch đi ([câu 3](docs/phan_bien.md#3-chỉ-có-bốn-tổ-thì-kết-luận-được-gì)).*

![Năm khâu nối nhau: nghe, gửi, so, nhắn, mở tổ; dưới mỗi khâu ghi phần đã thử và phần chưa. Còn thiếu: ráp máy ghi thật, Wi-Fi ngoài bãi, đúng ở đợt thay chúa lạ và trại lạ, nhắn tới điện thoại thật, người nuôi thật dùng](assets/screenshots/tron-duong.jpg)

*Chạy lại bốn khâu đầu trên máy của bạn, không cần phần cứng, khoảng một phút: `python scripts/thu_tron_duong.py`.*

## Cách hoạt động

> **Mục tiêu:** hiểu vì sao máy nhắc hoặc không nhắc.\
> **Điểm nhấn:** so tổ với chính nó rồi gộp cả ngày đưa AUROC trên tổ lạ từ **0,60** lên **0,81**.

![Ba bước: nghe một phút tiếng ong, trừ mốc của chính tổ, lấy trung bình 24 giờ rồi đọc theo hai vạch](reports/figures/three_steps.png)

1. **Nghe.** Mỗi phút âm thanh thành 522 con số tả tiếng ong *dao động* ra sao. Hồi quy logistic và rừng ngẫu nhiên cùng chấm khả năng tổ có vấn đề.
2. **So với chính nó.** Trừ đi mốc, là điểm trung bình của 12 giờ ghi đầu tiên, khi người nuôi biết tổ còn ổn.
3. **Gộp cả ngày rồi nhắc.** Tiếng ong đổi theo ngày đêm, nên kết luận dựa trên trung bình 24 giờ, không dựa trên một bản ghi.

Đặc trưng, thông số và hai vạch: [thẻ mô hình](models/nghe_to/README.md).

## Máy nghe thấy gì mà báo

> **Mục tiêu:** chỉ ra lý do đứng sau mỗi lần báo, rồi thử xem lý do đó có thật không.\
> **Điểm nhấn:** trả riêng dải 300–600 Hz về như lúc tổ khỏe thì **97** trên 100 giờ đèn đỏ tắt. Trả bất cứ dải nào khác, nhiều nhất **31** giờ tắt.

![Mục Máy dựa vào tiếng nào: phổ âm của một phút có vấn đề, ô máy để ý nhất được khoanh, nghe riêng được từng chỗ; bên cạnh là phần đóng góp của từng dải tần](assets/screenshots/vi-sao.jpg)

- **Lý do cộng lại đúng bằng điểm.** Mỗi điểm được chia cho sáu dải tần và một phần chung (quy tắc Shapley), tính trên chính mô hình phát hành.
- **Một chỗ chưa đủ để kết luận.** Lấy riêng các đoạn 5 giây đáng ngờ nhất, 44 trên 100 đoạn đúng là lúc có vấn đề, chọn bừa đã được 35. Nghe một giờ được 54, nghe cả ngày được **68**. Tự kiểm bằng tai: phần *Kỹ thuật* của trang có trò **Thi nghe với máy**, sáu lượt nghe tiếng thật rồi đoán.
- **Lần nhầm cũng vì chính dải này:** 74 trong 77 giờ đỏ báo nhầm. Lý do cho biết máy dựa vào đâu, không chứng minh tổ đã mất chúa.

Từng phép thử: [câu 7 trong phần phản biện](docs/phan_bien.md#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa).

## Kết quả

> **Mục tiêu:** biết máy còn đúng bao nhiêu khi gặp thứ nó chưa từng nghe.\
> **Điểm nhấn:** nhận ra được trên tổ lạ (**0,81**); chưa chắc ở máy ghi lạ (**0,69**); chưa hơn đoán mò ở đợt lạ (**0,59**) và trại lạ (**0,56**).

![Bốn phép thử và khoảng ước lượng: tổ lạ 0,81, nhận ra được; máy ghi lạ 0,69, chưa chắc; đợt thay chúa lạ 0,59 và trại mới 0,56, chưa hơn đoán mò](reports/figures/results.png)

- **Dữ liệu.** Ba dòng đầu: 4 tổ ở California, tháng 6 và 7/2022, 118 giờ âm thanh, 1.184 giờ được chấm, trong đó 417 giờ có vấn đề, **2 đợt thay chúa**. Dòng cuối: 3 tổ ở Montréal, 1.315 bản ghi. Khoảng 95% lấy mẫu lại theo ngày.
- **Vì sao 0,81 mà cũng là 0,59?** Mỗi đợt bắt chúa hai tổ cùng ngày. Giữ riêng một tổ thì tổ cùng ngày vẫn nằm trong phần học; giấu cả hai thì còn 0,59.
- **Lấy mốc vào lúc khác thì sao?** 0,81 dùng mười hai giờ đầu của mỗi tổ. Lấy mười hai giờ khỏe khác thì ở giữa là 0,76, chín phần mười số cách nằm giữa 0,64 và 0,84 ([câu 40](docs/phan_bien.md#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không)).
- **Có mô hình nào điểm cao hơn không?** Có, trên bốn tổ này: 0,84. Đem ra trại mới, nó chỉ còn **0,47**, nên nhóm không dùng ([câu 15](docs/phan_bien.md#15-trong-bảng-có-mô-hình-điểm-cao-hơn-sao-không-dùng)).
- **Dữ liệu gốc có lỗi không?** Có: 1.135 trong 7.100 phút là một đoạn 4,2 giây lặp lại. Bỏ chúng khi chấm thì 0,81 còn 0,78, và đèn vàng hoặc đỏ sáng nhầm 25 thay vì 20 trong 100 giờ yên ổn ([câu 5](docs/phan_bien.md#5-dữ-liệu-gốc-có-lỗi-gì-không), [câu 24](docs/phan_bien.md#24-mỗi-giờ-ghi-bao-lâu-thì-đủ)). Bản ghi nào cũng mở đầu bằng 0,4 giây tiếng bật máy.

## Hai mức nhắc

> **Mục tiêu:** chọn giữa bắt được nhiều hơn và bị làm phiền ít hơn.\
> **Điểm nhấn:** trong 100 giờ có vấn đề, mức theo dõi (đèn vàng hoặc đỏ) nhắc được **65**; đổi lại, trong 100 giờ yên ổn nó nhắc nhầm **19**.

| Tổ | Theo dõi: bắt được | nhắc nhầm | nhắc sau | Báo động: bắt được | nhắc nhầm |
| --- | ---: | ---: | ---: | ---: | ---: |
| S1 | 38% | 7% | 48 giờ | 0% | 0% |
| S3 | 71% | 46% | 18 giờ | 23% | 0% |
| S4 | 96% | 27% | 4 giờ | 95% | 24% |
| S5 | 60% | 16% | không đo được | 50% | 12% |
| **Cả bốn tổ** | **65%** | **19%** | | **38%** | **11%** |

*Bắt được tính trên giờ có vấn đề, nhắc nhầm tính trên giờ yên ổn, nhắc sau tính từ lúc bắt chúa; vạch của mỗi tổ đặt từ ba tổ còn lại, nên lệch vài giờ so với trạm. S5 đã mất chúa khi bắt đầu chấm nên không có độ trễ để đo. S1 và S3 đã ở mức theo dõi trong 21% và 46% số giờ trước khi mất chúa, nên lời nhắc sau đó chưa chắc là do mất chúa.*

## Dùng thử

> **Mục tiêu:** tự nghe, tự xem, tự đưa bản ghi vào.\
> **Điểm nhấn:** trên Windows, bấm đúp một tệp là mở, không phải cài gì. Máy khác chỉ cần Python 3.8 trở lên.

**Windows:** [tải kho về](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/archive/refs/heads/main.zip) (58 MB), giải nén, bấm đúp `mo-trang.cmd`; Windows hỏi có chạy không thì bấm *Run*. Trang tự mở trong trình duyệt.

**Máy khác,** hoặc quen dùng lệnh:

```bash
git clone https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification.git
cd beehive-audio-classification
python -m http.server 8000 --bind 127.0.0.1 --directory web/static
```

Địa chỉ của trang là [127.0.0.1:8000](http://127.0.0.1:8000/): có sẵn trại mẫu dựng từ 29 bản ghi thật và cả chuỗi ngày của bốn tổ. **Chưa có bản ghi nào** mà muốn dùng thử như chủ trại thì bấm *Trại của tôi*, rồi **Mượn trại thử**: mười hai tổ có số đo thật dời về hôm nay, bấm nút nào cũng được, xong thì bỏ. Bản ghi của bạn được phân tích ngay trong trình duyệt, cho cùng kết luận với bản Python. Chắc nhất là tệp WAV, mỗi giờ năm phút; MP3 và M4A thì [từ 128 kbit/s](docs/phan_bien.md#25-máy-ghi-lưu-tệp-nén-mp3-m4a-thì-đèn-còn-đúng-không). Trên điện thoại, thông báo và chế độ mất mạng cần địa chỉ `https`.

Cần API thì chạy `python web/server.py`. Muốn không ai phải đưa tệp vào thì có hai lệnh: `python scripts/ghi_tieng.py` ghi tiếng từ các micro cắm vào máy, `python scripts/tram.py D:/trai` nghe rồi tự nhắn điện thoại. Cả ba chỉ cần `pip install -r requirements-tram.txt` (71 MB, Python từ 3.11 đến 3.15), nên một máy tính nhỏ giá rẻ là đủ; riêng việc ghi từ micro cần thêm `sounddevice`; chi tiết ở [vận hành](docs/quan_ly_van_hanh.md) và [trạm ở trại](docs/tram_o_trai.md).

## Tự kiểm chứng

> **Mục tiêu:** không phải tin lời ai, kể cả lời nhóm.\
> **Điểm nhấn:** huấn luyện lại trên một máy khác cho ra đúng từng con số đã công bố.

| Muốn kiểm | Lệnh | Cần gì | Thời gian |
| --- | --- | --- | --- |
| Các con số trên trang này | `python scripts/check_report.py` | Chỉ Python 3.8 trở lên | khoảng 5 giây |
| Huấn luyện lại ba phép thử đầu | `python scripts/check_training.py` | `requirements.txt` | khoảng 3 phút |
| Vì sao đèn đỏ: dải nào, có thật không | `python scripts/10_why.py` | `requirements.txt` | khoảng 2 phút |
| Trình duyệt và Python cho cùng kết quả, bảng khớp tài liệu | `python -m pytest` | `requirements.txt`, Node | khoảng 2 phút |
| Trọn đường từ micro tới tin nhắn, không cần phần cứng | `python scripts/thu_tron_duong.py` | `requirements-tram.txt` | khoảng 1 phút |
| Toàn bộ, từ âm thanh gốc | [các bước 01 đến 10](docs/quan_ly_van_hanh.md#6-chạy-lại-từ-đầu) | 23 GB âm thanh, GPU nếu chạy cả mạng sâu | nhiều giờ |

Cài một lần: `pip install -r requirements.txt`, Python 3.11. Trên Linux không có card NVIDIA, đầu tệp [`requirements.txt`](requirements.txt) có một dòng nên chạy trước; bỏ qua thì pip tải cả phần cho card NVIDIA, chiếm 5,6 GB đĩa.

## Giới hạn

> **Mục tiêu:** dùng đúng chỗ, và biết lúc nào khoan tin đèn.\
> **Điểm nhấn:** máy không nhắc chưa có nghĩa là tổ khỏe. Mưa to, gió lớn, tiếng ồn sát thùng và lưới micro bị keo ong bịt đều làm đèn sai mà máy không tự biết.

![Mười bảy phép thử, trong 100 giờ có bao nhiêu giờ đèn ra màu khác hoặc tắt. Trong mức cho phép 10: tệp MP3 hay M4A nén từ 128 kbit/s 5, thay micro cùng loại ở đúng chỗ cũ 7, máy ghi tự chỉnh âm lượng 9, bấm máy sớm hay muộn vài giây mà mỗi giờ ghi 5 phút 10. Vượt mức: sáu giờ gió lớn 16, bấm máy sớm hay muộn vài giây mà mỗi giờ ghi 1 phút 18, micro không nghe được tiếng trầm hay xì to 20, sáu giờ không có bản ghi 23, giữa chừng đổi sang micro loại khác 23, sáu giờ có máy nổ hay xe chạy hay loa sát thùng 27, tiếng cao như ong nội 27, đổi sang tệp nén mạnh 32, ghi tiếng lúc khỏe đúng hôm mưa to 40, lưới micro bị keo ong bịt còn 1 trong 20 lỗ 47, sáu giờ mưa to 53, sát đường xe chạy ồn suốt ngày đêm 56, ghi tiếng lúc khỏe khi máy nổ đang chạy 74](reports/figures/misleads.png)

*Từng phép thử: loại tệp ([câu 25](docs/phan_bien.md#25-máy-ghi-lưu-tệp-nén-mp3-m4a-thì-đèn-còn-đúng-không)), giây bấm máy ([26](docs/phan_bien.md#26-máy-ghi-bắt-đầu-muộn-vài-giây-thì-đèn-có-đổi-không)), mưa gió và mất bản ghi ([27](docs/phan_bien.md#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không)), âm lượng ([29](docs/phan_bien.md#29-máy-ghi-tự-chỉnh-âm-lượng-thì-đèn-có-còn-đúng-không)), ong nội ([34](docs/phan_bien.md#34-nuôi-ong-nội-thì-dùng-được-không)), keo ong ([37](docs/phan_bien.md#37-ong-trét-keo-bịt-micro-thì-đèn-có-còn-đúng-không)), máy nổ, xe và loa ([38](docs/phan_bien.md#38-trại-cạnh-đường-cạnh-máy-nổ-nhà-có-loa-thì-đèn-có-còn-đúng-không)), micro khác ([42](docs/phan_bien.md#42-đổi-micro-hay-mua-micro-loại-khác-thì-đèn-có-còn-đúng-không)). Nhóm chưa có bản ghi thật nào của mưa to, lưới bịt keo, máy nổ cạnh thùng, micro khác hay ong nội.*

- **Ít sự kiện.** Hai đợt bắt chúa ở một nơi, hai lần mất chúa ở một trại khác. Nhóm chỉ xét thay mô hình khi có thêm 5 lần mất chúa độc lập, có ghi ngày; hiện có 2.
- **Bỏ sót.** Mức theo dõi bỏ sót 35% số giờ có vấn đề, mức báo động bỏ sót 62%.
- **Thí nghiệm, không phải trại thường.** Chúa do tác giả bộ dữ liệu bắt ra để thử, và tổ bị mở mỗi ngày trong lúc chờ đàn nhận chúa. Một phần tiếng lạ có thể là do tổ bị mở ([câu 5](docs/phan_bien.md#5-dữ-liệu-gốc-có-lỗi-gì-không)). Tiếng lúc khỏe cũ nhất trong dữ liệu là 30 ngày; để lâu hơn, hay qua mùa khác, thì chưa đo ([câu 28](docs/phan_bien.md#28-mở-tổ-thấy-khỏe-có-nên-lấy-tiếng-mới-làm-chuẩn-không)).
- **Đèn tùy vào lúc ghi tiếng khỏe.** Hai lần ghi tiếng khỏe của cùng một tổ, mỗi lần đủ mười hai bản, cho đèn khác màu ở 36 trong 100 giờ; mỗi lần ba bản thì 48. Vì vậy đèn chỉ để biết mở tổ nào trước, không thay được việc mở ra nhìn ([câu 40](docs/phan_bien.md#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không)).
- **0,81 dựa vào một giờ do người định.** "Đàn đã nhận chúa" do một người xem phim rồi ghi, mỗi ngày một lần. Nếu đàn thật ra nhận muộn hơn một ngày thì 0,81 còn 0,76, học lại từ đầu thì còn 0,63; nhận sớm hơn một ngày thì không đổi ([câu 5](docs/phan_bien.md#5-dữ-liệu-gốc-có-lỗi-gì-không)).
- **Gặp máy ghi lạ thì chưa hơn một con số đơn giản.** Cho chọn một trong 24 con số mà không nhìn tổ đem chấm: ở tổ lạ được 0,67, kém mô hình; ở máy ghi lạ được 0,69, ngang mô hình. Cũng một con số, nếu chọn sau khi đã nhìn cả bốn tổ thì được 0,86: phần hơn là nhờ nhìn trước ([câu 7](docs/phan_bien.md#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa)).
- **Chỉ nghe ra chuyện ong chúa.** Máy chưa học bệnh ấu trùng hay ve, và chưa tách được mất chúa với chúa mới chưa được nhận.
- **Đàn bỏ đi thì mới đo được một nửa.** Tiếng ong chưa bằng một phần mười lúc khỏe (nhỏ hơn 10 dB) ba bản ghi liền thì máy báo tổ gần như im tiếng. Trên bảy đàn còn đông ong, 76 ngày ghi âm, chưa lần nào báo nhầm. Bắt trúng được bao nhiêu thì chưa đo, vì chưa có bản ghi nào của một thùng đã trống ([câu 33](docs/phan_bien.md#33-đàn-bỏ-đi-hay-chết-thì-máy-có-biết-không)).
- **Đèn chưa dùng được cho ong nội.** Mô hình chỉ học ong ngoại. Ong nội đập cánh 306 lần một giây thay vì 235; kéo tiếng lên cao như vậy thì đèn đổi màu ở 27 trong 100 giờ. Chọn “Ong nội” là trang và trạm thôi thắp đèn, chỉ giữ sổ, lịch mở và lời báo khi tổ gần như im tiếng ([câu 34](docs/phan_bien.md#34-nuôi-ong-nội-thì-dùng-được-không)).
- **Cần ghi đều.** Một phút lẻ chỉ đạt AUROC 0,64; từ 24 xuống 4 bản ghi mỗi ngày, AUROC giảm từ 0,81 xuống 0,66; mỗi giờ ghi một phút thay vì năm thì đỏ nhầm 18 thay vì 13 trong 100 giờ yên ổn ([câu 24](docs/phan_bien.md#24-mỗi-giờ-ghi-bao-lâu-thì-đủ)). Mưa nhiều ngày liền thì đừng nhìn đèn, mở tổ theo lịch.
- **Chưa thử ngoài trại.** Chưa có người nuôi thật nào dùng, [máy ghi tự ráp](docs/may_ghi_tu_rap.md) mới chạy trong máy giả lập, chưa có cán bộ thú y xem lại phần nhìn bệnh. Đồ nghề để thử đã có, kèm luật chấm viết trước: [thử máy ở một trại thật](docs/thu_o_trai.md).

## Năng lực thể hiện qua dự án

> **Mục tiêu:** cho thấy kết quả này được làm ra như thế nào.\
> **Điểm nhấn:** mỗi năng lực đi kèm một bằng chứng mở ra xem được.

| Năng lực | Bằng chứng |
| --- | --- |
| **Giao tiếp dữ liệu** | Điểm số thành ba màu đèn và một câu người nuôi hiểu ngay: [ảnh trại hôm nay](assets/screenshots/trai-hom-nay.jpg) |
| **Phối hợp nhóm** | Mỗi ngày ghi đã thử gì, đo được gì, đổi gì: [sổ cải tiến](NHAT_KY_CAI_TIEN.md) |
| **Tư duy phản biện** | Tự hỏi khó chính kết quả của mình, nêu cả chỗ chưa trả lời được: [44 câu phản biện](docs/phan_bien.md) |
| **Quản lý quy trình** | Luật nhận hay bỏ viết trước khi chạy, 62 quy tắc rút từ lần làm sai: [bộ quy tắc](reports/chung_cat/quy_tac.md) |
| **Trình bày sản phẩm** | Trang chạy trọn trong trình duyệt, thêm bản ghi là có kết luận: [dùng thử](#dùng-thử) |

## Tài liệu

> **Mục tiêu:** mỗi câu hỏi có đúng một trang trả lời.\
> **Điểm nhấn:** người nuôi ong mở dòng đầu tiên; người có chuyên môn mở *Hỏi và đáp phản biện* trước.

| Muốn biết | Mở |
| --- | --- |
| Đặt máy, đưa thẻ nhớ vào, đọc đèn, mở tổ nhìn chỗ nào | [Hướng dẫn cho người nuôi](docs/huong_dan_nguoi_nuoi.md) |
| Nghe nhiều tổ cùng lúc và tự nhắn điện thoại | [Trạm ở trại](docs/tram_o_trai.md) |
| Tự ráp một máy ghi giá rẻ, tự gửi tiếng về trạm: mua gì, nối dây nào, nạp chương trình | [Máy ghi tự ráp](docs/may_ghi_tu_rap.md) |
| Đèn có giúp được trại của mình không, chấm sao cho công bằng | [Thử máy ở một trại thật](docs/thu_o_trai.md) |
| Xem cả dự án trong bảy phút: phút nào bấm vào đâu, nhớ câu gì | [Xem trong bảy phút](docs/xem_trong_7_phut.md) |
| 44 câu hỏi khó và câu trả lời có số | [Hỏi và đáp phản biện](docs/phan_bien.md) |
| Cả dự án trong một tờ A4, để in hay đưa cho người chấm | [Tóm tắt một trang](docs/tom-tat-mot-trang.pdf) |
| Mô hình học gì, dùng khi nào, không dùng khi nào | [Thẻ mô hình](models/nghe_to/README.md) |
| 62 lần thử, kể cả lần thua | [Nhật ký huấn luyện](reports/nhat_ky_huan_luyen.md) |
| So với các bài đã công bố, đúng đơn vị chấm | [So với các kết quả đã công bố](reports/chung_cat/moc_cong_bo.md) |
| Từng bảng số và từng hình trả lời câu hỏi nào | [Mục lục báo cáo](reports/README.md) |
| Chạy, theo dõi, gỡ lỗi, chạy lại từ đầu | [Vận hành](docs/quan_ly_van_hanh.md) |
| Thùng ong 3D được dựng ra sao | [Mô hình 3D](web/scene/README.md) |
| Kể lại kết quả ở trại mình, báo lỗi, hay sửa mã | [Góp sức](CONTRIBUTING.md) · [Giữ kín và báo lỗ hổng](SECURITY.md) |
| Trong từng thư mục có gì | [docs](docs/README.md) · [scripts](scripts/README.md) · [src](src/README.md) · [web](web/README.md) · [may_ghi](may_ghi/README.md) · [data](data/README.md) · [tests](tests/README.md) |

## Nguồn dữ liệu và giấy phép

> **Mục tiêu:** dùng lại đúng phép.\
> **Điểm nhấn:** mã, mô hình và tài liệu theo MIT; dữ liệu theo giấy phép của từng nguồn.

| Bộ dữ liệu | Dùng để | Giấy phép |
| --- | --- | --- |
| [Smart Bee Colony Monitor](https://www.kaggle.com/datasets/annajyang/beehive-sounds), Anna Yang | Huấn luyện, kiểm thử, bản ghi mẫu trên web | CC0 1.0 |
| [NU-Hive](https://doi.org/10.5281/zenodo.1321278), Nolasco và Benetos | Chỉ để nhận ra có tiếng ong hay không | CC BY 4.0 |
| [UrBAN](https://doi.org/10.20383/103.0972), Abdollahi và cộng sự | Chỉ để chấm điểm ở trại mới | CC BY 4.0 |
| [Bulić 2026](https://github.com/bulicp/beehive_dataset) | Chỉ để đối chiếu, không huấn luyện, không phân phối lại | Không ghi giấy phép |
| [Bee Together](https://www.mdpi.com/1424-8220/24/18/6067), Bricout và cộng sự | Chỉ trong thử nghiệm, không vào mô hình phát hành | Chưa xác minh |

Điều kiện của từng phần và cách ghi công: [NOTICE.md](NOTICE.md). Trích dẫn dự án: [CITATION.cff](CITATION.cff). Văn bản giấy phép: [LICENSE](LICENSE).

---

[Đặng Gia Khánh](https://giakhanh22102004abcd-cmyk.github.io/) · [Liên hệ](https://giakhanh22102004abcd-cmyk.github.io/#lien-he) · [GitHub](https://github.com/giakhanh22102004abcd-cmyk)
