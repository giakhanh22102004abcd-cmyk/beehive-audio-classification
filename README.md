# Nghe Tổ: nghe tiếng tổ ong, báo sớm chuyện ong chúa

Một chiếc micro đặt trong thùng ong, mỗi giờ ghi một phút. Từ chừng đó, Nghe Tổ nói cho người nuôi biết **tổ nào
đang có vấn đề về ong chúa** mà không cần mở nắp, nhấc cầu hay làm đàn ong hoảng. Trên những tổ mô hình **chưa từng
nghe**, điểm theo dõi hằng ngày tách được tổ có vấn đề khỏi tổ yên ổn với **AUROC 0,81**, trong khi cách làm quen
thuộc, đem ra đúng phép thử ấy, chỉ ngang tung đồng xu.

> Bản 2 của đồ án môn DPL302 (Khoa Trí tuệ nhân tạo, Trường Đại học FPT, cơ sở Đà Nẵng): làm lại từ đầu trên bộ
> dữ liệu mới, thêm yếu tố môi trường, và chấm điểm theo cách khắt khe nhất mà dữ liệu cho phép. Mọi con số bên
> dưới do chính kho mã này sinh ra, bảng gốc nằm trong [reports/tables](reports/tables) và
> [reports/final.json](reports/final.json). Cách làm từng bước có trong
> [bài viết kỹ thuật trên Notion](https://www.notion.so/42dadf769ce081e092d1e4837c559a5d).
>
> [Hồ sơ tác giả](https://github.com/giakhanh22102004abcd-cmyk) · Vai trò: **Trưởng nhóm**

![Bốn tổ ong qua từng giờ: điểm theo dõi, mức theo dõi và mức báo động](reports/figures/timeline.png)

## Cải tiến mỗi ngày

Dự án được làm tiếp hằng ngày, và lần thử nào cũng được ghi lại, kể cả lần thua. Toàn bộ nằm trong
[sổ cải tiến theo ngày](NHAT_KY_CAI_TIEN.md).

| Ngày | Việc mới nhất |
| :--- | :--- |
| 14/12/2026 | Sản phẩm truy vết được từng lần phân tích; thử thêm 4 hướng cải tiến mô hình, hướng "máy ghi giả lập" đạt 0,700 so với 0,605 nhưng chưa qua đủ điều kiện nên chưa nhận |
| 09/12/2026 | Đem mô hình ra chấm ở một trại ong hoàn toàn mới (0,66); thử 11 cách cải tiến, giữ mô hình |
| 08/12/2026 | Phát hành bản 2 và trang web cho người nuôi ong |

Đến nay: **33 lần thử có ghi số**, **33 quy tắc** rút ra từ những lần thua, 76 kiểm thử tự động.

## Những con số đáng nói nhất

| | |
| :--- | :--- |
| **Dữ liệu mới** | 7.100 đoạn một phút, 1.222 bản ghi theo giờ, **118 giờ** âm thanh của 4 tổ ong qua đủ bốn giai đoạn: chúa cũ, mất chúa, chúa mới chưa được nhận, chúa mới đã được nhận. Đi kèm nhiệt độ, độ ẩm, áp suất trong tổ và thời tiết ngoài trời. |
| **Phát hiện tổ có vấn đề về ong chúa** (tổ chưa từng nghe) | AUROC **0,81** (khoảng tin cậy 95 %: 0,70 đến 0,91) |
| **Phát hiện mất chúa** (so với lúc còn chúa cũ) | AUROC **0,78** |
| **Nhận ra tổ đã hồi phục** (chúa mới được nhận) | AUROC **0,82** |
| **Cùng phép thử, cách làm quen thuộc** | AUROC 0,49 đến 0,52 |
| **Mức "theo dõi"** | Bắt được **65 %** số giờ tổ có vấn đề, **81 %** số giờ yên ổn không bị nhắc |
| **Mức "báo động"** | Chắc tay hơn: **89 %** số giờ yên ổn không bị báo, bắt 38 % số giờ có vấn đề |
| **Chấm ở một trại hoàn toàn mới** (máy ghi ESP32, không học lại gì) | AUROC **0,66** trong cùng tổ và cùng máy |
| **Số lần thử có ghi số** | **33**, lần thua cũng ghi lại; từ vòng 7, luật nhận hay bỏ được ghi trước khi chạy |
| **Độ tin của mã** | 76 kiểm thử tự động, chạy lại sau mỗi lần đẩy mã |
| **Truy vết** | Mỗi lần phân tích để lại một dòng ghi và một mã để tìm lại |

## Vì sao tin được con số này

**Thi thật, không thi thử.** Chia dữ liệu ngẫu nhiên thì mô hình nào cũng gần như hoàn hảo: 0,97 đến 1,00. Nhưng lúc
đó mô hình được nghe chính tổ ấy, chính ngày ấy trong lúc học. Đem sang một tổ chưa từng nghe, cũng những mô hình đó
rơi về 0,49 đến 0,52. Nghe Tổ chọn báo cáo ở bậc khó: **mỗi tổ lần lượt bị giấu hẳn khỏi lúc học**, rồi mới đem ra chấm.

![Cùng một mô hình, sáu cách chia dữ liệu: càng giống đời thật, điểm càng rơi](reports/figures/ladder.png)

**Ngay cả việc chọn mô hình cũng bị giấu đề.** 24 phương án được so với nhau chỉ trên các tổ dùng để học; tổ đem ra
chấm không có mặt trong lúc chọn. Tính cả khâu chọn, điểm vẫn là **0,77** (0,63 đến 0,88), con số thật thà nhất của
cả dự án.

**Tìm rộng hơn chưa chắc đã tốt hơn.** Vòng tìm kiếm thứ hai thêm 17 phương án nữa (điều chuẩn mạnh hơn, mỗi tổ nặng
như nhau khi học, học thẳng "có vấn đề hay không", Extra Trees, bỏ phiếu ba mô hình) và chấm lại theo đúng quy trình
lồng nhau. Điểm chung lên **0,84**, nhưng câu khó nhất là phát hiện mất chúa lại tụt: 0,76 xuống 0,71 trên loại máy
ghi đã nghe, 0,49 xuống 0,46 trên loại chưa nghe. Chỉ có ba tổ để chọn nên chọn giữa 41 phương án thành chọn may rủi:
mỗi tổ đem chấm nhận một mô hình khác nhau. Lấy trung bình ba phương án tốt nhất cũng không cứu được (0,71 và 0,49). Nghe
Tổ giữ quy trình 24 phương án; bảng so sánh nằm trong
[reports/tables/ml_nested_round2.csv](reports/tables/ml_nested_round2.csv).

**Đem sang một trại hoàn toàn mới.** Nghe Tổ được chấm thêm trên bộ dữ liệu mới nhất tìm được: ba tổ ghi tháng 8 và
9/2026 bằng máy ESP32 ở một trại khác hẳn, mỗi tổ chia đôi, nửa giữ chúa, nửa mất chúa. Không học lại gì, mô hình vẫn
xếp đúng **0,66** trong cùng tổ và cùng máy (học theo đoạn 10 giây: **0,70**). Ba vòng thử tiếp theo (thêm hai tổ
NU-Hive, chuẩn hoá theo tổ, phổ điều biến đầy đủ, lọc đặc trưng, đổi cách gộp điểm; 66 công thức, so từng cặp) không
công thức nào vượt mô hình đang dùng.

**Luật ghi trước, và trại ngoài là trọng tài.** Từ vòng 7, mỗi lần thử ghi điều kiện nhận hay bỏ vào đầu tệp mã trước
khi chạy, và phải qua thêm trại mới ở trên. Bốn vòng gần nhất cho thấy vì sao cần cả hai:

| Lần thử | Trên bộ gốc (câu khó nhất, máy ghi lạ) | Ở trại mới | Kết luận |
| :--- | :--- | :--- | :--- |
| Mô hình đang dùng | 0,605 | 0,660 | |
| Chưng cất mô hình, 8 cách dạy trò | cao nhất 0,581 | cao nhất 0,694 | Thua, bỏ |
| Ghép 5 mô hình, có mạng học sẵn CNN14 | **0,677** | **0,519** | Hơn ở nhà, đoán mò ở trại lạ: bỏ |
| Độ to của tổ so với mốc | 0,505 | | Không có tín hiệu, bỏ |
| Cho mô hình nghe qua máy ghi giả lập | **0,700** | 0,652 | Qua 4 trong 5 điều kiện, chưa nhận |

Lần ghép 5 mô hình sẽ được phát hành nếu chỉ nhìn bộ gốc. Lần máy ghi giả lập là kết quả gần nhất từ trước tới nay,
cả ba tổ cùng tăng, nhưng khi lấy mẫu lại theo ngày nó chỉ hơn trong 82 % số lần, dưới mức 90 % đã ghi trước; nó sẽ
được chạy lại đúng luật đó khi có thêm tổ. Nhật ký đủ 33 lần thử, mỗi lần học được gì và vì sao bỏ:
[reports/nhat_ky_huan_luyen.md](reports/nhat_ky_huan_luyen.md). 33 điều rút ra từ những lần thua:
[reports/chung_cat/quy_tac.md](reports/chung_cat/quy_tac.md).

**Ba câu hỏi, không phải một.** Mùa mật trôi đi, tiếng tổ cũng đổi theo, nên một mô hình chỉ cần đoán "đầu mùa hay
cuối mùa" là đã có điểm đẹp. Nghe Tổ chấm riêng câu khó: mất chúa so với chúa cũ (0,78), và hồi phục so với chưa có
chúa (0,82). Mô hình nào chỉ học lịch sẽ thắng câu này và thua câu kia; mô hình được chọn giữ được cả hai.

![Mỗi mô hình ở hai câu hỏi khó: mất chúa và hồi phục](reports/figures/models.png)

## Ba ý tưởng làm nên kết quả

**1. Nghe nhịp, đừng nghe giọng.** Thay vì phổ âm (thứ mỗi chiếc micro thu một kiểu), mô hình nghe **522 đặc trưng
về sự biến động** của tiếng tổ: âm thanh dao động ra sao, đổi nhanh hay chậm, đều hay giật. Nhịp ấy là của đàn ong,
không phải của máy ghi.

**2. Mỗi tổ tự làm mốc cho mình.** Mười hai giờ đầu của chính tổ đó là mốc. Điểm của mỗi giờ được trừ đi mốc ấy, rồi
lấy trung bình 24 giờ. Chỉ hai bước này đưa điểm từ **0,60 lên 0,81**.

![Chấm thẳng, trừ mốc của tổ, rồi lấy trung bình 24 giờ](reports/figures/own_mark.png)

**3. Một mô hình gọn, chọn theo trường hợp xấu nhất.** Hồi quy logistic và rừng ngẫu nhiên cùng bỏ phiếu. Trong 24
phương án, đây là phương án có **điểm tệ nhất cao nhất**, kể cả khi gặp loại máy ghi chưa từng nghe. Mạng học sâu
cũng được thử nghiêm túc (0,43 đến 0,45 trên tổ chưa nghe) và được để lại ngoài sản phẩm.

## Yếu tố môi trường: một phát hiện đáng giá

Nhiệt độ, độ ẩm, áp suất trong tổ và thời tiết được đưa vào thí nghiệm đúng như kế hoạch. Kết quả bất ngờ: **chỉ
riêng cảm biến** đã cho điểm tuyệt đối 1,00 khi chia ngẫu nhiên, rồi rơi xuống **0,46** trên tổ chưa nghe. Cảm biến
không biết gì về ong chúa. Chúng biết hôm nay là ngày nào, và trong bộ dữ liệu, ngày tháng trùng với giai đoạn của
tổ. Ghép cảm biến vào âm thanh cũng không giúp gì trên tổ mới (0,52 thành 0,51).

![Âm thanh, cảm biến và ghép cả hai dưới từng cách chia](reports/figures/environment.png)

Vì vậy Nghe Tổ dùng môi trường đúng chỗ của nó: **làm bối cảnh để đọc cảnh báo**, không làm căn cứ kết luận.

| Điều kiện | Giờ yên ổn bị nhắc nhầm (mức theo dõi) |
| :--- | :--- |
| Buổi sáng, 6 đến 12 giờ | **12 %** |
| Buổi tối, 18 đến 24 giờ | 27 % |
| Trời dưới 20 °C | 21 % |
| Trời 20 đến 28 °C | 16 % |
| Gió dưới 3 m/s | 15 % |
| Gió trên 3 m/s | 20 đến 22 % |

Nắng, mưa, nóng, lạnh chỉ làm cảnh báo xê dịch vài điểm phần trăm. Lời khuyên rút ra rất gọn: **đọc sổ theo dõi vào
buổi sáng**.

![Nhắc nhầm và bắt đúng theo giờ trong ngày, nhiệt độ, độ ẩm, gió và nhiệt độ trong tổ](reports/figures/weather.png)

## Hai mức cảnh báo, kiểm trên từng tổ

Ngưỡng của mỗi tổ được đặt từ ba tổ còn lại, rồi cho chạy lại toàn bộ nhật ký của tổ đó như thể đang theo dõi thật.

| Tổ | Mức theo dõi: bắt được | Chậm sau khi có vấn đề | Mức báo động: bắt được |
| :--- | :--- | :--- | :--- |
| S4 | **96 %** số giờ có vấn đề | 3,9 giờ | **95 %** |
| S5 | 60 % | ngay giờ đầu | 50 % |
| S3 | 71 % | 18 giờ | 23 % |
| S1 | 38 % | 48 giờ | 0 % |

Tổ S4 được báo trong vòng bốn giờ. Tổ S1 là tổ khó nhất: mức theo dõi vẫn lên tiếng sau hai ngày, còn mức báo động
thì im. Bảng này nằm nguyên trong ứng dụng, để người dùng biết cảnh báo đáng tin đến đâu.

## Nói thẳng về giới hạn

- **Máy ghi khác loại:** trên loại máy ghi mô hình chưa từng nghe, điểm còn **0,69** (0,56 đến 0,82). Dùng được, nhưng
  nên chạy thử song song với kiểm tra tay trong mùa đầu.
- **Cần ghi đều mỗi giờ:** 24 bản ghi một ngày cho 0,81; 8 bản ghi cho 0,76; một bản ghi một ngày chỉ còn 0,65.
  Sản phẩm cần máy ghi tự động, không phải điện thoại thỉnh thoảng đem ra thu.
- **Cần mốc của chính tổ:** không có mốc 0,65; mốc 1 giờ 0,77; mốc 3 giờ 0,83; mốc 12 giờ 0,81. Vài giờ đầu là đủ.
- **Một đoạn ghi lẻ chỉ để tham khảo:** 0,57 đến 0,64. Kết luận đến từ cả ngày, không đến từ một phút.
- **Chưa phân biệt "mất chúa" với "chúa mới chưa được nhận"** (0,58): ứng dụng gộp thành một lời nhắc, "nghi có vấn đề
  về ong chúa, mở tổ kiểm tra".
- **Trại lạ còn khó hơn tổ lạ:** ở trại mới với máy ghi ESP32, điểm là 0,66. Một nhóm nghiên cứu có 3.285 tổ
  ([Abdollahi và cộng sự, 2026](https://arxiv.org/html/2609.37845v1)) cũng đo được 0,81 trên tổ chưa nghe và 0,63
  trên trại chưa nghe. Khoảng cách này là của bài toán, chưa ai xoá được.
- **Mới có bốn tổ.** Đây cũng là tin tốt nhất: học từ 1 tổ được 0,63, 2 tổ được 0,74, 3 tổ được 0,80. Đường đi lên
  chưa có dấu hiệu chững lại, mỗi tổ mới thêm vào là một bậc nữa.

![Thêm tổ để học, điểm trên tổ chưa nghe tăng đều](reports/figures/hives_needed.png)

![Ghi âm càng thưa, điểm theo ngày càng yếu](reports/figures/per_day.png)

![Độ dài mốc và số giờ lấy trung bình](reports/figures/mark_sweep.png)

## Ứng dụng web cho người nuôi ong

![Trang chủ: sổ của tổ S4, điểm từng giờ và kết luận trong ngày](assets/screenshots/trang-chu.jpg)

Trang web là một **sổ theo dõi từng tổ**: thu âm hoặc tải tệp lên, đánh dấu những bản ghi lúc tổ đang ổn làm mốc, và
mỗi ngày nhận một trong ba lời: *yên ổn*, *theo dõi*, *báo động*, kèm việc cần làm. Tiêu chí của từng lời, số bản ghi
còn thiếu, độ tin đã đo và giới hạn đều hiện ngay trên trang, bằng lời của người nuôi ong.

29 bản ghi mẫu của bốn tổ nghe được ngay trên trang, mỗi bản kèm phổ âm, kết luận từng đoạn 5 giây, điểm so với mốc
của tổ và ghi chú từ cảm biến trong tổ.

![Một bản ghi mẫu: điểm so với mốc, từng đoạn 5 giây, phổ âm và ghi chú cảm biến](assets/screenshots/ban-ghi.jpg)

Nhật ký thật của bốn tổ, từng giờ một, đặt cạnh nhiệt độ, độ ẩm và ghi chép của người nuôi: xem cảnh báo lên tiếng
khi nào qua cả đợt bắt chúa ra và thả chúa mới.

![Nhật ký từng giờ của tổ S4: điểm ngày, hai vạch, giờ báo động, nhiệt độ và độ ẩm](assets/screenshots/nhat-ky.jpg)

**Mỗi kết quả đều tìm lại được.** Máy chủ trả kèm một mã truy vết cho mỗi lần phân tích. Từ mã đó đọc lại được mô
hình nào đã trả lời (phiên bản và mã băm tệp), bản ghi dài bao nhiêu, từng bước mất bao lâu, kết luận và lý do chưa
chắc. Âm thanh, tên tệp và số đo cảm biến không được lưu. Cách vận hành, gỡ lỗi và các số cần theo dõi nằm trong
[docs/quan_ly_van_hanh.md](docs/quan_ly_van_hanh.md).

## So với bản 1

| | Bản 1 | Bản 2 |
| :--- | :--- | :--- |
| Dữ liệu | 35 bản ghi 10 phút, chỉ âm thanh | 1.222 bản ghi theo giờ, 118 giờ, có cảm biến và thời tiết |
| Yếu tố môi trường | Không có | Đo, thử nghiệm và phân tích đầy đủ |
| Điểm khi chia ngẫu nhiên | Độ đúng 0,82 | AUROC 0,98 |
| Điểm trên tổ chưa từng nghe | **0 trên 35** bản ghi | AUROC **0,81**, bắt 65 % số giờ có vấn đề |
| Câu trả lời cho người dùng | Nhãn của một bản ghi | Theo dõi mỗi ngày, hai mức cảnh báo, tiêu chí rõ ràng |
| Mô hình | ResNet50 và SVM | 522 đặc trưng biến động, hồi quy logistic và rừng ngẫu nhiên |

## Giấy phép và nguồn dữ liệu

Mã nguồn, mô hình đã huấn luyện và tài liệu trong kho dùng **giấy phép MIT**: được dùng, sửa và phân phối, kể cả cho
mục đích thương mại, miễn là giữ dòng bản quyền và văn bản giấy phép. Phần mềm được cung cấp nguyên trạng, không bảo hành.

| Phần | Nguồn | Giấy phép | Dùng để |
| :--- | :--- | :--- | :--- |
| Mã nguồn, mô hình, tài liệu | Kho này | MIT, xem [LICENSE](LICENSE) | |
| Smart Bee Colony Monitor | Anna Yang, Kaggle `annajyang/beehive-sounds` | CC0 1.0 | Huấn luyện, chấm điểm, bản ghi mẫu trên trang web |
| NU-Hive | Nolasco và Benetos, Zenodo [10.5281/zenodo.1321278](https://doi.org/10.5281/zenodo.1321278) | CC BY 4.0 | Chỉ bước nhận biết "có nghe thấy ong hay không" |
| Bulić 2026 (ba tổ, máy ESP32) | Bộ dữ liệu của Bulić | Không ghi giấy phép | Chỉ chấm điểm; không huấn luyện, không nằm trong kho |

Bảng đầy đủ từng phần, điều kiện dùng lại và cách ghi công: [NOTICE.md](NOTICE.md).
