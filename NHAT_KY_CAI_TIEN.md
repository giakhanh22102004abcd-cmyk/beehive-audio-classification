# Sổ cải tiến Nghe Tổ

> **Mục tiêu:** mỗi ngày làm việc để lại một mục: đã thử gì, đo được gì, sản phẩm đổi gì.\
> **Điểm nhấn:** lần thua cũng ghi, vì nó cho biết hướng nào đã đóng. 42 lần thử, một bản phát hành.

Số trong ngoặc là số thứ tự trong [nhật ký huấn luyện](reports/nhat_ky_huan_luyen.md#bảng-tổng), nơi có đủ con số và lý do. Thước đo xuyên suốt là AUROC trên tổ, loại máy ghi và đợt thay chúa mà mô hình chưa từng nghe; 0,5 là đoán mò. Mô hình đang phát hành: [2.0.0](models/nghe_to/README.md).

| Ngày | Điểm nhấn của ngày |
| --- | --- |
| [26/12/2026](#26122026) | Trang chia hai phần: người nuôi thấy tổ nào, khu nào, vì sao, mở ra làm từng động tác thế nào; người kỹ thuật kiểm được từng lời đó. Không đổi mô hình |
| [25/12/2026](#25122026) | Đo ở trại mới: 0,56, chưa kết luận được. Bảng bảy mục tiêu, nói thẳng đạt hay chưa |
| [21/12/2026](#21122026) | Thêm công cụ đọc kết quả ba cách chia không cần cài thư viện |
| [15 và 16/12/2026](#15-và-16122026) | Viết lại README và trang web cho gọn, thêm mục năng lực |
| [14/12/2026](#14122026) | Đo lại chính phép chấm: 0,81 có thêm con số 0,59 đứng cạnh |
| [09/12/2026](#09122026) | Tìm dữ liệu mới, thử 10 hướng, không hướng nào hơn |
| [08/12/2026](#08122026) | Phát hành bản 2 và trang web |
| [07/12/2026](#07122026) | Làm lại từ đầu sau khi thấy cách chấm cũ sai |

## 26/12/2026

> **Mục tiêu:** người nuôi ong nhìn là biết tổ nào ở khu nào cần mở, vì sao, mở ra nhìn chỗ nào; người làm kỹ thuật kiểm lại được từng lời máy nói.\
> **Điểm nhấn:** máy báo đỏ vì dải 300–600 Hz: trả riêng dải này về như lúc khỏe thì 97 trên 100 giờ đỏ tắt. Nhưng 74 trong 77 giờ báo nhầm cũng vì chính dải đó. Không đổi mô hình.

**Phần cho người nuôi** (không có thuật ngữ, có kiểm thử giữ điều đó)

- Ba màu đèn đi cùng ba việc: xanh chưa cần mở, vàng ghi thêm, đỏ mở ra xem.
- *Trại hôm nay:* trại xếp theo khu, tổ có chuyện được khoanh đỏ ngay trên mặt đất; danh sách bên cạnh nói tổ nào, khu nào, vì sao. Gửi danh sách, hẹn giờ mở, in ra giấy, nền sáng để xem ngoài nắng.
- *Xếp lượt đi:* các tổ cần mở được đánh số, đường đi vẽ trên cỏ, kèm giờ và đồ mang theo. Tổ lần trước nghi bệnh xếp sau cùng.
- *Mở tổ ra xem:* bấm tổ đỏ thì thấy máy nằm ở đâu, nghe tiếng lúc khỏe và lúc máy báo của chính tổ đó. Rồi hình 3D làm mẫu tám động tác mở tổ: thổi khói, bẩy nắp, lấy cầu bìa ra trước, nhấc cầu giữa, nghiêng cho nắng rọi đáy lỗ, lật mặt kia, trả lại. Mỗi động tác nói làm gì, đúng khi nào, hay sai chỗ nào.
- *Thấy gì, làm gì:* bảy phiếu việc, có bước để tích, đồ cần có, điều phải nhớ và ngày mở xem lại. Lưu vào sổ thì tới ngày tổ đó tự lên đầu danh sách. Có ô đếm ve.
- *Đặt máy vào tổ:* ba bước, mỗi bước chia thành từng việc nhỏ, kèm lúc nào là đúng và lỗi hay gặp.
- *Hình nhìn gần sắc nét hơn hẳn:* sáp có thớ, gờ lỗ, trứng dài 1,55 mm, ấu trùng lớn dần theo tuổi. Nắng chỉ tới đáy lỗ khi nghiêng cầu, đúng như ngoài thật. Máy còn sức thì tự vẽ nét gấp đôi.
- *Tin trên điện thoại* nói đủ bốn điều: tổ nào ở khu nào, nghi chuyện gì, vì sao, phải làm gì. Bấm vào tin là mở đúng tổ đó.
- Bệnh ấu trùng và ve có hình để so bằng mắt. Trang nói rõ máy không nghe ra hai thứ này.
- Mở tổ xong bấm điều đã thấy: sổ đếm máy nhắc đúng mấy lần ở chính trại đó.
- Cài được lên màn hình chính, mở được khi mất mạng. Phần tính công: trại 40 tổ đỡ khoảng 12 đến 19 giờ mỗi tháng, kèm cách tính và nguồn của từng con số.

**Phần kỹ thuật, nói về cùng những tổ và cùng những bản ghi**

- Một bảng nối cách nói của hai bên, ví dụ "đàn kêu khác nhiều" là điểm ngày từ 1,5 lần vạch đỏ.
- *Vì sao máy báo:* phổ âm, đoạn máy chú ý, nghe riêng từng đoạn, đặt cạnh lúc tổ khỏe, và phép thử rằng lý do đó có thật.
- Điểm của mỗi bản ghi tách thành bảy phần theo dải tần, trình duyệt và Python cho cùng kết quả.
- Từ bất kỳ tổ nào ở phần trên, một nút đưa tới đúng bản ghi đó ở phần dưới.

**Đo thêm**

- **Máy nghe thấy gì.** [`10_why.py`](scripts/10_why.py): dải 300–600 Hz góp nhiều nhất ở cả 160 giờ báo đúng. Nghe 5 giây thì chưa đủ để kết luận, nghe cả ngày mới đủ. Lời giải ở [câu 7 phần phản biện](docs/phan_bien.md#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa).
- **Lỗi có sẵn trong dữ liệu gốc (42).** Cứ sáu phút của SBCM có một phút là 4,2 giây lặp lại. Bỏ chúng rồi học lại thì 0,90 trên tổ lạ, nhưng vẫn 0,57 ở trại mới. Mô hình không đổi, thêm [quy tắc 47](reports/chung_cat/quy_tac.md).

**Trạm ở trại**

- [`tram.py`](scripts/tram.py) nghe thư mục của mọi tổ, chấm bằng đúng mô hình phát hành rồi nhắn qua ntfy, Telegram hoặc một địa chỉ tự chọn. Đèn phải giữ màu ba bản ghi liền mới nhắn; máy ghi im quá 36 giờ cũng nhắn.
- Chạy lại luật nhắn tin trên bốn tổ thật: cả bốn tổ mất chúa đều được nhắn, chậm nhất sau 45 giờ; đổi lại, 6 trong 16 lời nhắc là nhầm.

**Chưa kiểm được**

- Chưa có người nuôi thật nào dùng, chưa chạy dài ngày ở trại, chưa đo trên ong nội (*Apis cerana*).
- Nhóm chưa có máy ghi riêng: máy, hộp đèn và cầu ong trong hình 3D là minh họa. Phần dạy mở tổ và nhìn bệnh chưa có người nuôi hay cán bộ thú y nào xem lại.

**Tài liệu**

- Trang mới: [hướng dẫn cho người nuôi](docs/huong_dan_nguoi_nuoi.md), [trạm ở trại](docs/tram_o_trai.md), [cách dựng mô hình 3D](web/scene/README.md). Phần phản biện thêm ba câu, thành 24. Đoạn phim thùng ong 3D trong README thay cho ảnh động cũ.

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
- Lưu lại [ghi chú tài liệu](reports/chung_cat/tai_lieu.md) (nay 23 nhóm) và [quy tắc không được làm](reports/chung_cat/quy_tac.md) rút từ các lần thua (nay 44).

## 09/12/2026

> **Mục tiêu:** tìm thêm dữ liệu và thử các hướng rẻ nhất trước.\
> **Điểm nhấn:** trong từng tổ ở trại mới đạt 0,66, nhưng không hướng nào hơn mô hình đang phát hành.

- Tìm được bộ dữ liệu mới nhất có nhãn ong chúa (Bulić 2026, máy ESP32) và đem mô hình ra chấm ở trại hoàn toàn mới này (18, 19): trong từng tổ đạt 0,66. Từ đây mọi thay đổi phải qua thêm phép thử ở trại ngoài. *(Ngày 14/12 đo lại: bộ này chỉ đủ làm phép thử khói.)*
- Thử thêm tổ từ bộ NU-Hive, đổi tiền xử lý, phổ điều biến, chuẩn hoá trong tổ, đổi mục tiêu học, đổi cách gộp điểm (20 đến 28): không cách nào hơn, giữ mô hình.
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
