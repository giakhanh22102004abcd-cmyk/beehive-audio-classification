# Nghe Tổ: nghe tiếng tổ ong, báo sớm chuyện ong chúa

Một chiếc micro đặt trong thùng ong, mỗi giờ ghi vài phút (trong bộ dữ liệu: thường 6 đoạn một phút). Từ chừng đó, Nghe Tổ nói cho người nuôi biết **tổ nào
đang có vấn đề về ong chúa** mà không cần mở nắp, nhấc cầu hay làm đàn ong hoảng. Trong một thí nghiệm 4 tổ, trên tổ
mô hình **chưa từng nghe**, điểm theo dõi hằng ngày tách được tổ có vấn đề khỏi tổ yên ổn với **AUROC 0,81**. Con số
đó có điều kiện, và README nói rõ: lúc học vẫn có một tổ bị lấy chúa cùng ngày và một tổ cùng loại máy ghi với tổ đem chấm; giấu luôn tổ cùng ngày thì
còn **0,59**, chưa phân biệt được với may rủi. Bốn tổ là quá ít để nói chắc hơn thế.

> Bản 2 của đồ án môn DPL302 (Khoa Trí tuệ nhân tạo, Trường Đại học FPT, cơ sở Đà Nẵng): làm lại từ đầu trên bộ
> dữ liệu mới, thêm yếu tố môi trường, và chấm điểm theo cách khắt khe nhất mà dữ liệu cho phép. Mọi con số bên
> dưới do chính kho mã này sinh ra, bảng gốc nằm trong [reports/tables](reports/tables) và
> [reports/final.json](reports/final.json). Cách làm từng bước có trong
> [trang Notion của tác giả](https://app.notion.com/p/ng-Gia-Kh-nh-Portfolio-AI-Engineer-c419a2d4506983d0a53b01bd12ce4331).
>
> [Hồ sơ tác giả](https://github.com/giakhanh22102004abcd-cmyk) · Vai trò: **Trưởng nhóm**

![Bốn tổ ong qua từng giờ: điểm theo dõi, mức theo dõi và mức báo động](reports/figures/timeline.png)

## Cải tiến mỗi ngày

Dự án được làm tiếp hằng ngày, và lần thử nào cũng được ghi lại, kể cả lần thua. Toàn bộ nằm trong
[sổ cải tiến theo ngày](NHAT_KY_CAI_TIEN.md).

| Ngày | Việc mới nhất |
| :--- | :--- |
| 14/12/2026 | Đo lại chính các phép chấm và so với các bài đã công bố theo đúng cách họ chấm; sửa các con số README nói quá; thêm 11 quy tắc. Sản phẩm truy vết được từng lần phân tích; 5 hướng cải tiến mô hình, chưa hướng nào được nhận |
| 09/12/2026 | Đem mô hình ra chấm ở một trại ong hoàn toàn mới (0,66; ngày 14/12 đo lại: chỉ đủ làm phép thử khói); thử 11 cách cải tiến, giữ mô hình |
| 08/12/2026 | Phát hành bản 2 và trang web cho người nuôi ong |

Đến nay: **37 lần thử có ghi số**, **44 quy tắc** rút ra từ những lần thua, 76 kiểm thử tự động.

## Những con số đáng nói nhất

| | |
| :--- | :--- |
| **Dữ liệu mới** | 7.100 đoạn một phút, 1.222 bản ghi theo giờ, **118 giờ** âm thanh của 4 tổ ong qua các giai đoạn chúa cũ, mất chúa, chúa mới chưa được nhận, chúa mới đã được nhận (S3 dừng trước khi chúa mới được nhận; S5 chỉ có 2 giờ với chúa cũ, đều dùng làm mốc). Đi kèm nhiệt độ, độ ẩm, áp suất trong tổ và thời tiết ngoài trời. |
| **Phát hiện tổ có vấn đề về ong chúa** (tổ chưa từng nghe, cùng thí nghiệm) | AUROC **0,81** (lấy mẫu lại theo ngày: 0,70 đến 0,91). Lúc học có tổ bị lấy chúa cùng ngày và tổ cùng loại máy ghi |
| **Giấu cả đợt** (tổ bị lấy chúa cùng ngày cũng không được nghe) | AUROC **0,59** (0,45 đến 0,73); câu yếu hơn trong từng tổ, so với mọi cách dời thời điểm dọc theo giờ của chính tổ: p = 0,12: **chưa phân biệt được với may rủi** |
| **Phát hiện mất chúa** (so với lúc còn chúa cũ) | AUROC **0,78** (0,61 đến 0,93); 3 tổ, 2 ngày lấy chúa |
| **Nhận ra tổ đã hồi phục** (chúa mới được nhận) | AUROC **0,82** (0,70 đến 0,92) |
| **Chấm từng bản ghi một, như các bài báo chấm** | Nghe Tổ 0,60; cách làm quen thuộc (phổ âm) 0,49 đến 0,52 |
| **Mức "theo dõi"** | Bắt được **65 %** số giờ tổ có vấn đề, **81 %** số giờ yên ổn không bị nhắc |
| **Mức "báo động"** | Chắc tay hơn: **89 %** số giờ yên ổn không bị báo, bắt 38 % số giờ có vấn đề |
| **Chấm ở một trại hoàn toàn mới** (máy ghi ESP32, không học lại gì) | AUROC 0,66 trong cùng tổ và cùng máy. Chỉ là phép thử khói: mô hình không sụp, nhưng bộ này quá nhỏ để đo độ chính xác |
| **Số lần thử có ghi số** | **37**, lần thua cũng ghi lại; từ vòng 7, luật nhận hay bỏ được ghi trước khi chạy |
| **Độ tin của mã** | 76 kiểm thử tự động, chạy lại sau mỗi lần đẩy mã |
| **Truy vết** | Mỗi lần phân tích để lại một dòng ghi và một mã để tìm lại |

## Vì sao tin được con số này

**Thi thật, không thi thử.** Chia dữ liệu ngẫu nhiên thì mô hình nào cũng gần như hoàn hảo: 0,97 đến 1,00. Nhưng lúc
đó mô hình được nghe chính tổ ấy, chính ngày ấy trong lúc học. Đem sang một tổ chưa từng nghe, cũng những mô hình đó
rơi về 0,49 đến 0,52. Nghe Tổ chọn báo cáo ở bậc khó: **mỗi tổ lần lượt bị giấu hẳn khỏi lúc học**, rồi mới đem ra chấm.

![Cùng một mô hình, sáu cách chia dữ liệu: càng giống đời thật, điểm càng rơi](reports/figures/ladder.png)

**Ngay cả việc chọn mô hình cũng bị giấu đề.** 24 phương án được so với nhau chỉ trên các tổ dùng để học; tổ đem ra
chấm không có mặt trong lúc chọn. Tính cả khâu chọn, điểm vẫn là **0,77** (0,63 đến 0,88).

**Nhưng bốn tổ chỉ là hai ngày lấy chúa.** Hai tổ S1 và S4 bị lấy chúa cùng một buổi chiều, S3 và S5 cùng một ngày
khác. Giấu một tổ thì tổ cùng ngày của nó vẫn nằm trong lúc học. Giấu cả đợt thì điểm còn **0,59** (0,45 đến 0,73), và
khi so với việc dời ngẫu nhiên thời điểm mất chúa dọc theo chính các giờ của tổ, kết quả chưa phân biệt được với may
rủi (p = 0,12). Đây mới là con số thật thà nhất về một tổ mới ở một thời điểm mới. Cùng phép thử đó, công thức phổ âm
với cây quyết định đạt 0,79 đến 0,85 nhưng đảo ngược trên loại máy ghi chưa nghe (0,24 đến 0,27): trên bốn tổ, chưa
công thức nào giữ được cả ba phép thử.

**Tìm rộng hơn chưa chắc đã tốt hơn.** Vòng tìm kiếm thứ hai thêm 17 phương án nữa (điều chuẩn mạnh hơn, mỗi tổ nặng
như nhau khi học, học thẳng "có vấn đề hay không", Extra Trees, bỏ phiếu ba mô hình) và chấm lại theo đúng quy trình
lồng nhau. Điểm chung lên **0,84**, nhưng câu khó nhất là phát hiện mất chúa lại tụt: 0,76 xuống 0,71 trên loại máy
ghi đã nghe, 0,49 xuống 0,46 trên loại chưa nghe. Chỉ có ba tổ để chọn nên chọn giữa 41 phương án thành chọn may rủi:
mỗi tổ đem chấm nhận một mô hình khác nhau. Lấy trung bình ba phương án tốt nhất cũng không cứu được (0,71 và 0,49). Nghe
Tổ giữ quy trình 24 phương án; bảng so sánh nằm trong
[reports/tables/ml_nested_round2.csv](reports/tables/ml_nested_round2.csv).

**Đem sang một trại hoàn toàn mới.** Nghe Tổ được chấm thêm trên bộ dữ liệu mới nhất tìm được: ba tổ ghi tháng 8 và
9/2026 bằng máy ESP32 ở một trại khác hẳn; theo mô tả của bộ dữ liệu, mỗi tổ chia đôi, nửa giữ chúa, nửa mất chúa, nhưng bảng phiên của bộ không đọc được thành một nửa tổ cố định. Không học lại gì, mô hình xếp
**0,66** trong cùng tổ và cùng máy (học theo đoạn 10 giây: 0,70). Đọc kỹ lại bộ này ở vòng 12 thì nó chỉ đủ làm phép
thử khói: chỉ hai cặp phiên so được sạch (0,73 và 0,64, đều đúng chiều, mỗi cặp nhiễu khoảng ±0,1); ở một nhóm ba phiên, khi máy ghi chuyển
sang vị trí khác mà trạng thái không đổi, điểm đã tách 0,87 (cặp tương tự còn lại 0,52; cặp cùng trạng thái sạch duy nhất 0,43); 79 % số tệp của một máy ghi là phiên mất chúa. Nghĩa là mô
hình không sụp ở máy ghi lạ, nhưng 0,66 không đo được nó phát hiện mất chúa tốt đến đâu.

**Luật ghi trước, và đo cả trọng tài.** Từ vòng 7, mỗi lần thử ghi điều kiện nhận hay bỏ vào đầu tệp mã trước khi
chạy. Các vòng gần nhất:

| Lần thử | Trên bộ gốc (câu khó nhất, máy ghi lạ) | Ở trại mới (chỉ là phép thử khói) | Kết luận |
| :--- | :--- | :--- | :--- |
| Mô hình đang dùng | 0,605 | 0,660 | |
| Chưng cất mô hình, 8 cách dạy trò | cao nhất 0,581 | cao nhất 0,694 | Thua, bỏ |
| Ghép 5 mô hình, có mạng học sẵn CNN14 | **0,677** | 0,519 | Không qua lấy mẫu lại (84 %, cần 90 %): bỏ |
| Độ to của tổ so với mốc | 0,505 | | Không có tín hiệu, bỏ |
| Cho mô hình nghe qua máy ghi giả lập | **0,700** | 0,652 | Qua 4 trong 5 điều kiện (82 %, cần 90 %): chưa nhận |
| Học thêm từ tổ không nhãn (học trò ồn) | | | Nhãn tự chấm chỉ đúng 48,6 %: không đạt |

Rồi vòng 12 và 14 đo chính các phép chấm. Với bốn tổ (hai ngày lấy chúa), một mức tăng thật phải cỡ +0,15 mới được
nhận ra; trại mới thì chỉ có hai cặp phiên so sạch, nên cột "ở trại mới" bên trên nằm trong nhiễu của nó. Vì vậy từ
nay không chạy thêm vòng nhận mô hình nào trên bốn tổ này: cần ít nhất 5 lần mất chúa mới, độc lập, có ngày, và luật
nhận đã ghi sẵn. Nhật ký đủ 37 lần thử, mỗi lần học được gì và vì sao bỏ:
[reports/nhat_ky_huan_luyen.md](reports/nhat_ky_huan_luyen.md). 44 điều rút ra từ những lần thua:
[reports/chung_cat/quy_tac.md](reports/chung_cat/quy_tac.md).

**Ba câu hỏi, không phải một.** Mùa mật trôi đi, tiếng tổ cũng đổi theo, nên một mô hình chỉ cần đoán "đầu mùa hay
cuối mùa" là đã có điểm đẹp. Nghe Tổ chấm riêng câu khó: mất chúa so với chúa cũ (0,78), và hồi phục so với chưa có
chúa (0,82). Mô hình nào chỉ học lịch sẽ thắng câu này và thua câu kia; mô hình được chọn giữ được cả hai khi tổ
cùng đợt có trong lúc học (giấu cả đợt thì câu mất chúa còn 0,58).

![Mỗi mô hình ở hai câu hỏi khó: mất chúa và hồi phục](reports/figures/models.png)

## Ba ý tưởng làm nên kết quả

**1. Nghe nhịp, đừng nghe giọng.** Thay vì phổ âm (thứ mỗi chiếc micro thu một kiểu), mô hình nghe **522 đặc trưng
về sự biến động** của tiếng tổ: âm thanh dao động ra sao, đổi nhanh hay chậm, đều hay giật. Nhịp ấy ít phụ thuộc
cách mỗi micro thu âm hơn phổ âm, dù vẫn dịch đi khi đổi máy ghi.

**2. Mỗi tổ tự làm mốc cho mình.** Mười hai giờ đầu của chính tổ đó là mốc. Điểm của mỗi giờ được trừ đi mốc ấy, rồi
lấy trung bình 24 giờ. Chỉ hai bước này đưa điểm từ **0,60 lên 0,81** khi giấu từng tổ (giấu cả đợt: 0,48 lên 0,59).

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
| S5 | 60 % | không đo được (mất chúa từ trước giờ chấm đầu tiên) | 50 % |
| S3 | 71 % | 18 giờ (mức theo dõi đã bật ở 46 % số giờ trước khi mất chúa) | 23 % |
| S1 | 38 % | 48 giờ | 0 % |

Tổ S4 được báo trong vòng bốn giờ. Tổ S1 là tổ khó nhất: mức theo dõi vẫn lên tiếng sau hai ngày, còn mức báo động
thì im. Chỉ ba tổ đo được độ trễ (hai ngày lấy chúa), và tổ cùng đợt có trong lúc học; giấu cả đợt thì S4 vẫn được báo sau 6
giờ, S3 sau 30 giờ, S1 không được báo trong 4 ngày. Bảng này nằm nguyên trong ứng dụng, để người dùng biết cảnh báo
đáng tin đến đâu.

## Nói thẳng về giới hạn

- **Máy ghi khác loại:** trên loại máy ghi mô hình chưa từng nghe, điểm còn **0,69** (0,56 đến 0,82), riêng câu mất
  chúa 0,61 (0,33 đến 0,83) và tổ S3 bị xếp ngược. Chưa chứng minh được phát hiện mất chúa trên máy ghi lạ: nên chạy
  thử song song với kiểm tra tay trong mùa đầu.
- **Cần ghi đều mỗi giờ:** 24 bản ghi một ngày cho 0,81; 8 bản ghi cho 0,76; một bản ghi một ngày chỉ còn 0,65.
  Sản phẩm cần máy ghi tự động, không phải điện thoại thỉnh thoảng đem ra thu.
- **Cần mốc của chính tổ:** không có mốc 0,65; mốc 1 giờ 0,77; mốc 3 giờ 0,83; mốc 12 giờ 0,81. Vài giờ đầu là đủ.
- **Một đoạn ghi lẻ chỉ để tham khảo:** 0,57 đến 0,64. Kết luận đến từ cả ngày, không đến từ một phút.
- **Chưa phân biệt "mất chúa" với "chúa mới chưa được nhận"** (0,58): ứng dụng gộp thành một lời nhắc, "nghi có vấn đề
  về ong chúa, mở tổ kiểm tra".
- **Trại lạ còn khó hơn tổ lạ:** một nhóm nghiên cứu có 3.285 tổ
  ([Abdollahi và cộng sự, 2026](https://arxiv.org/html/2609.37845v1)) đo được 0,81 trên tổ chưa nghe và 0,63 trên
  trại chưa nghe, chấm từng đoạn ghi 15 giây. Chấm cùng kiểu đó (từng bản ghi, không mốc), Nghe Tổ được 0,60, và chưa
  đo được ở trại lạ vì chưa có trại lạ nào đủ dữ liệu để chấm. Con số 0,81 của sản phẩm là một bài toán khác, có mốc
  riêng của tổ và gộp 24 giờ; không đặt cạnh 0,81 của họ.
- **Mới có bốn tổ, hai ngày lấy chúa.** Học từ 1 tổ được 0,63, 2 tổ 0,74, 3 tổ 0,80, nhưng mức tăng ấy đến từ tổ cùng
  loại máy ghi (+0,17) và tổ cùng đợt (+0,10) với tổ đem chấm; một tổ không liên quan chỉ thêm 0,02. Tổ mới ở nơi khác
  quý nhất khi làm trọng tài: cần ít nhất 5 lần mất chúa mới, độc lập, có ngày.

![Thêm tổ để học: điểm trên tổ chưa nghe tăng, phần lớn nhờ tổ cùng loại máy ghi và tổ cùng đợt với tổ đem chấm](reports/figures/hives_needed.png)

![Ghi âm càng thưa, điểm theo ngày càng yếu](reports/figures/per_day.png)

![Độ dài mốc và số giờ lấy trung bình](reports/figures/mark_sweep.png)

## So với các bài đã công bố

Một con số chỉ so được với số chấm cùng cách: cùng kiểu chia dữ liệu, cùng đơn vị chấm. Bảng đầy đủ, mỗi số của bài
khác đã được mở lại bài gốc để kiểm: [reports/chung_cat/moc_cong_bo.md](reports/chung_cat/moc_cong_bo.md).

| Cách chấm | Cao nhất đã công bố | Nghe Tổ |
| :--- | :--- | :--- |
| Chia ngẫu nhiên | 95 đến 99,9 % (nhiều bài) | 0,92 từng bản ghi; các mô hình phổ âm 0,97 đến 1,00 |
| Đúng 4 tổ SBCM, để riêng từng tổ | Mạng CNN đúng 34 đến 80 %, ba tổ dưới mức đoán luôn một nhãn, tổ còn lại hơn khoảng 1 điểm ([Bricout và cộng sự, 2024](https://www.mdpi.com/1424-8220/24/18/6067)); hai kho mã mở: AUROC 0,23 đến 0,46 và độ đúng 27 % | AUROC 0,60 chấm từng bản ghi như các bài (0,48 khi giấu cả đợt). Điểm sản phẩm 0,82 chấm khác cách, không đặt cạnh số của bài |
| NU-Hive (2 tổ), học tổ này chấm tổ kia | AUC 0,91 đến 0,94 ([Nolasco và cộng sự, 2019](https://arxiv.org/abs/1811.06330); [BioME, 2026](https://arxiv.org/abs/2602.09970)) | 0,48. Chưa so được: trên dữ liệu đang có, chính công thức của bài cũng chỉ cho 0,69 |
| Trại chưa nghe | AUROC 0,63 (3.285 tổ, kho riêng, [Abdollahi và cộng sự, 2026](https://arxiv.org/html/2609.37845v1)) | Chưa đo được |

Trên đúng 4 tổ SBCM, khi giấu từng tổ, AUROC từng bản ghi của Nghe Tổ (0,60 gộp 4 tổ; 0,57 đến 0,75 trong từng tổ)
cao hơn các AUROC đã công bố (0,23 đến 0,46). Nhưng
khoảng tin cậy của 0,60 còn chứa 0,5, các số đã công bố cũng quanh mức may rủi, và khi giấu cả đợt thì Nghe Tổ chưa
tách được khỏi may rủi. Mốc có ý nghĩa với người nuôi ong là tổ mới, ở
thời điểm mới và nơi mới. Với bốn tổ thì chưa đo được mốc đó. Nguồn duy nhất tìm được đủ điều kiện để đo là
**UrBAN** (Montréal, giấy phép CC BY 4.0). Bộ này có khoảng hai lần mất chúa có âm thanh, ghi ở một trại khác bằng
một loại máy ghi khác.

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
| Điểm trên tổ chưa từng nghe | **0 trên 35** bản ghi | AUROC **0,81** khi lúc học có tổ bị lấy chúa cùng ngày và tổ cùng loại máy ghi (giấu cả đợt: 0,59); bắt 65 % số giờ có vấn đề |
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
| Bee Together (đoạn NU-Hive và TBON) | Kaggle `augustin23/beetogether` | Chưa kiểm được | Chỉ trong các lần thử; không vào mô hình phát hành, không nằm trong kho |

Bảng đầy đủ từng phần, điều kiện dùng lại và cách ghi công: [NOTICE.md](NOTICE.md).
