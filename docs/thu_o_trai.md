# Thử máy ở một trại thật

> **Mục tiêu:** biết đèn có giúp chọn đúng tổ cần mở ở một trại mới không, bằng một phép thử mà người ngoài kiểm lại được.\
> **Điểm nhấn:** luật chấm nằm ở đây trước khi có số. Tới nay chưa trại nào được thử.

Bốn tổ ở California cho 0,81, ba tổ ở Montréal cho 0,56, và cả hai đều là số chấm lại từ dữ liệu của người khác. Câu hỏi còn lại chỉ trại thật mới trả lời được: *đi theo đèn có hơn đi bừa không?* Trang này và lệnh [`field_report.py`](../scripts/field_report.py) là đồ nghề để trả lời.

## 1. Luật chấm

> **Mục tiêu:** chốt cách kết luận trước khi mở tổ đầu tiên.\
> **Điểm nhấn:** so tổ đèn đỏ với tổ đèn xanh *bốc thăm*. Chỉ mở tổ đỏ thì không bao giờ biết máy bỏ sót bao nhiêu.

| Điều | Luật |
| --- | --- |
| Câu hỏi | Mở một tổ đèn đỏ có dễ gặp chuyện ong chúa hơn mở một tổ đèn xanh không? |
| Hai nhóm | Tổ đang đèn đỏ, và tổ đang đèn xanh do trang bốc thăm. Đèn vàng và đèn chưa sáng không tính |
| Có vấn đề | Không thấy chúa và không có trứng, có mũ chúa, hoặc một lỗ có mấy trứng |
| Ổn | Thấy chúa hoặc trứng mới |
| Không tính | "Chưa rõ", hoặc chỉ ghi bệnh mà không nói chúa còn hay mất. Quay mật, dời trại và những việc ghi ở *Ghi việc vừa làm* không phải một lần mở |
| Mỗi tổ | Tính một lần trong 28 ngày, để một lần mất chúa không bị đếm hai lần |
| Số lần mở | Định trước, mặc định 40 tổ đỏ và 40 tổ xanh. Chỉ chấm đúng chừng đó lần đầu tiên |
| Lúc xem kết quả | Một lần, khi đã đủ số. Trước đó lệnh chấm không in tỉ lệ nào |
| Kết luận | *Có ích* khi phép kiểm chính xác Fisher, một phía, cho p ≤ 0,05. Còn lại là *chưa thấy có ích* |

Trại nào đã bắt đầu thì giữ nguyên luật này tới cuối. Đổi luật là bắt đầu lại từ số không.

## 2. Cần mở bao nhiêu tổ

> **Mục tiêu:** biết trước phải bỏ ra bao nhiêu công.\
> **Điểm nhấn:** 40 lần mỗi nhóm là đủ khi cứ 10 tổ có 1 tổ gặp chuyện về chúa. Hiếm hơn thì phải mở nhiều hơn.

| Trong 100 tổ, số tổ có vấn đề về chúa | Đèn đỏ đúng | Đèn xanh sót | Cần mỗi nhóm | Nếu đèn phân biệt chỉ bằng một nửa |
| ---: | ---: | ---: | ---: | ---: |
| 20 | 49% | 10% | 19 | 84 |
| 10 | 30% | 4% | 32 | 142 |
| 5 | 17% | 2% | 56 | 263 |

*Tính sao cho cứ 100 lần thử có ít nhất 80 lần thấy được khác biệt có thật. Hai cột giữa giả định đèn đúng như trên bốn tổ California; chưa ai biết điều đó còn đúng ở nơi khác hay không, và chính nó là điều phép thử này đo.*

Nếu đèn chẳng nói lên gì, luật với 40 lần mỗi nhóm kết luận nhầm là "có ích" chừng 1 tới 3 trong 100 lần thử. Tính lại bảng: `python scripts/field_report.py --can-mo-bao-nhieu`.

## 3. Làm từng bước

> **Mục tiêu:** người ở trại làm được, không cần người kỹ thuật đứng cạnh.\
> **Điểm nhấn:** số tổ xanh bốc thăm phải bằng số tổ đỏ, và điều đã thấy phải ghi ngay cạnh thùng.

1. **Chốt trước.** Giống ong, số tổ, kiểu máy ghi, loại tệp, chỗ đặt máy, ngày bắt đầu, số lần mở mỗi nhóm. Máy ghi để mỗi giờ năm phút, lưu WAV, và giữ nguyên như vậy tới cuối. Điền [mẫu có sẵn](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/issues/new?template=1-chot-phep-thu.yml) của kho: GitHub ghi giờ, người ngoài kiểm được.
2. **Lập trại** trên trang, đặt máy, ghi tiếng lúc tổ khỏe ([hướng dẫn, mục 1 tới 4](huong_dan_nguoi_nuoi.md)).
3. **Đưa cả thẻ nhớ vào** ngay trước mỗi lượt mở tổ, ít nhất mỗi tuần một lần: *Trại hôm nay*, bấm *Đưa bản ghi vào*. Đèn phải là đèn của hôm đó.
4. **Xếp lượt đi,** rồi bấm *Bốc thăm thêm một tổ đèn xanh* tới khi số tổ xanh bằng số tổ đỏ.
5. **Mở, nhìn, ghi.** Nhìn đủ hai mặt các cầu, bấm điều đã thấy trước khi sang tổ khác. Có hai người thì một người giữ điện thoại, người mở tổ không được biết màu đèn.
6. **Mở *Việc khác*, bấm Sao lưu sổ** mỗi tuần, và giữ lại thẻ nhớ. Sổ chỉ có số đo; muốn dạy lại máy thì phải có tiếng.

## 4. Chấm

> **Mục tiêu:** ai cầm tệp sổ cũng ra cùng một kết luận.\
> **Điểm nhấn:** một lệnh, chỉ cần Python 3.8 trở lên.

```bash
python scripts/field_report.py so-trai-nghe-to-2027-03-01.json --tu 2027-01-10
```

`--tu` là ngày bắt đầu đã chốt. Chưa đủ số thì lệnh chỉ nói còn thiếu bao nhiêu. Đủ rồi thì nó in ba dòng: đèn đỏ đúng bao nhiêu, đèn xanh sót bao nhiêu (kèm khoảng 95%), và phép kiểm. Nhiều trại thì đưa nhiều tệp cùng lúc. Hai điện thoại dùng chung một trạm thì hai sổ ghi giống nhau: đưa cả hai, mỗi lần mở vẫn chỉ tính một lần.

## 5. Câu hỏi thứ hai: tiếng khỏe ghi bao lâu thì vững

> **Mục tiêu:** trả lời được câu mà bốn tổ California không trả lời nổi, từ chính cuốn sổ đã có, không thêm việc cho ai.\
> **Điểm nhấn:** luật viết sẵn ở đây, trước khi có tổ mới nào.

Hai lần ghi tiếng khỏe của cùng một tổ cho đèn khác màu ở 36 trong 100 giờ ([câu 40](phan_bien.md#40-ghi-tiếng-khỏe-vào-hôm-khác-thì-đèn-có-còn-như-vậy-không)). Ghi dài gấp đôi có vững hơn không thì hai tổ đủ dữ liệu trả lời ngược nhau.

| Điều | Luật |
| --- | --- |
| Quãng khỏe | Từ lúc ghi tiếng khỏe tới lần mở đầu tiên, khi lần ấy thấy chúa hoặc trứng mới |
| So | Trong quãng đó lấy các mốc liền nhau, không chung bản nào. Đếm các giờ về sau mà hai mốc cho hai màu |
| Mười hai hay hai mươi bốn bản | Mỗi tổ tính cả hai cách. Cần ít nhất 10 tổ |
| Đổi khi | Ở tổ đứng giữa, hai mươi bốn bản bớt được ít nhất 5 giờ trong 100. Ít hơn thì giữ mười hai |

```bash
python scripts/field_report.py so-trai-nghe-to-2027-03-01.json --moc
```

Lệnh này không cho biết đèn đúng hay sai, nên xem lúc nào cũng được, không lộ kết quả của câu hỏi chính.

## 6. Những chỗ dễ tự lừa mình

> **Mục tiêu:** thấy trước cái bẫy.\
> **Điểm nhấn:** bẫy lớn nhất là chỉ mở những tổ mà máy đã chỉ.

| Dễ sai | Tránh bằng cách |
| --- | --- |
| Chỉ mở tổ đỏ rồi khoe tỉ lệ đúng | Bốc thăm tổ xanh, bằng số tổ đỏ |
| Xem số giữa chừng, dừng đúng lúc đẹp | Định số lần mở trước; lệnh chấm giấu tỉ lệ tới lúc đủ |
| Đã biết đèn đỏ nên dễ "thấy" mất chúa | Ghi có trứng hay không, không ghi cảm giác; người mở không biết màu đèn |
| Một tổ mất chúa bị mở năm lần, đếm thành năm lần đúng | Mỗi tổ một lần trong 28 ngày |
| Tổ kêu lạ vì vừa bị mở hôm qua | Ghi lại mọi lần mở, kể cả lần không theo đèn |
| Đèn đỏ vì vừa mưa to, gió lớn | Chỉ đi mở theo đèn khi đã khô ráo đủ 24 giờ ([câu 27](phan_bien.md#27-trời-mưa-to-gió-lớn-thì-đèn-có-còn-đúng-không)) |
| Đèn đỏ vì máy nổ, loa hay đường xe sát thùng | Chọn thùng ở chỗ yên; ngày nào có máy chạy thì ghi vào sổ, chờ đủ 24 giờ yên mới đi mở theo đèn ([câu 38](phan_bien.md#38-trại-cạnh-đường-cạnh-máy-nổ-nhà-có-loa-thì-đèn-có-còn-đúng-không)) |
| Đổi tiếng lúc khỏe giữa chừng | Mỗi tổ một tiếng lúc khỏe từ đầu tới cuối ([câu 28](phan_bien.md#28-mở-tổ-thấy-khỏe-có-nên-lấy-tiếng-mới-làm-chuẩn-không)) |
| Trộn ong nội với ong ngoại | Khai *Giống ong* ở từng tổ. Tổ ong nội không có đèn, nên lệnh chấm tự bỏ ra |
| Bắt chúa ra cho đủ số | Đó là thí nghiệm khác: chấm riêng, nói rõ là chúa bị bắt |

## 7. Thử xong thì sao

> **Mục tiêu:** kết quả dùng được, dù thắng hay thua.\
> **Điểm nhấn:** thua cũng đăng.

- Tệp sổ và kết luận được đưa lên kho, kể cả khi đèn không có ích.
- Một trại chỉ nói cho trại đó, với cách đặt máy và giống ong ở đó.
- Đổi mô hình là chuyện khác: cần ít nhất 5 lần mất chúa mới, có ghi ngày, ở những ngày và trại khác nhau ([câu 31 phần phản biện](phan_bien.md#31-điều-gì-sẽ-làm-nhóm-đổi-kết-luận)). Mỗi tổ mất chúa tìm được trong phép thử này, còn giữ tiếng, là một lần như vậy.
