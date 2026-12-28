# Máy ghi tự ráp: một bo ESP32, một micro, một thẻ nhớ

> **Mục tiêu:** có máy ghi đủ rẻ để nghĩ tới chuyện gắn cho nhiều tổ, ghi đúng kiểu tệp mà trang và trạm đọc được.\
> **Điểm nhấn:** chương trình đã chạy trọn một tuần trong máy giả lập, không mất giờ nào. **Nhưng nhóm chưa ráp chiếc nào thật.** Ráp một chiếc, để trong nhà một tuần, thấy ổn rồi hãy đem ra trại.

Mỗi giờ máy tự thức dậy, ghi năm phút vào thẻ nhớ rồi ngủ tiếp. Bộ này dùng cùng loại bo (ESP32) và cùng loại micro (INMP441) với [hai máy đã ghi ra dữ liệu học](../models/nghe_to/README.md). Micro hỏng thì thay đúng loại này, gắn vào chỗ cũ là ghi tiếp được; đổi sang loại khác thì phải ghi lại tiếng khỏe từ đầu ([câu 42 phần phản biện](phan_bien.md#42-đổi-micro-hay-mua-micro-loại-khác-thì-đèn-có-còn-đúng-không)).

## 1. Mua gì

> **Mục tiêu:** mua đủ một lần.\
> **Điểm nhấn:** bốn mạch đầu hết 307.000 đồng một tổ, chưa có thẻ nhớ, nguồn và hộp.

| Thứ | Loại | Giá xem ngày 27/12/2026 |
| --- | --- | ---: |
| Bo ESP32 | NodeMCU-32S, loại 38 chân | [175.000 đồng](https://hshop.vn/kit-rf-thu-phat-wifi-ble-esp32-nodemcu-32s-ch340-ai-thinker) |
| Micro | INMP441 | [45.000 đồng](https://hshop.vn/cam-bien-am-thanh-inmp441-i2s-omnidirectional-microphone) |
| Đồng hồ | DS3231, có sẵn pin CR2032 | [75.000 đồng](https://dientu24hvn.com/san-pham/module-thoi-gian-thuc-rtc-ds3231/) |
| Khe thẻ nhớ | microSD, loại nhỏ có chân ghi `3V3` | [12.000 đồng](https://nshopvn.com/product/mach-ghi-doc-the-micro-sd) |
| Thẻ nhớ | 32 GB, chứa hơn bốn tháng | 150.000 đến 400.000 đồng, tùy nơi |
| Nguồn 5 V, hộp kín nước, dây, vỏ lưới cho micro | Xem [mục 7](#7-nguồn-điện-đo-trước-rồi-hãy-tin) và [vỏ micro trong hướng dẫn](huong_dan_nguoi_nuoi.md#1-đặt-máy-ghi) | Tùy trại |

**Ít tiền thì một hộp máy dùng cho nhiều tổ.** Mua mỗi tổ một micro, còn bo, đồng hồ và khe thẻ thì nằm chung một hộp, mỗi ngày rút sang tổ kế. Một hộp cho bốn tổ thì tiền mạch còn 111.000 đồng một tổ, nhưng mất chúa trung bình 3,5 ngày mới biết thay vì khoảng 1 ngày, và 29 trong 100 lần không có tin nào ([câu 30 phần phản biện](phan_bien.md#30-gắn-máy-cho-mọi-tổ-thì-có-đáng-tiền-không)). Muốn vậy phải thêm một đầu cắm ở vách thùng cho năm dây của micro; nhóm chưa ráp thử chỗ này.

Vì sao cần đồng hồ riêng: đồng hồ có sẵn trong bo chạy sai khi máy ngủ và quên hẳn giờ khi mất điện. Bản ghi sai giờ thì máy so nhầm ngày.

## 2. Nối dây

> **Mục tiêu:** nối đúng ngay lần đầu.\
> **Điểm nhấn:** mười sáu dây, không dây nào chạm vào 5 V. Chân trong hình xếp đúng thứ tự trên bo.

<img src="images/may-ghi-noi-day.svg" width="900" alt="Sơ đồ nối dây: micro INMP441 nối vào GPIO32, 33, 25; đồng hồ DS3231 vào GPIO22, 21; khe thẻ nhớ vào GPIO18, 19, 23, 5; cả ba lấy điện 3,3 V của bo">

| Từ | Chân | Tới chân của bo |
| --- | --- | --- |
| Micro INMP441 | `VDD` | `3V3` |
| Micro INMP441 | `GND` và `L/R` | `GND` |
| Micro INMP441 | `SD` | `GPIO32` |
| Micro INMP441 | `SCK` | `GPIO33` |
| Micro INMP441 | `WS` | `GPIO25` |
| Đồng hồ DS3231 | `VCC` | `3V3` |
| Đồng hồ DS3231 | `GND` | `GND` |
| Đồng hồ DS3231 | `SCL` | `GPIO22` |
| Đồng hồ DS3231 | `SDA` | `GPIO21` |
| Khe thẻ nhớ | `3V3` | `3V3` |
| Khe thẻ nhớ | `GND` | `GND` |
| Khe thẻ nhớ | `SCK` | `GPIO18` |
| Khe thẻ nhớ | `MISO` | `GPIO19` |
| Khe thẻ nhớ | `MOSI` | `GPIO23` |
| Khe thẻ nhớ | `CS` | `GPIO5` |

- **Đừng nối đồng hồ vào 5 V.** Nhiều mạch DS3231 có đường sạc cho pin; ở 5 V, viên CR2032, loại không sạc được, sẽ bị sạc.
- Khe thẻ loại to, có IC nguồn riêng và chân ghi `VCC` 4,5–5,5 V, thì chân đó nối `5V`. Loại nhỏ ghi `3V3` như ở bảng thì nối `3V3`.
- Thứ tự chân theo [bảng chân của hãng Espressif](https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html). Bo của bạn in khác thì theo chữ in trên bo.

## 3. Nạp chương trình

> **Mục tiêu:** làm một lần cho mỗi bo, chừng mười phút.\
> **Điểm nhấn:** chỉ cần dây USB và phần mềm Thonny miễn phí.

1. Cài [Thonny](https://thonny.org/), cắm bo vào máy tính bằng dây USB.
2. Vào *Run → Configure interpreter*, chọn *MicroPython (ESP32)*, bấm *Install or update MicroPython*, chọn cổng của bo và bản *ESP32* mới nhất.
3. Mở tệp [`may_ghi/main.py`](../may_ghi/main.py), chọn *File → Save as → MicroPython device*, đặt đúng tên `main.py`.
4. Rút dây. Từ nay cứ có điện là máy tự chạy.

Muốn sửa lại sau này: cắm điện, đèn trên bo sáng liền ba giây, trong lúc đó bấm giữ nút **BOOT**. Máy dừng và nhường chỗ cho Thonny.

## 4. Thẻ nhớ và tệp cài đặt

> **Mục tiêu:** máy biết nó đang ở tổ nào, và bây giờ là mấy giờ.\
> **Điểm nhấn:** một tệp chữ `may-ghi.txt` trên thẻ là đủ, sửa bằng Notepad.

Định dạng thẻ kiểu FAT32, chép [tệp mẫu](../may_ghi/may-ghi.txt) vào thẻ rồi sửa:

| Dòng | Nghĩa | Không ghi thì |
| --- | --- | --- |
| `to = To 1` | Tên tổ. Viết có dấu cũng được, máy tự bỏ dấu | Cất chung vào thư mục `Ghi am` |
| `khu = Khu A` | Tên khu | Không chia khu |
| `gio = 2026-12-27 06:30` | Đặt lại đồng hồ: ghi giờ sắp bật máy. Máy dùng một lần rồi tự xóa dòng này | Giữ giờ đang có |
| `khoe = 1` | Vừa mở tổ, thấy chúa và trứng mới: mười hai bản đầu là tiếng lúc khỏe | Ghi như thường |
| `phut = 5` | Mỗi giờ ghi mấy phút | 5 |
| `tang = 4` | Mức thu, từ 0 đến 8. Chọn rồi thì giữ nguyên cả mùa | 4 |

Máy cất tệp đúng kiểu thư mục mà [trang](huong_dan_nguoi_nuoi.md#4-lập-trại-đưa-cả-thẻ-nhớ-vào-một-lần) và [trạm](tram_o_trai.md#2-xếp-thư-mục) đọc, nên đưa cả thẻ vào là nhận ra tổ, khu và giờ:

```text
Khu A/
  To 1/
    khoe/20261227_070000.wav      mười hai bản đầu
    20261227_190000.wav           mọi bản sau đó
nhat-ky.txt                       mỗi giờ một dòng: ghi được gì, tiếng to nhất bao nhiêu, thẻ còn bao nhiêu, có gì lạ
```

## 5. Gửi thẳng về trạm qua Wi-Fi

> **Mục tiêu:** không ai phải đi lấy thẻ, và điện thoại được nhắn trong vài giờ chứ không đợi tới lần lấy thẻ sau.\
> **Điểm nhấn:** thêm bốn dòng vào `may-ghi.txt`. Không có mạng thì máy vẫn ghi vào thẻ như thường.

| Dòng | Nghĩa |
| --- | --- |
| `wifi = Tên mạng` | Wi-Fi của trại, loại 2,4 GHz |
| `matkhau = …` | Mật khẩu Wi-Fi. Nằm trên thẻ dưới dạng chữ thường, nên dùng một mạng riêng cho máy móc nếu có |
| `tram = 192.168.1.20:8000` | Địa chỉ [trạm](tram_o_trai.md#3-đưa-tiếng-từ-tổ-về-trạm) in ra khi chạy với `--web`. Nhớ [giữ địa chỉ này đứng yên](tram_o_trai.md#4-chạy-trạm) |
| `khoa = …` | Khóa đã đặt cho trạm |

Mỗi giờ, ghi xong thì máy bật Wi-Fi, lấy giờ của trạm, gửi những bản trạm chưa có rồi tắt Wi-Fi. Rớt mạng cả tuần thì những bản còn thiếu được gửi bù dần. Có trạm thì mạch đồng hồ DS3231 không bắt buộc nữa, nhưng thiếu nó mà mất điện đúng lúc rớt mạng thì máy phải chờ có mạng mới biết giờ để ghi.

**Sợ sóng Wi-Fi làm hại ong?** Bỏ bốn dòng trên thì máy không bật sóng lần nào. Người ta đã đo gì, nhóm biết tới đâu: [câu 44](phan_bien.md#44-sóng-wi-fi-của-máy-ghi-có-hại-ong-không).

## 6. Bật máy, nhìn đèn

> **Mục tiêu:** đứng cạnh thùng là biết máy có chạy không.\
> **Điểm nhấn:** sáng ba giây rồi nháy chậm ba lần là được. Nháy nhanh là đang báo lỗi.

| Đèn trên bo | Nghĩa | Làm gì |
| --- | --- | --- |
| Sáng ba giây, rồi nháy chậm ba lần | Thẻ, micro, đồng hồ đều được | Đậy hộp. Máy ghi vào đầu giờ tới |
| Nháy nhanh **2**, nghỉ, lặp lại | Không đọc được thẻ, hoặc thẻ đầy | Cắm lại thẻ, định dạng FAT32 |
| Nháy nhanh **3** | Micro im lặng | Xem lại sáu dây của micro |
| Nháy nhanh **4** | Chưa biết giờ | Thêm dòng `gio` vào `may-ghi.txt`, xem pin CR2032 |
| Nháy nhanh **5** | Lỗi khác | Đọc dòng cuối trong `nhat-ky.txt` |
| Nháy nhanh **6**, rồi mới nháy chậm ba lần | Chưa tới được trạm, máy vẫn ghi vào thẻ | Xem bốn dòng Wi-Fi trong `may-ghi.txt`, xem trạm có đang chạy không |

Lúc chạy bình thường đèn tắt. Lỗi ở một giờ không làm máy dừng: giờ sau nó thử lại.

## 7. Nguồn điện: đo trước rồi hãy tin

> **Mục tiêu:** biết bao lâu phải thay pin.\
> **Điểm nhấn:** nhóm chưa đo, nên ở đây chỉ có cách tính, không có lời hứa.

Mỗi giờ máy thức chừng sáu phút, ngủ năm mươi bốn phút. Cắm một đồng hồ đo USB, đọc dòng điện lúc ghi và lúc ngủ, rồi tính:

> dòng trung bình = 0,1 × lúc thức + 0,9 × lúc ngủ

**Ví dụ cách tính, không phải số đo:** lúc thức 60 mA, lúc ngủ 10 mA thì trung bình 15 mA. Pin dự phòng 10.000 mAh đưa ra cổng USB được chừng 6.000 mAh, vậy là 400 giờ, khoảng 17 ngày. Con số lúc ngủ quyết định gần hết: bo phổ thông có đèn nguồn và mạch USB vẫn ăn điện khi máy ngủ. Nhiều pin dự phòng còn tự tắt khi thấy máy ăn quá ít điện; chọn loại có chế độ dòng nhỏ.

**Đừng để pin phơi nắng.** Pin lithium, loại nằm trong pin dự phòng, làm việc tốt ở chừng 20 đến 45 °C; quá 80 °C thì có thể tự cháy ([Yang và cộng sự 2026](https://doi.org/10.3390/nano16161030), theo PubMed). Hộp kín phơi nắng trưa hè nóng tới đâu thì nhóm chưa đo, nên treo hộp ở vách khuất nắng. Thấy pin phồng, nóng lạ thường hay có mùi hắc thì bỏ, đừng sạc lại.

## 8. Đã thử gì, chưa thử gì

> **Mục tiêu:** biết tin được tới đâu trước khi bỏ tiền.\
> **Điểm nhấn:** phần mềm đã thử kỹ trên máy giả lập. Phần cứng, dây và pin thì chưa.

| Đã thử, trong máy giả lập | Kết quả |
| --- | --- |
| Bảy ngày liền, đồng hồ của bo chạy sai 3% mỗi khi ngủ | Đủ 168 bản ghi, giờ nào cũng có |
| Phát một bản ghi thật vào micro giả, so từng mẫu với tệp trên thẻ | Không lệch mẫu nào |
| Đưa thẻ cho trang và trạm | Nhận đúng tổ, khu, giờ, độ dài |
| Quên thẻ, thẻ đầy, thẻ ghi chậm, micro tuột dây, rút điện giữa chừng, đồng hồ hết pin | Máy nói đúng lỗi, giờ sau ghi tiếp, không để lại tệp dở dang mang tên bản ghi |
| Gửi qua mạng thật tới trạm thật, mô hình thật nghe | Tiếng ong mất chúa đi từ micro giả tới tin nhắn: “Tổ 1, khu Đồi: ong chúa có vấn đề”. Rớt mạng mười lăm giờ thì gửi bù đủ, không trùng bản nào |
| Chạy bằng chính MicroPython, bản cho máy tính | Như trên. GitHub thử lại mỗi lần có bản mới |

| Chưa thử | Vì sao đáng lo |
| --- | --- |
| Bo, micro và thẻ thật | Nhiễu điện, thẻ rởm, mối hàn hỏng thì máy giả lập không có |
| Dây micro dài từ khung cầu ra ngoài vách | Micro này gửi tín hiệu số, một triệu nhịp mỗi giây; dây dài dễ nhiễu. Giữ dây càng ngắn càng tốt |
| Pin được bao lâu, hộp có chịu mưa không | Xem mục 7. Bật Wi-Fi mỗi giờ thì tốn thêm |
| Mô hình có đúng với máy này không | Cùng loại bo và micro, nhưng gặp chiếc máy chưa từng nghe thì mô hình đã kém chắc hơn ([câu 3](phan_bien.md#3-chỉ-có-bốn-tổ-thì-kết-luận-được-gì)). Vì vậy phải ghi tiếng lúc khỏe bằng chính chiếc máy này |

*Tự kiểm:* `python scripts/thu_tron_duong.py` chạy trọn đường từ micro tới tin nhắn trên máy của bạn; `python -m pytest tests/test_may_ghi.py`; máy giả lập ở [`may_ghi/gia_lap.py`](../may_ghi/gia_lap.py). Ráp được một chiếc thật, xin mở một [issue](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/issues) kèm tệp `nhat-ky.txt`: đó là thứ nhóm cần nhất.
