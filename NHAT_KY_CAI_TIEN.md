# Sổ cải tiến Nghe Tổ

> **Mục tiêu:** mỗi ngày làm việc để lại một mục: đã thử gì, đo được gì, sản phẩm đổi gì.\
> **Điểm nhấn:** lần thua cũng ghi, vì nó cho biết hướng nào đã đóng. 62 lần thử, một bản phát hành.

Số trong ngoặc là số thứ tự trong [nhật ký huấn luyện](reports/nhat_ky_huan_luyen.md#bảng-tổng), nơi có đủ con số và lý do. Thước đo xuyên suốt là AUROC trên tổ, máy ghi và đợt thay chúa mà mô hình chưa từng nghe; 0,5 là đoán mò. Mô hình đang phát hành: [2.0.0](models/nghe_to/README.md), từ 08/12/2026; phần mềm quanh nó: 2.3.0, từ 28/12/2026.

| Ngày | Điểm nhấn của ngày |
| --- | --- |
| [28/12/2026](#28122026) | Quay mật, dời trại, chia đàn, thay chúa: bấm một lần cho cả trại, đèn thôi báo nhầm. Lấy tiếng khỏe bằng một nút trên điện thoại. Trạm qua 100 cơn bão lỗi không mất tin nào. Chưa có bản ghi nào thì mượn trại thử. Lời hứa "tiếng ong không gửi đi đâu" nay do chính trình duyệt giữ. Hai bàn tay 3D làm mẫu từng động tác, mỗi dấu hiệu có một hình; và nói rõ bị ong đốt thì lúc nào phải gọi 115 |
| [27/12/2026](#27122026) | Trên Windows bấm đúp là mở trang. Máy ghi tự ráp 307.000 đồng, tự gửi về trạm; một lệnh chạy trọn đường từ micro tới tin nhắn, chưa ráp chiếc nào thật. Riêng tiền công chưa đủ bù một máy mua sẵn. Đem một con số đơn giản ra so với cả mô hình: mô hình hơn ở tổ lạ, chỉ ngang ở máy ghi lạ. Đàn bỏ đi hay chết thì trạm thôi nhắn nhầm là hết pin. Ong nội thì không thắp đèn nữa, vì thử thấy đèn sai |
| [26/12/2026](#26122026) | Trang tách hai phần, cho người nuôi và cho người kỹ thuật. Biết máy báo vì tiếng nào. Đưa cả thẻ nhớ vào một lần; viết sẵn luật chấm ở trại thật. Sửa lời khuyên ghi âm: mỗi giờ năm phút, tệp WAV, chờ khô ráo đủ 24 giờ. Gỡ một lời mời của trang vì nó hại. Trạm chạy được cả năm không cần ai. Không đổi mô hình |
| [25/12/2026](#25122026) | Đo ở trại mới: 0,56, chưa kết luận được. Bảng bảy mục tiêu, nói thẳng đạt hay chưa |
| [21/12/2026](#21122026) | Thêm công cụ đọc kết quả ba cách chia không cần cài thư viện |
| [15 và 16/12/2026](#15-và-16122026) | Viết lại README và trang web cho gọn, thêm mục năng lực |
| [14/12/2026](#14122026) | Đo lại chính phép chấm: 0,81 có thêm con số 0,59 đứng cạnh |
| [09/12/2026](#09122026) | Tìm dữ liệu mới, thử 10 hướng, không hướng nào hơn |
| [08/12/2026](#08122026) | Phát hành bản 2 và trang web |
| [07/12/2026](#07122026) | Làm lại từ đầu sau khi thấy cách chấm cũ sai |

## 28/12/2026

> **Mục tiêu:** máy hợp với cả năm nuôi ong, và không quên báo điều gì khi ổ đĩa, mạng hay điện trục trặc.\
> **Điểm nhấn:** quay mật, dời trại, chia đàn: bấm một lần cho cả trại, đèn thôi báo nhầm. Trạm qua 100 cơn bão lỗi không mất tin nào; trước khi sửa, 9 trong 12 cơn làm mất. Không đổi mô hình.

**Cả năm nuôi ong**

- **Cả năm nuôi ong, không chỉ lúc mất chúa.** Người nuôi quay mật mười ngày một lần, dời trại theo mùa hoa, chia đàn, thay chúa, đặt thuốc trị ve; việc nào cũng làm tiếng của tổ đổi. Trước hôm nay trang không có chỗ nào để nói với máy, nên đèn cứ thế mà sai. Nay bấm **Ghi việc vừa làm** một lần cho cả trại: đèn nghỉ một ngày, hoặc bỏ tiếng khỏe cũ, tùy việc; tới ngày trang nhắc mở xem ([câu 43](docs/phan_bien.md#43-quay-mật-dời-trại-chia-đàn-thay-chúa-thì-đèn-có-còn-dùng-được-không)). Chưa đo được xáo động bao lâu, nên chọn cách chắc nhất.
- **Lấy tiếng khỏe chỉ bằng điện thoại.** Trước đây dùng trạm thì phải tới máy tính, chép mười hai tệp vào thư mục `khoe`; dời trại lần nào là làm lại lần đó. Nay mở tổ thấy chúa, bấm một nút, mười hai bản sau đó tự thành tiếng khỏe.
- **Đang chờ ngày hẹn thì trạm im.** Tổ có mũ chúa cần bốn tuần yên, nhưng đèn xanh rồi đỏ lại trong bốn tuần đó thì trạm vẫn gọi ra mở, trong khi trang ghi "chờ ngày hẹn". Thông báo của chính trang trên điện thoại cũng vậy. Nay cả ba theo một luật.
- **Hẹn tới ngày thì điện thoại thôi đổ chuông lúc nửa đêm.** Danh sách mỗi sáng đã nhắc tổ tới hẹn, nên trạm không gọi thêm lúc 0 giờ của ngày đó.
- **Mở tổ mà đèn không đỏ thì phiếu việc thôi nói "lần này máy báo nhầm"**, và không hẹn mở lại sau ba ngày.
- **Một lỗi của trại ong nội.** Lần mở tổ ghi trên điện thoại không tới được trạm, và mất khi mở lại sổ đã lưu, vì trang ghi màu đèn bằng một chữ mà trạm không nhận. Đã sửa.

**Trạm không quên gì**

- **Một lỗi có thể làm mất tin "ong chúa có vấn đề".** Nhóm cho một trại giả sống sáu ngày hai lần, một lần yên, một lần ổ đĩa, mạng và điện hỏng ngẫu nhiên hơn hai trăm lần, rồi so hai cuốn sổ và hai điện thoại. 9 trong 12 cơn bão làm mất tin: trạm ghi vào sổ là đã báo trước khi báo, nên lượt nghe nào đứt ngang là tin ấy mất luôn. Nay lượt đứt ngang thì chỉ giữ bản ghi đã nghe, tin để lượt sau báo; 100 cơn bão sau đó không mất tin nào ([câu 36](docs/phan_bien.md#36-không-có-tin-thì-là-trại-yên-hay-máy-hỏng)).
- **Một lỗi có thể làm mất hết các lần mở tổ.** Trên Windows, phần mềm diệt vi-rút hay sao lưu có lúc giữ riêng một tệp vài giây. Đúng lúc ấy mà điện thoại gửi về một lần mở tổ thì trạm tưởng tệp chưa có, và ghi một tệp mới chỉ có lần mở đó. Nay trạm chờ; chờ một giây chưa được thì báo cho điện thoại gửi lại. Mã sáu số cũng vậy: trước đây có thể bị đổi, và mọi điện thoại phải nhập lại.
- **Một lỗi làm trạm câm hẳn.** Khóa bot chép tay hay dính một dấu cách ở cuối; mạng của quán, của nhà nghỉ hay trả về trang đăng nhập thay cho câu trả lời. Gặp một trong hai, trạm bỏ cả lượt nghe, lượt nào cũng vậy, và không nơi nào nhận được tin nữa; khóa bot còn hiện ra màn hình. Nay dấu cách được bỏ, câu trả lời lạ được coi như mất mạng: tin giữ lại, nơi khác vẫn nhận, và cửa sổ của trạm nói nơi nào chưa gửi được. Tìm ra lúc viết [trang nói trại được giữ kín tới đâu](SECURITY.md).
- **Một tổ hỏng thư mục không còn kéo cả trại theo.** Trước đây thẻ nhớ hỏng một chỗ là không tổ nào được nghe. Nay các tổ khác vẫn nghe, và điện thoại được báo tổ nào không đọc được. Thư mục hỏng ngay từ lần nghe đầu tiên, khi trạm còn chưa biết trong đó là một tổ hay cả một khu, cũng được báo.
- **Mỗi trại một trạm.** Lỡ chạy hai trạm trên cùng một thư mục thì tin nào cũng tới hai lần và hai bên ghi đè sổ của nhau. Nay trạm thứ hai tự dừng và nói vì sao. Cổng của trang đã có chương trình khác dùng thì trạm cũng nói ngay, thay vì chạy tiếp mà không có trang.
- **Máy thu tiếng cũng qua bão.** Khi thư mục của trại nằm ở máy khác, đường mạng khựng một nhịp là chương trình ghi từ micro tắt hẳn, và không ai ngồi đó để mở lại. Nay giờ ấy mất thì chịu, giờ sau vẫn ghi; tổ nào mở được thư mục thì vẫn được ghi.
- **Một lỗi chờ sẵn trên Windows.** Windows có danh sách riêng về loại tệp, và chương trình khác có thể đã sửa nó: khi đó tệp `.js` bị gọi là văn bản thường, trình duyệt không chịu chạy, trang của trạm trắng trơn. Nay máy chủ tự gọi tên mười lăm loại tệp của trang, và phép thử đòi loại nào cũng có tên.

**Trang**

- **Có hai bàn tay làm mẫu.** Trước đây nắp thùng, cầu ong và bình khói trong hình 3D tự bay; người chưa mở tổ lần nào không biết cầm vào đâu. Nay hai bàn tay đeo găng làm cả tám động tác: bóp bình khói, lùa dao vào khe, lật ngửa nắp, cầm hai đầu cầu nhấc thẳng lên, nghiêng ra nắng, dựng đứng rồi xoay. Tay chưa cầm được thì chưa có gì nhúc nhích. Lật mặt cầu cũng làm đúng hơn: tay giữ nguyên chỗ, nên lật xong thì thanh trên nằm dưới. Găng da có đường may, nếp gấp ở khớp và vết keo ong, tay áo vải có nếp nhăn, nên nhìn gần vẫn ra đồ thật. Thêm 89 kB, mỗi khung hình chậm đi 7%. Ngón nào ở đâu là nhóm tự đặt, chưa có người nuôi nào xem lại. Phim giới thiệu trên trang cũng quay lại đoạn mở tổ với hai bàn tay này.
- **Bị ong đốt thì làm gì.** Trang dạy người mới mở tổ mà chưa có dòng nào về chuyện này. Nay cạnh mọi động tác có sẵn câu *khó thở, sưng môi lưỡi, choáng: gọi 115 ngay*, bấm vào là có nút gọi và bốn việc: ai không nên mở, gỡ ngòi thế nào, làm gì trong lúc chờ, bị nhiều mũi thì sao. Đang đọc to thì câu ấy được đọc trước tiên; tờ treo ở trại cũng có. Theo năm tài liệu y khoa tìm trên PubMed ([hướng dẫn, mục 6](docs/huong_dan_nguoi_nuoi.md#6-mở-tổ-tám-động-tác)).
- **Đặt micro vào thùng cũng có hình làm mẫu.** Trước đây hướng dẫn chỉ viết *gắn khung lưới vào giữa cầu, luồn dây ra*: cắt bánh tổ thế nào, dây đi đường nào thì người đọc tự đoán. Nay có năm động tác, mỗi động tác một hình có tay làm mẫu, ở mục *Đặt máy* và trong hướng dẫn. Soạn tới đây mới thấy hình cũ vẽ sai với thực tế: dây chui thẳng từ trên xuống hộp thì nước mưa theo dây mà vào, và nắp đè lên dây. Nay dây qua rãnh ở mép thùng, võng xuống rồi mới lên hộp. Nhóm soạn, chưa làm thử trên tổ thật.
- **Thấy gì thì bấm vào hình đó.** Mở tổ xong, người nuôi phải đọc tám dòng chữ rồi mới biết mình đang gặp chuyện nào. Nay mỗi dòng có một hình chụp gần đúng dấu hiệu ấy: một trứng trong lỗ, lỗ trống, mũ chúa, một lỗ mấy trứng, nắp lõm và thủng, ve trên lưng ong, ong chết thè lưỡi, thùng trống. Hình có ở nút bấm, ở tờ treo tường và trong hướng dẫn; cả tám nặng 155 kB. Làm tới đây thì lộ ra hai chỗ sai. Bấm *Một lỗ có mấy trứng* thì hình 3D lại chỉ vào một bánh tổ trống: nay có bánh tổ của ong thợ đẻ, lỗ nào cũng mấy trứng, nắp nhô như đầu đạn. Bấm *Ong chết nhiều* rồi quay lại bước 3 lúc đang bật đọc to thì trang im luôn. Đây là hình vẽ để nhận ra, không phải ảnh chụp, và trang nói rõ như vậy.
- **Bước khó trong phiếu việc có tay làm mẫu.** Trước đây phiếu chỉ có chữ, mà có sáu chỗ đọc xong vẫn chưa hình dung được: đánh dấu rồi hạ cầu có trứng vào giữa tổ, kẹp lồng chúa vào khe giữa hai cầu, phủ tờ báo rạch khe rồi chồng thùng, kéo que thử xem có thành sợi không, úp lọ đường bột trên khay trắng, đưa thùng không hứng chùm ong bốc bay. Nay mỗi chỗ có một hình; cả sáu nặng 140 kB, chỉ tải khi mở đúng phiếu, mất mạng vẫn xem được. Bấm vào hình thì hai bàn tay làm cả động tác đó trong 3D, xoay được để nhìn từ phía khác; máy không chạy được 3D thì vẫn còn hình. Đóng cảnh nào là trả ngay phần card đồ họa của cảnh đó, vì điện thoại chỉ cho mở vài cảnh một lúc. Vẽ theo các bước đã có nguồn trong phiếu; chưa người nuôi nào xem lại.
- **Tờ hướng dẫn gửi được qua Zalo.** Tờ treo ở lán trước đây chỉ có bản để in, mà ít nhà có máy in; thứ người ta chuyền tay nhau trong nhóm là một tấm ảnh. Nay ở mục *Nhận báo trên điện thoại* có nút gửi cả tờ thành một ảnh 340 kB, đọc rõ trên điện thoại: bốn màu đèn, tám động tác, tám dấu hiệu kèm hình. Ảnh nằm sẵn trong máy nên mất mạng vẫn mở được bảng gửi.
- **Nói rõ thùng nào đặt được máy.** Người nuôi ong nội ở vùng cao hay để ong trong đõ, khúc gỗ rỗng có bánh tổ dính liền vách. Hướng dẫn trước đây không nhắc gì tới, đọc tới chỗ *rút một cầu* mới biết là không làm được. Nay ngay trên năm hình có một câu, và trong hướng dẫn có một bảng: thùng có cầu rời thì được, đõ thì chưa, tổ ong khoái và ong dú thì không.
- **Mượn trại thử.** Ai chưa có bản ghi nào thì mục *Trại của tôi* trống trơn, không thử được nút nào. Nay bấm một cái là có mười hai tổ: giờ ghi thật của bốn tổ, dời về hôm nay, đèn đúng bằng đèn mà bản Python đã chấm cho chính giờ đó. Trại thử luôn ghi rõ là trại thử, và tự biến mất khi bản ghi thật vào sổ.
- **Danh sách nói gì thì trang mở tổ nói đúng như vậy.** Đọc lại từng tổ của trại thử thì thấy hai chỗ cãi nhau. Tổ hôm qua thấy mũ chúa, danh sách ghi *chờ ngày hẹn*, mà bấm vào thì trang lại giục mở hôm nay: mở lúc đó là dễ hỏng chúa mới. Tổ tới hẹn mà đèn xanh thì danh sách bảo mở, trang trong bảo chưa cần. Nay ngày hẹn đi trước màu đèn ở mọi chỗ: danh sách, hình 3D, trang mở tổ, giọng đọc.
- **Tổ mà máy không nghe được thì có nhóm riêng.** Máy ghi ngừng, hay ghi mà hai ngày không ra tiếng ong, trước đây nằm lẫn trong dòng gập *chưa đủ bản ghi*, và trạm chỉ nhắn một lần. Nay trang và tin mỗi sáng đều ghi *Máy không nghe được tổ*, nói từ lúc nào và phải ra xem gì, tới khi máy nghe lại được.
- **Nút *Đọc to* đọc đúng danh sách.** Trước đây nó đọc theo thứ tự khác, lặp lại một lời dặn cho từng tổ, và đọc cả những tổ đang gập. Trại ví dụ: từ 299 chữ còn 168. Bật lượt đi thì nó đọc lượt đi, có giờ; ngày giờ đọc thành lời.
- **Tiếng lúc khỏe không còn mang ngày sau lúc máy báo.** Ba bản ghi mẫu chỉ có một tiếng khỏe khác, thu muộn hơn vài ngày. Nay ghi là *hôm khác*.
- **Đường đi trên mặt đất dễ theo hơn.** Chỗ nào người nuôi quay lại theo cùng một lối, mũi tên hai chiều trước đây đè lên nhau. Nay chiều nào cũng đi bên phải, như ngoài đường.
- **Danh sách tổ có đủ chỗ.** Ở màn hình máy tính xách tay, danh sách *Trại của tôi* bị các dòng phụ ép còn chừng một trăm điểm ảnh, xem được một tổ. Nay cả danh sách cuộn chung, việc hiếm dùng gập vào *Việc khác*.
- **Gọi tổ bằng tên gì cũng nhận ra.** Nhiều nơi gọi *thùng 12*, *đàn số 7* chứ không gọi *tổ*. Trên hình vẽ phẳng của trại, ô nào của trại ấy cũng chỉ hiện chữ *Thùng*, vì trang lấy năm chữ đầu. Nay trang bỏ phần gọi chung, để lại số. Tên dài như một câu thì được rút gọn trên hình 3D, khỏi che mất tên các tổ bên cạnh.
- **Chữ để to mấy cũng còn đủ.** Người mắt kém hay phóng to trang tới 150%, hoặc để chữ điện thoại cỡ lớn, và trang mở ngay trong Zalo hay Telegram cũng to theo cỡ chữ ấy. Khi đó mép phải của danh sách, của bước *Làm gì* và nút mở mục lục bị cắt, có chỗ mất 40 điểm ảnh. Nay chữ và nút tự xuống dòng: phần cho người nuôi không mất chữ nào, từ màn hình chỉ còn 240 điểm ảnh tới chữ to gấp đôi. Ai để chữ cỡ thường thì không thấy gì đổi. Đo bằng cách phóng chữ trong trình duyệt; chưa thử trên điện thoại thật.
- **Dùng được với màu tương phản cao của Windows.** Người mắt kém bật chế độ này thì Windows vẽ lại mọi trang bằng vài màu của họ và bỏ hết nền: đèn xanh, vàng, đỏ mất màu, nút mất viền, thanh chín ngày và vạch tiếng ong biến mất. Nay đèn giữ màu, nút có viền, nút đang chọn thì nổi lên. Thử bằng chế độ giả lập của Chrome, chưa thử trên máy Windows đang bật chế độ này.
- **Màn hình đầu tiên thôi nhảy.** Chín ngày của một tổ thật chạy qua thanh đèn, mỗi lần đổi chữ là cả khung cao thấp khác đi. Nay khung đứng yên ở mọi cỡ màn hình, và màu nào cũng có dòng *Vì sao*, kể cả xanh.
- **Trang tự khóa đường ra.** Trang vẫn nói không gửi âm thanh đi đâu, và đúng là không gửi. Nhưng một thư viện bị cài mã xấu, hay một lần sửa nhầm, là lời ấy sai mà không ai biết. Nay ngay đầu trang có một dòng dặn trình duyệt chỉ nói chuyện với chính nơi đã mở trang. Phép thử mở trang thật rồi thử gửi ra ngoài bằng sáu đường, cả sáu bị chặn. Hai đường mà không dòng dặn nào chặn được thì ghi rõ, và mã của trang không dùng tới ([câu 35](docs/phan_bien.md#35-ai-xem-được-sổ-và-nghe-được-tiếng-của-trại)).
- **Mở trang của trạm ngoài trại nhanh hơn.** Wi-Fi ngoài trại yếu, mà lần nào mở trang điện thoại cũng tải lại 192 kB. Nay máy chủ nén chữ và mã trước khi gửi, và trang chưa đổi thì không gửi lại: lần đầu từ 1.233 còn 745 kB, những lần sau còn 1 kB. Trong phép đo Lighthouse giả điện thoại yếu, mạng chậm, chữ đầu tiên hiện sau 1,4 thay vì 2,6 giây, điểm tốc độ từ 79 lên 94, lấy số giữa của ba lần đo.
- **Máy chủ của trạm cũng dặn thêm ba điều.** Tệp là gì thì trình duyệt chỉ được hiểu đúng như vậy, không trang nào khác được lồng trang này vào khung của mình, và không nơi nào khác biết người xem từ đâu tới.
- **Ảnh trong README chụp lại theo trại mới**, có bụi cây quanh; ảnh *trại của tôi* nay là một thẻ nhớ mười bốn tổ. Phim *mở tổ* nhẹ bớt một MB.

**Cho người muốn kiểm**

- **Sóng Wi-Fi của máy ghi có hại ong không.** Người nuôi hay sợ sóng, và sợ vậy không phải vô cớ. [Câu 44](docs/phan_bien.md#44-sóng-wi-fi-của-máy-ghi-có-hại-ong-không) kể lại người ta đã đo gì: phát lâu dài thì ong khó tìm đường về hơn, con non và tuổi thọ không đổi. Máy ghi tự ráp bật sóng chừng một phút mỗi giờ; bỏ bốn dòng Wi-Fi thì không bật lần nào, có phép thử giữ điều đó.
- **Có chỗ để kể lại kết quả ở trại thật.** Thứ dự án thiếu nhất là một lần mất chúa có ghi ngày. Nay kho có ba mẫu điền sẵn: chốt một phép thử trước khi mở tổ, kể lại kết quả, báo lỗi; kèm [trang góp sức](CONTRIBUTING.md). Lệnh chấm trại thật cũng biết quay mật hay dời trại không phải một lần mở tổ.
- **Trang và trạm được so từng tổ một.** 480 tổ có đủ kiểu sổ và đủ mọi việc: hai bên phải xếp mỗi tổ vào cùng một nhóm. Phép so này tìm ra trang chưa bỏ bản ghi mang ngày của tương lai như trạm vẫn làm; nay đã bỏ.
- **Bấm bừa mười một nghìn lần.** Một chương trình bấm, kéo, gõ vào mọi thứ trong tầm với, theo đường ngẫu nhiên, ở tám cỡ màn hình. Nó tìm ra một chỗ gãy: thẻ *Ghi việc vừa làm* còn mở sau khi bỏ trại thử, bấm tiếp là hỏng. Đã sửa; chương trình nằm trong bộ thử, gọi bằng tay với `BAM_BUA`.
- **Thử trước đêm giao thừa.** Trang và tin nhắn ghi ngày không kèm năm, mà dự án sẽ được dùng qua năm mới. Chạy lại cả bộ phép thử của trang như thể hôm nay là chiều 31/12 rồi 0 giờ 20 ngày 1/1: qua hết. Trạm cũng tính đúng ngày hẹn qua năm mới và qua 29/2.
- **Bộ thử của trạm cũng được đem thử.** Sửa sai mã ở 60 chỗ ngẫu nhiên, mỗi lần một chỗ, thì các phép thử nhận ra 40. Chín chỗ lọt lưới có thể làm hại người dùng nay đã có phép thử riêng ([cách làm](tests/README.md)).
- **Bốn lượt kiểm trên GitHub báo đỏ, và lượt nào cũng báo đúng.** Bản đẩy lên sáng 28/12 hỏng ở ba chỗ mà máy của nhóm không thử: Firefox không tua được phim quá phần đã tải, khi trang chạy từ máy chủ đơn giản; Safari lúc mất mạng có khi không đưa bộ phân tích cho người phụ thứ hai, và cả thẻ nhớ dừng ở bản đầu tiên; bảng loại tệp của phép thử trên Windows thiếu phim và phụ đề. Nay phim chưa tua được tới cuối thì tải trọn; người phụ nào không làm được thì bản ghi của nó được người khác nghe. Từ nay nhóm chạy cả phần Windows và Firefox thật trước khi đẩy lên. Hai lượt sau đỏ vì máy của nhóm khác máy của GitHub: một phép thử cần thư viện mà máy Windows trống không có; trên Python 3.13, một thư mục không mở được thì trạm lặng lẽ bỏ qua; và bốn phép thử đặt đồng hồ của trang mà quên ghi múi giờ, nên chỉ đúng ở máy chạy giờ Việt Nam. Nay lượt kiểm trước khi đẩy lên cũng chạy như vậy: Windows trống, Python 3.13, giờ quốc tế. Buổi chiều còn hai lượt đỏ nữa mà trang không hỏng: hai phép thử mới đòi máy không có card đồ họa vẽ 3D nhanh như máy thật, lần đầu ở Safari, lần sau ở Firefox; đã sửa hai phép thử đó.
- **Phiên bản 2.2.0** của phần mềm, trưa 28/12. Mô hình vẫn là 2.0.0, không con số đánh giá nào đổi.
- **Phiên bản 2.3.0**, chiều 28/12: hai bàn tay làm mẫu, hình cho từng dấu hiệu, tờ hướng dẫn gửi qua Zalo, bị ong đốt thì làm gì. Mô hình vẫn là 2.0.0, không con số đánh giá nào đổi.

## 27/12/2026

> **Mục tiêu:** bớt những chỗ làm người nuôi ong bỏ cuộc: mở trang, đeo găng, chọn máy ghi.\
> **Điểm nhấn:** trên Windows bấm đúp là mở, không phải cài gì; từ micro tới tin nhắn chạy trọn bằng một lệnh. Không đổi mô hình.

**Đo thêm**

- **Ong nội thì đèn không dùng được, nên trang thôi thắp (55).** Trước đây trang thắp đèn cho mọi tổ và chỉ nhắc "ong nội chưa đo" ở một dòng chữ nhỏ. Chưa có bản ghi ong nội kèm tình trạng chúa, nên nhóm thử phần thử được: ong nội đập cánh nhanh hơn, kéo tiếng lên cao như vậy thì đèn đổi màu ở 27 trong 100 giờ, luật cho phép 10. Nay lập trại có ô *Giống ong*; chọn ong nội thì trang và trạm giữ sổ, nhắc lịch mở mỗi tuần, báo khi tổ gần như im tiếng, còn phiếu việc có thêm dòng về bốc bay, ấu trùng túi, ong bắp cày ([câu 34](docs/phan_bien.md#34-nuôi-ong-nội-thì-dùng-được-không), [hướng dẫn, mục 9](docs/huong_dan_nguoi_nuoi.md#10-nuôi-ong-nội)). Thêm quy tắc 54 và 55.
- **Đàn bỏ đi hay chết (54).** Trạm từng nhắn "không có bản ghi, xem lại pin" khi đàn đã bốc bay, vì những bản không nghe thấy ong bị bỏ ra trong im lặng. Nay trang và trạm so độ to của tiếng ong với lúc chính tổ đó khỏe: ba bản liền chưa bằng một phần mười thì nhắn "tổ gần như im tiếng", kèm việc phải làm và một phiếu mới cho thùng trống. Trên bảy đàn còn ong, 76 ngày ghi âm, không lần nào báo nhầm; bắt trúng được bao nhiêu thì chưa đo được ([câu 33](docs/phan_bien.md#33-đàn-bỏ-đi-hay-chết-thì-máy-có-biết-không)). Thêm [quy tắc 53](reports/chung_cat/quy_tac.md).
- **Một con số đơn giản có thay được mô hình không (51, 52, 53).** Người có nghề sẽ hỏi 522 số để làm gì khi máy chỉ dựa vào một dải. Đối thủ khó nhất nhóm có sẵn, độ chênh giữa mười hai đoạn của một phút, được 0,86 ở cả tổ lạ lẫn máy ghi lạ, hơn mô hình. Nhưng nhóm chọn nó sau khi đã nhìn bốn tổ; chọn lại mà không nhìn thì còn 0,67 ở tổ lạ, mô hình 0,81. Ở máy ghi lạ hai bên cùng 0,69, nên điều này vào [phần giới hạn của README](README.md#giới-hạn) ([câu 7](docs/phan_bien.md#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa)). Thêm [quy tắc 52](reports/chung_cat/quy_tac.md).
- **Một nhãn do người định (50).** Giờ "đàn đã nhận chúa" trong dữ liệu do người xem phim ghi, mỗi ngày một lần. Dời nó đi rồi chấm lại: sớm hơn một ngày thì không đổi gì; muộn hơn một ngày thì 0,81 còn 0,76, học lại từ đầu còn 0,63. Luật cho phép đổi 0,03, nên điều này vào [phần giới hạn của README](README.md#giới-hạn) ([câu 5](docs/phan_bien.md#5-dữ-liệu-gốc-có-lỗi-gì-không)). Thêm [quy tắc 51](reports/chung_cat/quy_tac.md).
- **Máy ghi tự chỉnh âm lượng (49).** Nhiều máy tự vặn to vặn nhỏ, mà mô hình lại nghe độ đều của tiếng. Dựng một máy như vậy bằng máy tính rồi cho cả bộ bản ghi đi qua: đèn đổi màu ở 9 trong 100 giờ, luật cho phép 10. Người nuôi không phải làm gì thêm ([câu 29](docs/phan_bien.md#29-máy-ghi-tự-chỉnh-âm-lượng-thì-đèn-có-còn-đúng-không)). Dấu hiệu để trang tự nhận ra loại máy này thì không đạt, nên không đưa vào.
- **Tiếng lúc khỏe dùng được bao lâu.** Chưa ai hỏi, và dữ liệu chỉ trả lời tới ngày thứ 30: tới đó đèn vẫn đúng như trước. Nay README, hướng dẫn và sổ của tổ nói rõ giới hạn này ([câu 28](docs/phan_bien.md#28-mở-tổ-thấy-khỏe-có-nên-lấy-tiếng-mới-làm-chuẩn-không)).

**Tính ra tiền**

- **Gắn máy có đáng tiền không.** Trang tính được số giờ đỡ, nhưng chưa ai đổi số giờ ấy ra tiền máy. Nay có: kéo thanh tiền công, trang trả lời máy giá bao nhiêu thì đáng. Với 30.000 đồng một giờ, riêng công đỡ được trong hai năm chỉ đủ một máy 170.000 đến 300.000 đồng, trong khi máy mua sẵn giá 2,3 triệu. Vậy lời khuyên đổi: thử một hai máy trước, đừng mua cho cả trại ([câu 30](docs/phan_bien.md#30-gắn-máy-cho-mọi-tổ-thì-có-đáng-tiền-không)).
- **Vì vậy viết luôn một máy ghi giá rẻ.** Bốn mạch hết 307.000 đồng, cùng loại bo và micro với hai máy đã ghi ra dữ liệu học. Kho nay có [sơ đồ nối dây, chương trình và cách thử](docs/may_ghi_tu_rap.md). Chương trình chạy trọn một tuần trong máy giả lập, không mất giờ nào, không lệch mẫu nào; quên thẻ, tuột dây, mất điện đều tự chạy tiếp. Chưa ráp chiếc nào thật.
- **Nối nó với trạm.** Trại có Wi-Fi thì máy ghi tự gửi bản ghi về trạm và lấy giờ của trạm, không ai phải đi lấy thẻ. Đã thử trọn đường: tiếng ong thật vào micro giả, qua mạng, tới trạm và mô hình thật, ra tin nhắn đúng tổ đúng khu. Rớt mạng thì gửi bù. Ai cũng chạy lại được bằng một lệnh, không cần phần cứng: `python scripts/thu_tron_duong.py`.
- **Phép thử đó bắt được một lỗi cũ.** Khu tên ngắn như *Khu Đồi*, *Khu Ao* bị trang và tin nhắn viết thành *Khu DOI*, *Khu AO*, vì máy tưởng đó là mã khu. Đã sửa ở cả hai nơi.

- **Khâu nào đã thử, khâu nào chưa.** Phần kỹ thuật của trang nay mở đầu bằng [một dải năm khâu](README.md#mục-tiêu-và-đã-tới-đâu): nghe, gửi, so, nhắn, mở tổ. Dưới mỗi khâu ghi phần đã thử và phần chưa, để người chấm khỏi phải tự gom từ nhiều trang.

**Trạm nhẹ hẳn, iPhone đời cũ dùng được**

- **Trạm chạy trên máy tính nhỏ giá rẻ.** Trước đây muốn chạy trạm phải cài cả bộ thư viện dùng lúc học. Nay trạm và máy chủ đọc đúng tệp mô hình của trang, chỉ bằng numpy: cài 71 MB, sẵn sàng trong chưa tới nửa giây (trước là 2,8 giây), nghe một bản năm phút hết 0,6 giây trên một nhân, bộ nhớ từ 770 MB còn 204 MB. Kết luận giống hệt bản đầy đủ trên 36 bản ghi thử ([câu 22](docs/phan_bien.md#22-trang-web-và-bản-python-có-cho-cùng-kết-quả)). GitHub chạy lại trạm trên chip ARM64 ở mỗi lần đẩy lên; chưa chạy trên Raspberry Pi thật.
- **Đặt trạm bằng một lần bấm đúp.** Trước đây muốn trạm tự nhắn phải mở cửa sổ lệnh, đặt biến môi trường, rồi tự tạo việc trong Task Scheduler, quá khó với người chỉ quen nuôi ong. Nay trên Windows bấm đúp `mo-tram.cmd`, trả lời ba câu: thư mục ở đâu, điện thoại nào nhận tin, có tự chạy khi bật máy không ([cách làm](docs/tram_o_trai.md#4-chạy-trạm)). Trạm cũng tự giữ cho Windows không ngủ, vì máy ngủ thì trạm không nghe được. GitHub bấm thử trên một máy Windows thật ở mỗi lần đẩy lên, điện thoại thì vẫn là máy chủ giả.
- **Tin về thẳng Zalo.** Tới trưa nay hướng dẫn còn viết Zalo chỉ cho doanh nghiệp đã được duyệt gửi tin tự động. Đọc lại trang của Zalo thì điều đó không còn đúng: ai cũng tạo được một bot miễn phí. Nay lúc đặt trạm có thêm lựa chọn Zalo, bốn bước, không phải cài thêm ứng dụng nào ([cách làm](docs/tram_o_trai.md#4-chạy-trạm)). Zalo không giữ được tin hẹn giờ, nên trạm nói rõ: máy trạm tắt thì chỉ ntfy báo được. Mới thử với một máy chủ giả làm đúng theo tài liệu của Zalo, chưa gửi qua Zalo thật.
- **Ai mới cài Python hôm nay cũng đặt được trạm.** Trang python.org nay đưa bản 3.15, mà thư viện tính toán trạm dùng ra đời trước đó nên không có bản cho 3.15: cài sẽ hỏng, rồi trạm lại khuyên "xem lại mạng". Nay trạm nhận Python từ 3.11 đến 3.15, mỗi bản có thư viện hợp với nó, cùng câu trả lời; Python lạ hơn thì trạm nói đúng việc phải làm. Máy Windows của GitHub cài thử bằng 3.15 mỗi lần đẩy lên.
- **Mở trang của trạm trên điện thoại: quét một mã.** Trước đây phải gõ một dãy số, và nhãn dán thùng in từ chính máy chạy trạm thì không có mã quét. Nay bấm **Mở trên điện thoại** là hiện mã, còn nhãn in ở đó tự mang địa chỉ của trạm.
- **Trang trên iPhone đời cũ.** Mở bằng nhân của Safari 15 (iPhone 6s, 7) thì nút mất viền, thùng ong nhỏ một nửa, và không nghe được bản ghi mẫu nào, vì iPhone trước iOS 18.4 không đọc tệp OGG. Nay màu và hình giống máy mới, trang tự đọc tệp OGG bằng bộ đọc 41 KB của mình. Kèm một lời dặn cạnh sổ: Safari có thể tự xóa sổ khi bảy ngày không mở trang, nên thêm trang vào màn hình chính. Mới thử bằng nhân trình duyệt trên máy tính, chưa thử trên iPhone thật.

**Lúc nào khoan tin đèn**

- **Máy nổ, đường xe, loa cạnh trại (58).** Mưa, gió, keo ong đã thử, còn tiếng ồn do người làm ra thì hướng dẫn chưa có một chữ nào. Dựng ba tiếng bằng máy tính, phủ lên bản ghi thật: to ngang tiếng ong sáu giờ thì đèn sai ở 21 đến 27 trong 100 giờ; máy nổ dời ra xa gấp ba, loa và đường xe xa gấp mười thì hết hại. Điều không ai ngờ: nặng nhất là lỡ ghi *tiếng lúc khỏe* khi máy nổ đang chạy, đèn về sau sai ở 74 trong 100 giờ, hơn cả mưa to. Nay trang, hướng dẫn, trạm và tờ treo ở lán đều dặn tắt máy nổ, tắt loa trước khi ghi tiếng khỏe, và mục *Đặt máy* có ba tiếng mẫu để người nuôi tự so xem chỗ đặt có quá ồn không; lúc đánh dấu tổ khỏe, trang hỏi luôn trời có khô, xung quanh có yên không, còn trạm thì nhắn hỏi một lần khi vừa đủ tiếng để so ([câu 38](docs/phan_bien.md#38-trại-cạnh-đường-cạnh-máy-nổ-nhà-có-loa-thì-đèn-có-còn-đúng-không)). Thêm [quy tắc 58](reports/chung_cat/quy_tac.md).
- **Lỡ ồn một giờ lúc ghi tiếng khỏe cũng phải ghi lại (59).** Người nuôi sẽ hỏi: máy bơm mới chạy có một giờ, có phải làm lại không? Có. Một giờ lẫn vào mười hai giờ đã làm sai tới 13 trong 100 giờ về sau. Lấy trung vị thay trung bình cho bền cũng không cứu được, lại đọc kém hơn hẳn (0,58 thay vì 0,70). Cùng lúc lộ ra chỗ yếu nhất của cả cách làm: không ồn gì, chỉ bớt một giờ mốc, đèn cũng đổi màu ở 9 trong 100 giờ. Điều đó nay nằm ở [câu 39 phần phản biện](docs/phan_bien.md#39-mốc-là-trung-bình-của-mười-hai-giờ-sao-không-lấy-trung-vị-cho-bền).
- **Micro hỏng thì thay cùng loại là dùng tiếp (62).** Hướng dẫn từng bảo đổi micro nào cũng mở tổ ghi lại tiếng khỏe, một lời suy ra chưa ai đo. Thử bằng máy tính: thay cùng loại thì đèn ra màu khác ở 7 trong 100 giờ, trong mức cho phép; đổi loại thì 14 đến 23, phải ghi lại. Người mua nay biết phải hỏi gì: dải tần bắt đầu từ 70 Hz hay thấp hơn, đừng dùng tai nghe gọi điện ([câu 42](docs/phan_bien.md#42-đổi-micro-hay-mua-micro-loại-khác-thì-đèn-có-còn-đúng-không)).
- **0,81 dựa bao nhiêu vào đúng mười hai giờ đầu (60).** Thử mọi cách lấy mười hai giờ khỏe khác: ở giữa là 0,76, chín phần mười nằm giữa 0,64 và 0,84. Hai lần ghi tiếng khỏe của cùng một tổ cho đèn khác màu ở 36 trong 100 giờ, mỗi lần chỉ ba bản thì 48. Từ nay 0,81 kể kèm hai con số ấy, và điều này đứng trong phần giới hạn của README. Trang, trạm và hướng dẫn thôi nói "ít nhất ba bản": phải đủ mười hai, dưới sáu thì trang và tin nhắn nói thẳng là đèn chưa chắc ([câu 40](docs/phan_bien.md#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không)). Thêm [quy tắc 60](reports/chung_cat/quy_tac.md)
- **Thử nói đèn nào chắc, và thua (61).** Có bảy tổ đỏ thì ai cũng muốn biết tổ nào đỏ thật. Gọi là chắc khi điểm cách vạch hơn hai lần sai số của mốc: nghe hợp lý mà không đạt luật, vì mốc khác vẫn đổi màu 15 trong 100 giờ *chắc*, và đèn đỏ *chắc* lại đúng ít hơn. Nên trang không gắn nhãn ấy cho đèn nào ([câu 40](docs/phan_bien.md#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không))
- **Điểm không phải phần trăm.** Con số này đã có trong bảng từ lâu mà chưa câu nào kể ra: đổi điểm ngày sang phần trăm thì chỗ máy nói từ 90% trở lên, chỉ 56 trong 100 giờ thật có chuyện. Phần lớn là bốn ngày đầu sau khi đàn S4 nhận chúa mới: chuyện đã qua, tiếng chưa kịp trở lại. Trang vốn không ghi phần trăm; nay nói rõ vì sao ([câu 41](docs/phan_bien.md#41-điểm-của-máy-có-phải-là-phần-trăm-chắc-chắn-không)), và ba chỗ trong tài liệu gọi điểm là "xác suất" đã sửa.
- **Câu bốn tổ không trả lời nổi thì viết sẵn luật cho trại thật.** Tiếng khỏe ghi dài gấp đôi có làm đèn vững hơn không: S3 nói có, S1 nói không. Nay lệnh chấm trại thật trả lời được câu đó từ chính cuốn sổ, người nuôi không phải làm thêm gì, và luật nhận hay bỏ nằm sẵn trong [thử máy ở một trại thật](docs/thu_o_trai.md#5-câu-hỏi-thứ-hai-tiếng-khỏe-ghi-bao-lâu-thì-vững) trước khi có tổ mới nào.
- **Báo nhầm hai lần liền thì máy tự nghi chính nó.** Hai lần đèn đỏ mà mở ra tổ đều khỏe thì sổ của tổ hỏi lại ba điều: lưới micro có bị keo bịt, chỗ đặt có ồn, tiếng khỏe có ghi lúc mưa, lúc ồn hay chưa đủ mười hai bản. Trúng điều sau cùng thì bấm ngay ở đó để ghi lại; không trúng thì giữ nguyên, vì thay vô cớ làm máy bỏ sót nhiều hơn (47). Đọc lại thì lộ một chỗ xui sai: đàn vừa nhận chúa mới cũng cho hai lần đỏ như vậy, mà ghi lại tiếng khỏe lúc đó là hại ([câu 28](docs/phan_bien.md#28-mở-tổ-thấy-khỏe-có-nên-lấy-tiếng-mới-làm-chuẩn-không)). Nay trong bảy ngày kể từ lần đầu thấy lại trứng, trang bảo chờ. Chỉ những lần mở sau lần mất chúa gần nhất mới được tính.
- **Một tờ giấy cho ngày đặt máy.** Cả ba phép thử chiều nay cùng chỉ một chỗ: mọi thứ dựa vào tiếng khỏe ghi hôm đặt máy, mà hôm đó người nuôi đeo găng, tay dính mật, không cầm điện thoại đọc hướng dẫn. Nay có [một mặt A4 mang theo](docs/to-ngay-dat-may.pdf): đặt micro ở đâu, chỗ nào quá ồn, năm điều phải đủ mới được ghi, mỗi tổ một dòng để đánh dấu. In từ trang thì tên các tổ của trại có sẵn.
- **Ném 240 cuốn sổ kỳ quặc vào trang.** Sửa lời khuyên ở trên thì chính bản sửa lại sinh lỗi: có một thứ tự các lần mở làm sổ của tổ không hiện được. Đọc lại mã mới thấy, vì phép thử cũ chỉ có những cuốn sổ gọn gàng. Nay mỗi lần đẩy lên, trang phải mở hết 240 tổ dựng ngẫu nhiên: thiếu tiếng khỏe, sai giờ, im tiếng, mở rồi thấy đủ thứ, tên có dấu ngoặc. Bản có lỗi bị bắt ở cả ba trại thử.
- **Ném 513 tệp tiếng hỏng vào trạm và trang, lộ ba lỗi nặng.** Thẻ nhớ sắp hỏng chỉ cần sai một byte ở đầu tệp là tệp tự nhận ghi hai tỉ mẫu mỗi giây: trạm đi xin 320 GB bộ nhớ rồi chết, bật lại thì chết tiếp vì đúng tệp đó. Tệp FLAC bỏ dở vì mất điện không ghi độ dài, làm trạm đếm mãi không xong. Trên trang, một tệp như vậy làm cả thẻ dừng giữa chừng và báo nhầm là lỗi mạng. Nay tệp nào hỏng chỉ mất tệp đó, có lời nói rõ vì sao; tệp WAV hay FLAC bỏ dở vì mất điện thì nghe được phần đã ghi. Trang và trạm nói cùng một lời, và cả bộ tệp hỏng này thành phép thử chạy mỗi lần đẩy lên.
- **Gom mười bốn phép thử vào một hình.** Mưa, gió, keo ong, tiếng ồn, tệp nén, máy tự chỉnh âm lượng, ghi thiếu giờ: mỗi thứ nằm ở một câu phản biện riêng, muốn biết thứ nào nặng nhất thì phải đọc tám câu. Tám vòng ấy cùng một thước đo và cùng một mức cho phép viết trước, nên nay xếp được cạnh nhau: ba thứ không hại, mười một thứ làm đèn sai, nặng nhất là tiếng khỏe ghi trong tiếng máy nổ (74 trong 100 giờ), đường xe ồn suốt ngày đêm (56), mưa to (53) và lưới micro bị bịt (47). Phần kỹ thuật của trang có đủ con số; phần người nuôi có đúng những thứ đó, viết thành việc phải làm. Cả hai và [hình trong README](README.md#giới-hạn) lấy từ một chỗ, nên không lệch nhau được.

**Keo ong và micro**

- **Lưới micro bị keo bịt thì đèn sai mà máy không tự biết (57).** Dựng bằng máy tính một tấm lưới bịt dần: còn một trong hai mươi lỗ thì đèn đã đổi màu ở 47 trong 100 giờ. Nhóm thử một dấu hiệu để máy tự nhận ra; nó chưa báo nhầm lần nào nhưng chỉ bắt được một trong ba mức bịt, nên không đưa vào. Thay vào đó, việc cạo lưới nay nằm trong động tác cuối của mỗi lần mở tổ, trên trang, trong hướng dẫn và trên tờ treo ở lán. Trước đây nó chỉ nằm trong bảng xử lý sự cố.

**Ít tiền thì chia máy**

- **Một hộp máy đi vòng được tới bốn tổ (56).** Micro để yên trong từng tổ, hộp rút ra mỗi ngày sang tổ kế. Chia bốn thì tiền mạch còn 111.000 đồng một tổ và tiền công hai năm trả hết; đổi lại, mất chúa trung bình 83 giờ mới biết thay vì 27, và 29 trong 100 lần không có tin. Mục *Tiết kiệm công* để ba con số ấy cạnh nhau, vì cách rẻ cũng là cách chậm. Chia hai là dở nhất: công dời hộp ăn gần hết chỗ đỡ được.

**Im lặng không phải là yên**

- **Trạm mất điện, mất mạng, bị tắt thì điện thoại tự báo.** Trước đây chỗ này chỉ có một lời dặn: sáng nào không có tin thì ra xem máy. Nay mỗi giờ trạm gửi sẵn cho ntfy một tin hẹn giờ và tin sau thay tin trước; trạm im quá 12 giờ thì không còn ai hoãn tin đó nữa. Thử cúp điện ở sáu giờ khác nhau: lần nào điện thoại cũng biết trong vòng 24 giờ, không lần nào bị réo ban đêm; trạm chạy đều hai ngày thì không tin nào lọt ra.
- **Trang mở sẵn thôi giữ đèn cũ trong im lặng.** Điện thoại không nối được với trạm thì trang ghi rõ đèn là của lúc mấy giờ.
- [Câu 36](docs/phan_bien.md#36-không-có-tin-thì-là-trại-yên-hay-máy-hỏng) kể từng khâu từ micro tới điện thoại: khâu nào hỏng thì ai báo, sau bao lâu, và chỗ nào còn hở.

**Tự kiểm bằng tai**

- **Thi nghe với máy.** Nói "phải ghi cả ngày" thì ai cũng gật, nhưng ít ai tin cho tới khi tự nghe. Nay cuối mục *Kết quả* có một trò sáu lượt: nghe một phút của tổ thật, bên cạnh tiếng lúc chính tổ đó khỏe, rồi đoán; sau đó mới hiện sổ nuôi thật, máy nghe đúng phút đó đoán gì, và máy nghe cả ngày đoán gì. Đếm trên cả 26 lúc: nghe một phút máy đúng 13, như tung đồng xu; nghe cả ngày đúng 19. Lúc nào không có tiếng khỏe để so, hay chưa đủ bản ghi, thì không đưa vào; không lúc nào bị bỏ vì kết quả xấu.

**Người lạ không vào được**

- **Trang của trạm có khóa.** Trước đây ai cùng Wi-Fi cũng xem được sổ, nghe được bản ghi, có khi có cả tiếng người nói cạnh thùng, và ghi được một lần mở tổ; tài liệu có nói, nhưng nói không thay được khóa. Nay trạm tự đặt mã sáu số, mỗi điện thoại nhập một lần, hoặc quét ô vuông trên màn hình máy trạm thì khỏi nhập ([cách dùng](docs/tram_o_trai.md#4-chạy-trạm), [câu 35](docs/phan_bien.md#35-ai-xem-được-sổ-và-nghe-được-tiếng-của-trại)). Khóa này chặn người tò mò, không chặn người nghe lén được mạng.

**Đỡ phải tìm, đỡ phải nhớ**

- **Tổ đã mở, đã hẹn ngày thì thôi giục.** Đây là một lỗi của chính nhóm: mở tổ đỏ, thấy mũ chúa, trang dặn để yên 28 ngày, nhưng sáng hôm sau trang và trạm lại bảo mở. Nay tổ đó nằm riêng ở mục *Đã mở, chờ ngày hẹn*, tới ngày mới nhắc; đèn xấu đi sau lần mở thì vẫn giục. Ghi trên một điện thoại là trạm biết, nên cả trại cùng thấy và không ai mở lại lần nữa ([cách làm](docs/tram_o_trai.md#5-trạm-nhắn-gì-khi-nào)).
- **Mở trang là thấy ngay việc của hôm nay.** Trước đây người đã lập trại mở lại trang thì gặp tổ ví dụ của nhóm trước, còn danh sách trại mình nằm dưới hơn hai màn hình điện thoại. Nay dòng đầu trang nói luôn mấy tổ cần mở, tổ nào, ở khu nào, kèm một nút tới danh sách có lý do ([ảnh](docs/huong_dan_nguoi_nuoi.md#5-nhận-lời-nhắc)). Người mới vào lần đầu không thấy dòng này. Số tổ cần mở cũng hiện trên tên thẻ trình duyệt, và trên biểu tượng ở màn hình chính nếu điện thoại cho phép (phần này chưa thử trên điện thoại thật).
- **Hình trại rõ và thật hơn.** Nhìn lại cả trang bằng mắt người mới thì trại là hình yếu nhất: cỏ như tô màu nước, thùng như lơ lửng. Nay cỏ mọc thành bụi, trong khu cắt ngắn, lối đi trơ đất, gầm thùng tối, bóng lá chỉ rơi ngoài khu nên không che tổ nào. Đo trên cùng một góc, chỗ cỏ rõ nét gấp 3 tới 4 lần; tệp phải tải không nặng thêm, mỗi khung hình tốn thêm khoảng một phần mười.
- **Nghe được ngay trong tin nhắn.** Tin của trạm vẫn chỉ chỗ nghe bằng tên tệp và số giây, mà đang ở ngoài trại thì không ai mở tệp. Nay bật một công tắc là sau tin chữ có mười giây tiếng: lúc tổ khỏe, rồi lúc máy báo, to bằng nhau. Mặc định tắt, vì tiếng phải đi qua máy chủ của ntfy hay Telegram ([cách bật](docs/tram_o_trai.md#4-chạy-trạm)). Mới thử với máy chủ giả đứng thay hai nơi đó.
- **Trang tự đếm lịch mở định kỳ.** Ở hơn mười chỗ, trang và tài liệu dặn "đèn xanh vẫn phải mở định kỳ", mà không chỗ nào giúp giữ lịch đó. Nay tổ nào lâu chưa mở thì hiện ra ở một mục riêng, kèm số ngày, và xếp được luôn vào lượt đi, sau các tổ đỏ. Số ngày do người nuôi chọn.

**Dùng được ở trại lớn**

- **Dựng một cuốn sổ 100 tổ, tám khu, ba tháng ghi mỗi giờ (216.000 bản)** rồi mở trang ra dùng, thì lộ ba lỗi. Danh sách trại mất 0,6 giây để vẽ lại, mà nó vẽ lại mỗi phút và sau mỗi bản ghi mới; nay mất một phần trăm giây. Thẻ nhớ có hơn 20.000 tệp thì phần dư bị bỏ mà trang không nói, nên trại 40 tổ ghi một tháng sẽ mất tiếng của hơn mười tổ; nay nhận tới 200.000 tệp, đã thử với 28.800. Sổ nặng hơn 120 MB thì lưu ra được mà không mở lại được; nay mở được tới 400 MB.
- Trại có hơn sáu khu thì nút khu thu lại một dòng, để danh sách tổ không bị đẩy khuất. Hình 3D trên điện thoại vẽ được 80 tổ; nay trang nói rõ tổ nào không có trong hình, và không bao giờ bỏ tổ đỏ hay vàng ([ảnh trại 100 tổ](docs/huong_dan_nguoi_nuoi.md#4-lập-trại-đưa-cả-thẻ-nhớ-vào-một-lần)).

**Dùng được lúc đang đeo găng**

- *Đọc to* nay là một chế độ. Trước đây đọc xong một động tác là im, phải mò lại đúng cái nút nhỏ dưới chân trang. Nay bật một lần ở góc hình; bấm *Tiếp* tới đâu máy đọc tới đó, qua cả bốn chỗ cần nhìn và phiếu việc phải làm. Các nút phải bấm to thành 72 điểm ảnh.

**Nhìn rõ hơn, giống thật hơn**

- Trên máy tính bảng, danh sách bản ghi có chữ đè lên nhau, và ô giờ của lượt đi dính vào dòng chữ bên dưới. Đã sửa. Từ nay GitHub tự đo khoảng cách giữa chữ và khung ở năm bề ngang màn hình, trong từng trạng thái của trang ([bộ thử](tests/test_in_browser.py)).
- Ảnh và phim ngắn trong README chụp lại theo trang bây giờ.
- Một phép thử trên GitHub lúc đỏ lúc xanh, và lần ra một lỗi thật: ở máy tắt hiệu ứng chuyển động, mỗi lần bấm *Ngoài nắng* có 955 chuyển màu cùng chạy, máy chậm thì chữ giữ màu cũ thêm vài khung hình. Nay màu đổi ngay. Từ nay phép thử nào hỏng thì tên nó hiện trên trang của lượt chạy, ai cũng đọc được.
- Thêm [đường đi bảy phút cho người chấm](docs/xem_trong_7_phut.md): phút nào bấm vào đâu, nhớ câu gì, và bốn câu hay bị hỏi nhất. Bộ thử bấm đúng từng nút mà trang đó nêu tên.
- Thêm [một tờ A4 tóm tắt cả dự án](docs/tom-tat-mot-trang.pdf) để in hay đưa cho người chấm. Mọi con số trên đó lấy thẳng từ báo cáo; số trong báo cáo đổi mà tờ này chưa in lại thì bộ kiểm báo lỗi.
- Bóng cây trong hình trại nay có hình lá, mọc thành chùm, nắng lọt qua giữa. Trước đây là những hình thoi to, nhìn gần thấy giả.
- **Phim giới thiệu 95 giây.** Người mới tới chưa có bảy phút để đi một vòng; nay có [một đoạn phim](web/static/film/gioi-thieu.mp4?raw=true) kể từ micro trong tổ, tới lúc đèn đỏ, tới tin nhắn, tới lúc mở tổ và thấy mũ chúa. Chữ to trên hình, tiếng là tiếng ong thật của tổ S4. Phim nói luôn cả chỗ chưa được: sang trại khác thì chưa hơn đoán mò. Con số trong phim lấy thẳng từ báo cáo, báo cáo đổi mà phim chưa quay lại thì bộ kiểm báo lỗi. Trang chỉ tải phim khi có người bấm.
- **Soi lại từng màn hình, sửa ba chỗ yếu nhất.** Màn đầu trên máy tính dồn hết chữ lên sát thanh trên, còn nền dưới thùng ong bị cắt ngang một đường; nay chữ đứng ngang thùng và nền tan dần, xem ở sáu cỡ màn hình đều cân. Trò *Thi nghe với máy* từng là một ô trống với mỗi nút *Bắt đầu*; nay lượt đầu mở sẵn, cuộn tới là nghe được. Trong ba con số về đèn đỏ (68, 97 và 32) trước chỉ con đầu có hình; nay con nào cũng có, và thấy ngay trả từng dải tiếng về thì mỗi dải làm tắt bao nhiêu giờ.
- **Quanh trại 3D nay có bụi cây**, một phần đang nở hoa. Trước đây các thùng đứng giữa bãi cỏ trống trơn, nhìn như sa bàn. Bản đầu làm mỗi khung hình lâu hơn hai phần ba, nên làm lại: chỗ khuất không vẽ nữa, và ở khổ máy tính lẫn khổ điện thoại thời gian vẽ gần như lúc chưa có cây. Bụi chỉ mọc phía sau và hai bên, không che thùng, biển khu hay vòng đỏ nào.

**Mở được mà không phải cài gì**

- **Micro trong hình 3D nay đúng như hướng dẫn.** Hướng dẫn dặn bọc micro trong khung gỗ căng lưới thép, còn hình 3D lại vẽ một hộp nhựa trắng có đèn, dán thẳng lên bánh tổ: làm theo hình thì vài tuần sau ong trét keo kín. Nay trong hình là đúng cái khung 10 × 10 cm ấy, nhìn qua lưới thấy micro treo bên trong; đèn chỉ còn ở hộp ngoài vách. Ảnh tĩnh, tờ treo ở lán, ảnh và phim trong README chụp lại hết.
- **Làm lại đúng theo README trên một bản tải mới.** Tải kho từ GitHub, dựng môi trường trống, chạy đủ các lệnh của [phần tự kiểm chứng](README.md#tự-kiểm-chứng). Lộ một chỗ: trên Linux, cài theo mặc định chiếm 5,6 GB đĩa, phần lớn là thư viện cho card NVIDIA mà các lệnh đó không dùng tới. Nay `requirements.txt` mở đầu bằng dòng cài bản nhẹ, và GitHub cài đúng bằng dòng đó mỗi lần đẩy lên.
- **Soi thư viện theo danh sách lỗ hổng đã biết.** Bốn thư viện lên bản vá. Hai thư viện giữ nguyên vì mô hình phát hành tính bằng đúng bản đó; [vì sao vẫn dùng được](docs/quan_ly_van_hanh.md#6-chạy-lại-từ-đầu).
- Trên Windows, bấm đúp `mo-trang.cmd` là trang mở. Trước đây phải cài Python rồi gõ lệnh, người nuôi ong khó qua được bước này. Tệp dùng thứ có sẵn trong Windows, chỉ cho chính máy đó vào, và không đưa ra tệp nào ngoài trang. Mỗi lần đẩy lên, một máy Windows thật của GitHub bấm thử, so từng tệp của trang rồi mở bằng Edge ([bộ thử](tests/test_launcher.py)).

**Mã nguồn dễ đọc hơn**

- **Tách hai tệp mã dài nhất của trang.** `field.js` từng là một hàm dài hai nghìn dòng, `app.js` thì một nghìn chín trăm dòng: người khác khó đọc, khó sửa. Nay mỗi việc một tệp, thêm mười lăm tệp mới, tệp dài nhất trong số đó 493 dòng; [hướng dẫn vận hành](docs/quan_ly_van_hanh.md) kể tệp nào làm việc gì. Trang chạy y như cũ, mọi phép thử trong trình duyệt vẫn qua. Các tệp được gọi cùng một lúc thay vì lần lượt, nên trên đường mạng yếu, danh sách hôm nay hiện sau 6,9 giây thay vì 7,4.
- **Tách hai hàm dài nhất của hình 3D.** Hàm dựng trại dài 936 dòng, hàm dựng một thùng dài 886 dòng. Nay mã chia hai thư mục, `hive/` và `yard/`, mỗi tệp một việc: đứng đâu, cỏ, bụi cây, biển tên, đàn ong, dây micro, máy quay; hai hàm ấy còn 170 và 289 dòng. So hình trước và sau ở 34 lúc của sáu cảnh, từng điểm ảnh đều trùng. Lúc tách còn thấy một lỗi cũ: cỏ dưới bóng cây không tối theo bóng; đã sửa.
- **Mở thư mục nào cũng biết trong đó có gì.** Bảy thư mục trước đây chỉ là một dãy tên tệp; nay mỗi thư mục có một trang ngắn: tệp nào làm gì, bắt đầu từ đâu. Thêm hay bỏ một tệp mà quên sửa trang ấy thì bộ kiểm báo lỗi ([mục lục](README.md#tài-liệu)).

## 26/12/2026

> **Mục tiêu:** người nuôi ong nhìn là biết tổ nào ở khu nào cần mở, vì sao, mở ra nhìn chỗ nào; người làm kỹ thuật kiểm lại được từng lời máy nói.\
> **Điểm nhấn:** máy báo đỏ vì dải 300–600 Hz: trả riêng dải này về như lúc khỏe thì 97 trên 100 giờ đỏ tắt. Nhưng 74 trong 77 giờ báo nhầm cũng vì chính dải đó. Không đổi mô hình.

**Phần cho người nuôi** (không có thuật ngữ, có kiểm thử giữ điều đó)

- *Trại hôm nay:* trại 3D chia theo khu, tổ có vấn đề được khoanh đỏ, danh sách bên cạnh nói vì sao. *Xếp lượt đi* đánh số tổ mở trước, tổ mở sau, kèm giờ và đồ mang theo.
- *Mở tổ:* nghe hai tiếng của chính tổ đó, lúc khỏe và lúc máy báo. Hình 3D làm mẫu tám động tác, mỗi động tác nói làm gì, đúng khi nào, hay sai chỗ nào.
- *Thấy gì, làm gì:* bảy phiếu việc, có bước để tích, đồ cần có và ngày mở xem lại; tới ngày, tổ đó tự lên đầu danh sách. Bệnh ấu trùng và ve có hình để so bằng mắt; trang nói rõ máy không nghe ra hai thứ này.
- *Thông báo:* tin nói đủ tổ nào ở khu nào, nghi chuyện gì, vì sao, phải làm gì. Bấm vào tin là mở đúng tổ đó.
- *Sổ tổ:* mở tổ xong bấm điều đã thấy, sổ đếm máy nhắc đúng mấy lần ở chính trại đó.
- Dùng được ngoài trại: nền sáng để đọc dưới nắng, in ra giấy, mở được khi mất mạng.

**Phần kỹ thuật, nói về cùng những tổ và cùng những bản ghi**

- Một bảng nối cách nói của hai bên, ví dụ "đàn kêu khác nhiều" là điểm ngày từ 1,5 lần vạch đỏ.
- *Vì sao báo:* phổ âm, chỗ máy để ý, nghe riêng từng chỗ, và phép thử rằng lý do đó có thật. Điểm của mỗi bản ghi tách thành bảy phần theo dải tần, trình duyệt và Python cho cùng kết quả.
- Từ bất kỳ tổ nào ở phần người nuôi, một nút đưa tới đúng bản ghi đó.

**Gọn lại và sửa lời (chiều)**

- **Sửa một lời nói quá.** Trang của bộ dữ liệu mô tả một thiết kế máy ghi chung, nên hai máy ghi là hai chiếc cùng kiểu, không phải hai loại. Mọi nơi viết "loại máy ghi lạ" nay viết "máy ghi lạ"; con số 0,69 giữ nguyên, nhưng nói được ít hơn ([câu 10](docs/phan_bien.md#10-có-khi-nào-mô-hình-học-chiếc-micro)).
- **Nêu thêm ba giới hạn của thí nghiệm gốc,** theo lời tác giả bộ dữ liệu: tổ bị mở mỗi ngày trong lúc chờ đàn nhận chúa, chúa mới là chúa của tổ kia, và giờ "đàn đã nhận chúa" chỉ đúng tới khoảng một ngày ([câu 5](docs/phan_bien.md#5-dữ-liệu-gốc-có-lỗi-gì-không)). Bộ dữ liệu cũng không ghi máy nằm ở đâu, nên chỗ đặt trên trang theo [một nghiên cứu trên 26 tổ](https://arxiv.org/abs/2105.10536).
- Trang tách hẳn hai phần bằng một nút ở đầu trang; mỗi phần dài chưa tới 40% trang cũ. Mục nào cũng mở bằng mục tiêu và điểm nhấn, có địa chỉ riêng. README ngắn đi khoảng một phần ba.
- Giao diện viết riêng, thay bộ có sẵn; mã trang có một kiểu viết, được soi tự động bằng ESLint và Prettier mỗi lần đẩy lên.

**Đưa ra trại mấy chục tổ (tối)**

- **Cả thẻ nhớ trong một lần.** Trang đọc tên thư mục ra tổ và khu, đọc tên tệp ra giờ ghi, cho xem trước nó hiểu thế nào rồi mới nghe; bản đã có trong sổ thì bỏ qua. *Lập trại* khai một lượt mấy chục tổ. Thử với thẻ 122 tệp cố ý để lẫn tệp hỏng, tệp trùng, tệp không rõ giờ.
- **Sổ không còn mất theo trình duyệt.** *Sao lưu sổ* ra một tệp, mở lại ở máy khác; trang mở được cả sổ của trạm.
- **Máy ghi chạy một mạch và máy AudioMoth.** Tệp dài nhiều giờ thì lấy năm phút của mỗi giờ; giờ quốc tế trong tệp AudioMoth được đổi sang giờ tại chỗ. Trang và trạm dùng cùng luật, [kiểm thử](tests/test_farm.py) so hai bên trên cùng tệp.
- **Luật chấm ở trại thật, viết trước khi có số.** [Thử máy ở một trại thật](docs/thu_o_trai.md): so tổ đèn đỏ với tổ đèn xanh *bốc thăm*, định số lần mở trước, xem kết quả một lần. Lệnh [`field_report.py`](scripts/field_report.py) chấm từ tệp sổ và giấu tỉ lệ tới lúc đủ số.
- **Sửa một chỗ trang và trạm nói khác nhau.** Bản ghi "không có tiếng ong" trước đây trang vẫn cộng vào trung bình ngày, trạm thì không. Nay cả hai cùng bỏ ra.

**Đo thêm**

- **Máy nghe thấy gì.** [`10_why.py`](scripts/10_why.py): dải 300–600 Hz góp nhiều nhất ở cả 160 giờ báo đúng. Nghe 5 giây thì chưa đủ để kết luận, nghe cả ngày mới đủ. Lời giải ở [câu 7 phần phản biện](docs/phan_bien.md#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa).
- **Lỗi có sẵn trong dữ liệu gốc (42).** Cứ sáu phút của SBCM có một phút là 4,2 giây lặp lại. Bỏ chúng rồi học lại thì 0,90 trên tổ lạ, nhưng vẫn 0,57 ở trại mới. Mô hình không đổi, thêm [quy tắc 47](reports/chung_cat/quy_tac.md).

- **Sửa một lời khuyên chưa đo (44).** Hướng dẫn từng bảo mỗi giờ ghi *một phút*, trong khi mọi con số đo trên khoảng năm phút. Đo ra: một phút được 0,74, năm phút 0,78; đỏ nhầm 18 so với 13 trong 100 giờ yên ổn. Nay mọi nơi viết năm phút, và tệp dài nhiều giờ cũng được nghe năm phút của mỗi giờ. Thêm [quy tắc 48](reports/chung_cat/quy_tac.md), lời giải ở [câu 24](docs/phan_bien.md#24-mỗi-giờ-ghi-bao-lâu-thì-đủ).
- **Bắt đầu muộn vài giây (45).** Khi thử chương trình ghi từ micro, cùng một tiếng ra hai điểm khác nhau. Đo ra: mỗi giờ ghi một phút mà bắt đầu ở giây khác thì 18 trong 100 giờ đổi màu đèn; ghi năm phút ước tính còn 10. Một phần do mỗi bản ghi của bộ dữ liệu gốc mở đầu bằng 0,4 giây tiếng bật máy, thứ trước nay chưa ai để ý. Luật lên GitHub trước khi đo; kết quả không đạt nên vào [phần giới hạn của README](README.md#giới-hạn) ([câu 26](docs/phan_bien.md#26-máy-ghi-bắt-đầu-muộn-vài-giây-thì-đèn-có-đổi-không)). Thêm [quy tắc 49](reports/chung_cat/quy_tac.md).
- **Tệp nén (43).** Từ 128 kbit/s thì đèn như không nén; nén mạnh hơn thì đèn có thể đổi vì tệp chứ không vì tổ. Luật đọc kết quả lên GitHub trước khi có con số nào. Trang và trạm nay nhắc chỉnh lại máy ghi khi gặp tệp như vậy ([câu 25](docs/phan_bien.md#25-máy-ghi-lưu-tệp-nén-mp3-m4a-thì-đèn-còn-đúng-không)).

- **Mưa to, gió lớn (46).** Dữ liệu ghi vào mùa khô nên trước nay không ai nhắc tới mưa. Phủ tiếng mưa dựng bằng máy tính lên bản ghi thật: sáu giờ mưa đổi màu đèn ở 53 trong 100 giờ, gió ở 16. Hướng dẫn, trang và tin nhắn nay bảo chờ đủ 24 giờ khô ráo. Một luật cho máy tự bỏ bản ghi mưa gió đã thử cùng lúc và không đạt ([câu 27](docs/phan_bien.md#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không)).
- **Lấy tiếng lúc khỏe mới (47).** Trang từng mời người nuôi làm việc này mỗi khi mở tổ thấy ổn. Cho bốn tổ chạy lại thì đèn tắt ở 52 giờ đang có vấn đề, đổi lấy 18 giờ bớt nhầm. Đã gỡ lời mời, sửa hướng dẫn, thêm [quy tắc 50](reports/chung_cat/quy_tac.md) ([câu 28](docs/phan_bien.md#28-mở-tổ-thấy-khỏe-có-nên-lấy-tiếng-mới-làm-chuẩn-không)).

- **Biết giờ mưa rồi bỏ các bản ghi đó (48).** Mùa mưa thì lấy đâu ra 24 giờ khô, nên nhóm thử cách này ngay trong đêm. Đạt ba trong bốn điều của luật viết trước, thiếu một: sau sáu giờ mưa đèn vẫn khác ở 23 trong 100 giờ. Không đưa vào sản phẩm; hướng dẫn nói thẳng: mưa nhiều ngày liền thì mở theo lịch.

**Rà lại như người sẽ đem đi lắp (tối muộn)**

- **Lấy thẻ không phải mở tổ.** Trang từng vẽ cả máy ghi nằm trong khung mà không nói lấy thẻ ra sao; làm đúng như thế thì lấy thẻ một lần là mở tổ một lần. Nay viết rõ: micro bọc lưới ở trong, pin và thẻ nhớ ở hộp ngoài vách, kèm bảng cần tìm những gì ([hướng dẫn, mục 1](docs/huong_dan_nguoi_nuoi.md#1-đặt-máy-ghi)). Nhóm chưa ráp thử.
- **Công đỡ được tính lại cho đủ.** Phần tính công trước đây quên công đi lấy thẻ. Trừ một phút mỗi tổ mỗi lượt, trại 40 tổ đỡ 9,5 đến 17 giờ mỗi tháng, không phải 12 đến 19.
- **Đèn hôm nay sáng trước.** Đưa vào một thẻ nhiều ngày, trang nghe ngày mới nhất của mọi tổ trước rồi mới nghe ngược về; người vội bấm Dừng là đi được.
- **Phút lặp làm đèn trông êm hơn thật.** Bỏ chúng ra thì trong 100 giờ yên ổn, đèn vàng hoặc đỏ sáng nhầm 25 giờ, không phải 20 ([câu 24](docs/phan_bien.md#24-mỗi-giờ-ghi-bao-lâu-thì-đủ)).
- **Luật viết trước có đồng hồ của GitHub làm chứng,** thay cho giờ do máy nhóm tự ghi ([câu 17](docs/phan_bien.md#17-luật-ghi-trước-có-kiểm-chứng-được-không)).
- **Màn hình thấp và máy tính bảng.** Máy tính xách tay có màn hình thấp thì hàng nút chọn góc nhìn đè lên hai nút chính của màn hình đầu; ở bề ngang 640–715 điểm ảnh, hai cột của sổ tổ lấn nhau. Đã sửa, rồi dò 21 cỡ màn hình: không còn nút nào bị che.
- **Người đọc ngoài Việt Nam.** Bộ dữ liệu là của người nước ngoài, nên có thêm [README tiếng Anh](README.en.md) một trang. Kiểm thử giữ cho mọi con số ở đó cũng có trong bản tiếng Việt.
- **Máy soi thêm mã và trang.** Mã Python sạch với `mypy`, GitHub chạy lại mỗi lần đẩy lên. Lighthouse của Google chấm trang 95–97 trên 100 về tốc độ ở điện thoại, các mục còn lại 100 ([cách đo và chỗ chưa đo](docs/quan_ly_van_hanh.md#1-chạy-sản-phẩm)).

**Trạm chạy cả năm không cần ai (đêm)**

- **Không chậm dần theo năm.** Mỗi giờ của sổ từng nhìn lại cả sổ, nên sổ một năm của 40 tổ mất chừng một tiếng cho mỗi lượt xem. Nay lượt đó xong trong 8 giây, và 600 cuốn sổ dựng ngẫu nhiên ra đúng từng con số như cách cũ.
- **Không tắt vì chuyện vặt.** Mất thư mục chia sẻ, ổ đĩa rời ra, đầy ổ, một tệp lạ: trước đây trạm dừng luôn. Nay nó bỏ lượt đó, thử lại ở lượt sau, và nhắn khi ba lượt liền không xong. Đã cho trạm thật chạy trên bản ghi thật, giấu thư mục đi rồi trả lại.
- **Máy hỏng thì nhắn, không giả vờ yên.** Micro chết, máy thu dừng, ổ sắp đầy, đồng hồ chạy sai, thư mục của tổ biến mất: mỗi chuyện một tin. Một ổ đĩa rời ra không còn để lại cả trại đèn xanh.
- **Nhiều tổ cùng một chuyện thì một tin,** thay vì mười tin liền.
- **Sổ chắc hơn.** Có bản sao của ngày hôm trước; chỉ ghi xuống đĩa khi có gì mới; điện thoại chỉ tải sổ khi sổ đã đổi.

**GitHub tự dùng thử trang (đêm)**

- Mỗi lần có bản mới, một trình duyệt thật mở trang ở bảy cỡ màn hình, đi trọn một lượt như người nuôi, cả lúc mất mạng, rồi mới báo xanh ([bộ thử](tests/test_in_browser.py)). Trước đây việc này làm bằng tay. Cố ý làm hỏng trang sáu kiểu thì cả sáu đều bị bắt.
- Bộ thử tìm ra ngay một lỗi cũ: bấm *Xóa tổ này* thì khung đóng lại, câu hỏi xác nhận bị giấu mất. Đã sửa.

**Soi lại từng màn hình (đêm)**

- **Không tổ nào mất tên.** Trên máy tính bảng, tên hai tổ ở hàng sau của trại 3D bị mép trên cắt mất, còn tên khu thì nhỏ quá, không đọc được. Nay máy quay tự lùi cho đủ chỗ mọi tên; tên khu hiện bằng chữ; tên nào bị đẩy lên cao thì có vạch nối về đúng thùng. Bộ thử giữ điều này ở ba cỡ màn hình.
- **Trại của tôi có điểm nhấn riêng.** Trước đây vẫn hiện con số của trại ví dụ, dễ hiểu nhầm là của mình.
- Ảnh dạy xem màu đèn vẽ lại: ba thùng đứng cạnh nhau, xanh, vàng, đỏ.
- **Hình 3D gần thật hơn ở chỗ dễ nhìn nhầm.** Đèn đỏ trên máy ghi trước đây ngả sang hồng, nay ba màu đèn đúng như trên trang. Cửa tổ tối như thật, tay nắm bo tròn hai đầu, nắp trong hết vạch đứt.

**Ra tới tận cái thùng (đêm)**

- **Nhãn dán thùng.** Số to, và một mã quét mở đúng sổ của tổ đó trên điện thoại đã có sổ; không còn chuyện đứng cạnh tổ 12 mà ghi vào tổ 21. Bộ vẽ mã viết riêng để in được khi không có mạng; 25 đoạn chữ, tám kiểu mặt nạ mỗi đoạn, đều trùng từng ô với một thư viện độc lập, và mã in ra đọc lại đúng cả 25.
- **Một tờ A4 treo ở lán:** bốn màu đèn, tám động tác, thấy gì thì làm ngay việc gì ([bản in sẵn](docs/to-treo-o-trai.pdf)).
- Danh sách in mỗi ngày gọn lại: cột lý do rộng ra, một tờ chứa được nhiều tổ hơn.

**Trạm ở trại**

- [`ghi_tieng.py`](scripts/ghi_tieng.py) ghi tiếng từ các micro cắm vào một máy tính nhỏ, mỗi giờ năm phút, cất đúng thư mục của tổ, nên không ai phải đi lấy thẻ. Micro được gọi bằng cổng USB để không lẫn hai tổ khi máy khởi động lại; có lệnh nghe thử một phút trước khi rời thùng. Đã ghi trọn năm phút từ hai micro ảo; chưa có micro thật ([mục 3](docs/tram_o_trai.md#3-đưa-tiếng-từ-tổ-về-trạm)).
- [`tram.py`](scripts/tram.py) nghe thư mục của mọi tổ, chấm bằng đúng mô hình phát hành rồi nhắn qua ntfy, Telegram hoặc một địa chỉ tự chọn. Đèn phải giữ màu ba bản ghi liền mới nhắn; máy ghi im quá 36 giờ cũng nhắn.
- Chạy lại luật nhắn tin trên bốn tổ thật: cả bốn tổ mất chúa đều được nhắn, chậm nhất sau 45 giờ; đổi lại, 6 trong 16 lời nhắc là nhầm.

**Chưa kiểm được**

- Chưa có người nuôi thật nào dùng, chưa chạy dài ngày ở trại, chưa đo trên ong nội (*Apis cerana*).
- Nhóm chưa có máy ghi riêng: máy, hộp đèn và cầu ong trong hình 3D là minh họa. Phần dạy mở tổ và nhìn bệnh chưa có người nuôi hay cán bộ thú y nào xem lại.

## 25/12/2026

> **Mục tiêu:** để người có chuyên môn kiểm được mọi con số mà không phải tin lời nhóm.\
> **Điểm nhấn:** ở trại mới, mô hình phát hành đạt 0,56 và mô hình trông đẹp nhất trên bốn tổ chỉ đạt 0,47. Không đổi mô hình.

**Đo thêm**

- **Trại mới ở Montréal (38).** Đem nguyên mô hình sang ba tổ của bộ UrBAN, luật viết trước và đẩy lên GitHub từ ngày 14/12. Kết quả 0,56, khoảng 0,45 đến 0,73: chưa phân biệt được với đoán mò.
- **Đọc lại cả 15 mô hình bằng thước đo của sản phẩm (40).** Tìm ra một ứng viên đã bị bỏ sót từ ngày 08/12: CNN14 với rừng ngẫu nhiên, 0,84 trên tổ lạ và 0,80 ở đợt lạ.
- **Chấm ứng viên đó ở trại mới, đúng một lần (41).** Chỉ còn 0,47. Đóng lại, và thêm [quy tắc 45](reports/chung_cat/quy_tac.md): đẹp nhất trên bốn tổ không có nghĩa là tốt nhất.
- **Cột nhiễu trong bộ đặc trưng (39).** Ảnh hưởng nhiều nhất 0,012, không đáng kể.
- **Làm lại từ đầu trên máy khác.** Học lại công thức phát hành trên Linux: bảy cách chia và bảng theo số tổ khớp từng ô với kết quả gốc trên Windows.

**Sản phẩm**

- Trang web phân tích bản ghi ngay trong trình duyệt, cùng mô hình, cùng kết luận với bản Python. Âm thanh không rời khỏi máy. Nhận thêm tệp M4A.
- Sổ mẫu của bốn tổ thật có thanh trượt thời gian, thêm phần "Tin được tới đâu" với bốn phép thử trên cùng một thang.
- Phông chữ nằm trong kho, trang không gọi tới trang nào khác.

**Kiểm chứng và tài liệu**

- Hai lệnh tự kiểm: [`check_report.py`](scripts/check_report.py) tính lại mọi con số chính bằng Python thuần, [`check_training.py`](scripts/check_training.py) học lại ba phép thử từ đặc trưng có sẵn trong kho.
- Trang mới: [hỏi và đáp phản biện](docs/phan_bien.md), [thẻ mô hình](models/nghe_to/README.md), [mục lục báo cáo](reports/README.md), [tệp trích dẫn](CITATION.cff).
- Mọi trang và mọi phần mở đầu bằng mục tiêu và điểm nhấn. Mọi hình được vẽ lại, tiêu đề là câu trả lời.
- [Đính chính](reports/nhat_ky_huan_luyen.md#đính-chính-ngày-25122026) năm dòng cũ trong nhật ký. Sửa hai đường dẫn tài liệu trỏ nhầm bài.

**Làm rõ mục tiêu, và sửa chỗ nói quá** (lượt thứ hai trong ngày)

- README và trang web có bảng bảy việc phải làm được, mỗi việc kèm cách đo và trạng thái: bốn việc đạt, hai việc một phần, một việc chưa đạt.
- **Sửa một câu nói quá.** Trang từng ghi "nhận ra được, yếu hơn" cho loại máy ghi lạ (0,69). Phép dịch thời gian của chính nhóm không ủng hộ câu đó, vì tổ S3 xếp ngược. Nay mọi nơi ghi *chưa chắc*, và kết quả được đọc theo ba mức thay vì hai.
- **Bổ sung nhật ký vòng 15.** Luật R1 buộc báo mọi con số, mà bản đầu thiếu ba thứ: trung bình trong ba tổ (0,47), p dịch thời gian của từng tổ, và câu không tính được.
- `check_report.py` tính lại thêm phép dịch thời gian và điểm theo đúng quy tắc của sổ (0,805 thay vì 0,811).
- Thẻ mô hình liệt kê đủ 522 đặc trưng. Phần phản biện thêm câu vì sao mất chúa làm tiếng ong đổi; cả 21 câu đều có dòng "Tự kiểm".
- Ba hình mới: [ba bước](reports/figures/three_steps.png), [trong 100 giờ](reports/figures/per_hundred.png) và [cạnh các bài đã công bố](reports/figures/published.png). README có ảnh động kéo thời gian trong sổ của tổ S4.

**Lỗi đã sửa**

- Kéo thanh trượt trong sổ mẫu làm biểu đồ nhảy lên xuống, vì câu kết luận dài ngắn khác nhau. Phần chữ nay giữ nguyên chỗ.
- Lệnh `03_ml.py hives` dừng giữa chừng vì trùng tên biến.
- Ghi chú cảm biến nói "ấm hơn ngoài trời" cả khi trong tổ mát hơn, và viết số kiểu tiếng Anh (32.5 thay cho 32,5).
- Trong nhật ký, dòng 29 thừa một ô nên bảng lệch cột; trong bộ quy tắc, một quy tắc dính vào quy tắc khác.
- Trên điện thoại và máy tính bảng nằm ngang, khung sổ tổ quá thấp nên biểu đồ và thanh trượt bị khuất. Nút đang chọn có chữ trùng màu nền khi vừa chạm hay rê chuột vào.
- Chạm vào biểu đồ giờ đọc được số của từng giờ; trước đó chỉ rê chuột mới được.

## 21/12/2026

> **Mục tiêu:** đọc được kết quả mà không cần cài thư viện học máy.\
> **Điểm nhấn:** một lệnh in AUROC theo ba cách chia dữ liệu.

- Thêm [`summarize_auroc.py`](scripts/summarize_auroc.py), chỉ cần Python, kèm kiểm thử.
- Ghi rõ trong README cách mở trang mẫu khi không có mạng.

## 15 và 16/12/2026

> **Mục tiêu:** người mới mở kho hiểu ngay dự án làm gì.\
> **Điểm nhấn:** README ngắn lại, có ảnh bìa, có mục năng lực thể hiện qua dự án.

- Viết lại chữ trên trang web, thêm mục năng lực.
- Rút gọn bảng kết quả cho màn hình nhỏ.

## 14/12/2026

> **Mục tiêu:** đo lại chính phép chấm, so với các bài đã công bố, sửa những gì README nói quá.\
> **Điểm nhấn:** bốn tổ chỉ là hai ngày bắt chúa. Giấu luôn tổ bị bắt chúa cùng ngày thì điểm còn 0,59.

**Phép chấm**

- Học thêm từ tổ không nhãn ("học trò ồn", 34): nhãn mô hình tự chấm cho NU-Hive chỉ đúng 48,6%, nên không học được gì về ong chúa từ đó. Không nhận.
- Đo sức phân xử của hai bộ chấm (35). Trên 4 tổ SBCM, khoảng tin cậy của số chính rộng khoảng ±0,1. Trại Bulić chỉ có hai cặp phiên so sạch, mỗi cặp nhiễu ±0,1, nên nó chỉ còn là phép thử khói: bắt được mô hình sụp, không xếp hạng được hai mô hình.
- Chấm theo đúng cách các bài báo chấm (36). Chấm từng bản ghi như các bài báo, Nghe Tổ được 0,60 trên tổ chưa nghe; điểm sản phẩm 0,82 (trung bình 3 hạt giống) có thêm mốc của tổ và gộp 24 giờ. Trên SBCM, các bài đã công bố cùng cách chia đều quanh mức may rủi. Bảng so sánh: [moc_cong_bo.md](reports/chung_cat/moc_cong_bo.md).
- Được phép nói gì từ 4 tổ (37). Bốn tổ chỉ là hai ngày lấy chúa. Giấu luôn tổ bị lấy chúa cùng ngày thì điểm còn 0,59, chưa phân biệt được với may rủi (p = 0,12). README nay ghi con số này cạnh 0,81.
- Sửa dữ liệu: bộ TBON đã giữ cả những đoạn mà chính kho dữ liệu đánh dấu "không có tiếng ong"; đã dựng lại, đọc bảng chú thích theo cách không chạy mã trong tệp tải về.
- 11 quy tắc mới (34 đến 44). Luật mới quan trọng nhất: không chạy vòng nhận mô hình nào trên 4 tổ này cho tới khi có ít nhất 5 lần mất chúa mới, độc lập, có ngày.

**Sản phẩm: truy vết được từng lần phân tích.**

- Mỗi lần phân tích để lại một dòng ghi mô hình nào trả lời, nhận gì, từng bước mất bao lâu, kết luận gì và vì sao chưa chắc. Người dùng nhận một mã truy vết để tìm lại đúng lần đó. Không lưu âm thanh hay tên tệp. Mã nguồn: [trace.py](src/beehive/trace.py).
- Thêm trang số theo dõi (`/api/stats`) và công cụ đọc log [trace_report.py](scripts/trace_report.py). Bộ kiểm thử từ 74 lên 76.
- Viết [quy trình quản lý và vận hành](docs/quan_ly_van_hanh.md): sáu quy trình, giới hạn công cụ, điều kiện nhận một thay đổi, cách gỡ lỗi, quản lý log.
- Viết lại phần giấy phép cho rõ: [NOTICE.md](NOTICE.md) nói phần nào dùng giấy phép nào, được làm gì, ghi công ai; README có bảng tóm tắt.
- Cập nhật README theo kết quả mới: bảng năm vòng thử gần nhất (vòng 7 đến 11), giới hạn ở trại lạ, mục truy vết.

**Mô hình: năm hướng mới (bốn hướng dưới đây và học trò ồn, 34), chưa hướng nào đủ điều kiện thay mô hình.**

- Chưng cất mô hình với 8 cách dạy trò (30): cách tốt nhất đạt 0,581, công thức đang dùng 0,605.
- Ghép 5 mô hình (31): hơn trên bộ gốc (0,677) nhưng ở trại ngoài chỉ 0,519 so với 0,660. *Sửa cùng ngày:* nó đã không qua điều kiện lấy mẫu lại ngay trên bộ gốc (84%, cần 90%), nên không nhận vì lý do đó; trại ngoài sau này được đo là chỉ chặn được mô hình sụp hẳn, không đủ để xếp hạng hai mô hình.
- Độ to của tổ làm dấu hiệu mất chúa (32), ý từ một bài báo trên 3.285 tổ: không lặp lại được, 0,505.
- Cho mô hình nghe qua máy ghi giả lập (33): kết quả gần nhất từ trước tới nay, 0,700 so với 0,605, qua 4 trong 5 điều kiện đặt trước. Dừng ở điều kiện thứ năm (82% so với 90% cần có), nên chưa nhận. Sẽ chạy lại đúng luật này khi có thêm tổ.
- Lưu lại [ghi chú tài liệu](reports/chung_cat/tai_lieu.md) và [quy tắc không được làm](reports/chung_cat/quy_tac.md) rút từ các lần thua.

## 09/12/2026

> **Mục tiêu:** tìm thêm dữ liệu và thử các hướng rẻ nhất trước.\
> **Điểm nhấn:** trong từng tổ ở trại mới đạt 0,66, nhưng không hướng nào hơn mô hình đang phát hành.

- Tìm được bộ dữ liệu mới nhất có nhãn ong chúa (Bulić 2026, máy ESP32) và đem mô hình ra chấm ở trại hoàn toàn mới này (18, 19): trong từng tổ đạt 0,66. Từ đây mọi thay đổi phải qua thêm phép thử ở trại ngoài. *(Ngày 14/12 đo lại: bộ này chỉ đủ làm phép thử khói.)*
- Thử thêm tổ từ bộ NU-Hive, đổi tiền xử lý, phổ điều biến, chuẩn hóa trong tổ, đổi mục tiêu học, đổi cách gộp điểm (20 đến 28): không cách nào hơn, giữ mô hình.
- Học trực tiếp độ lệch khỏi mốc của chính tổ (29): không vượt ngưỡng, giữ mô hình.

## 08/12/2026

> **Mục tiêu:** có một bản dùng được, chấm đúng cách.\
> **Điểm nhấn:** mốc riêng của từng tổ đưa điểm trên tổ chưa nghe từ 0,53 lên 0,78.

- **Phát hành bản 2.** Bộ dữ liệu mới 118 giờ của 4 tổ, đặc trưng "độ dao động" chịu máy ghi lạ tốt hơn màu âm, mốc riêng của từng tổ. Điểm trên tổ chưa nghe từ 0,53 lên 0,78 khi dùng mốc của tổ (7).
- Phát hiện đặc trưng môi trường (nhiệt độ, độ ẩm) cho điểm 1,00 khi chia ngẫu nhiên nhưng 0,38 trên tổ chưa nghe, nên loại khỏi mô hình (3).
- **Ra mắt trang web Nghe Tổ** cho người nuôi ong: tải bản ghi, xem kết luận theo từng đoạn, sổ theo dõi hằng ngày của tổ.
- Vòng tìm kiếm thứ hai, 41 phương án (12): điểm chung tăng nhưng câu mất chúa tụt, nên không đổi.

## 07/12/2026

> **Mục tiêu:** biết bản 1 có thật sự nghe được gì không.\
> **Điểm nhấn:** đúng 82% khi chia ngẫu nhiên, 0 trên 35 khi để riêng phiên ghi.

- Làm lại đồ án từ đầu. Bản 1 đạt độ đúng 0,82 khi chia ngẫu nhiên, nhưng 0 trên 35 khi để riêng phiên ghi (1). Đổi toàn bộ cách chấm sang tổ và máy ghi chưa từng nghe.
