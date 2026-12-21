[![Nghe Tổ · Phân loại âm thanh tổ ong · Đặng Gia Khánh](docs/images/portfolio-cover.jpg)](https://giakhanh22102004abcd-cmyk.github.io/#du-an-hive)

# Nghe Tổ · Phân loại âm thanh tổ ong

[Portfolio](https://giakhanh22102004abcd-cmyk.github.io/) · [Dự án trên website](https://giakhanh22102004abcd-cmyk.github.io/#du-an-hive) · [Nhật ký dự án](https://app.notion.com/p/Ph-n-lo-i-m-thanh-t-ong-71f9a2d45069831b8726812e0b46d84c) · [CV PDF](https://giakhanh22102004abcd-cmyk.github.io/assets/Dang-Gia-Khanh-CV.pdf)

**Tổ ong nào cần người nuôi kiểm tra trước?** Nghe Tổ so sánh tiếng ong theo giờ với âm thanh khi chính tổ đó còn ổn định. Nếu tiếng ong thay đổi kéo dài, nhật ký sẽ đánh dấu thời điểm cần xem lại. Người nuôi có thể nghe bản ghi và kiểm tra tình trạng ong chúa tại tổ.

**Đặng Gia Khánh** · Trưởng nhóm · Đồ án DPL302, Đại học FPT Đà Nẵng · Phiên bản 2.0.0

## Kết quả và phạm vi

Nhóm dùng 118 giờ âm thanh từ **4 tổ trong 2 đợt lấy ong chúa**. Sau khi gộp điểm theo 24 giờ, AUROC đạt **0,81 khi giữ riêng từng tổ** và giảm còn **0,59 khi giữ riêng cả đợt**.

| Giữ riêng | AUROC | Khoảng ước lượng |
| --- | ---: | ---: |
| Từng tổ | **0,81** | 0,70–0,91 |
| Loại máy ghi | 0,69 | 0,56–0,82 |
| Đợt lấy chúa | **0,59** | 0,45–0,73 |

Trong 1.184 bản ghi theo giờ được chấm, 417 bản ghi thuộc giai đoạn mất chúa hoặc chúa mới chưa được đàn chấp nhận. AUROC đo khả năng xếp giờ có vấn đề cao hơn giờ ổn định. Nhóm ước lượng khoảng dao động bằng cách lấy mẫu lại theo ngày.

Khi giữ riêng từng tổ, tập huấn luyện vẫn có tổ cùng đợt và tổ cùng loại máy ghi. Khi giữ riêng cả hai tổ bị lấy chúa cùng ngày, khoảng ước lượng chứa mức ngẫu nhiên 0,50. **Cần thêm đợt ghi độc lập để đánh giá ở trại mới.**

## Cách kiểm chứng

Chạy `python scripts/summarize_auroc.py` từ thư mục gốc với Python 3.8 trở lên. [Chương trình](scripts/summarize_auroc.py) đọc báo cáo đã lưu và in JSON chuẩn cho ba cách chia dữ liệu, không cần tải âm thanh hay huấn luyện lại.

Một số độ trễ và tỉ lệ cảnh báo không xác định được ghi là `NaN` trong báo cáo gốc. Chương trình coi các giá trị đó là dữ liệu khuyết và chỉ xuất số mẫu, số giờ có vấn đề, AUROC và hai cận ước lượng. Kết quả làm tròn theo thứ tự tổ, máy ghi và đợt lấy chúa là **0,81 · 0,69 · 0,59**.

1. Trong [kết quả mô hình](reports/final.json), mở `protocols` và so sánh `own_mark_day.auroc` ở ba mục `hive`, `device` và `cohort`. Đối chiếu `n`, `n_alarm`, `ci_low` và `ci_high` cùng hàng.
2. Đọc [nhật ký huấn luyện](reports/nhat_ky_huan_luyen.md) để xem cách tạo mốc, chọn mô hình và chạy lại thí nghiệm. [Nhật ký cải tiến](NHAT_KY_CAI_TIEN.md) ghi cả những thay đổi nhóm đã loại bỏ.
3. So sánh với [các nghiên cứu cùng bài toán](reports/chung_cat/moc_cong_bo.md) theo đúng đơn vị chấm. Điểm của một bản ghi lẻ và điểm gộp cả ngày trả lời hai câu hỏi khác nhau.

![Bốn tổ ong qua từng giờ: điểm theo dõi, mức theo dõi và mức báo động](reports/figures/timeline.png)

## Từ bản ghi đến điểm theo dõi

Nhóm trích 522 đặc trưng mô tả biến động âm thanh, sau đó kết hợp hồi quy logistic và rừng ngẫu nhiên. Mỗi máy ghi có thể thu âm khác nhau. Để giảm ảnh hưởng này, hệ thống dùng **12 giờ đầu của mỗi tổ** làm mốc, trừ mốc khỏi điểm từng giờ rồi lấy trung bình trong 24 giờ gần nhất.

Khi giữ riêng từng tổ, mỗi bước xử lý làm thay đổi điểm như sau.

| Cách tính điểm | AUROC |
| --- | ---: |
| Từng giờ | 0,60 |
| Trừ mốc riêng | 0,66 |
| Trừ mốc và gộp 24 giờ | **0,81** |

![Chấm thẳng, trừ mốc của tổ, rồi lấy trung bình 24 giờ](reports/figures/own_mark.png)

S1 và S4 cùng mất chúa trong một buổi chiều. S3 và S5 cùng mất chúa vào một ngày khác. Khi chỉ giữ lại S4 để chấm, mô hình vẫn đã học từ S1. Kiểm định theo đợt loại cả hai tổ cùng lúc, giúp kiểm tra khả năng nhận ra dấu hiệu ở một thời điểm khác.

![Ảnh hưởng của cách chia dữ liệu lên điểm đánh giá](reports/figures/ladder.png)

<details>
<summary>Lựa chọn mô hình và kiểm tra cảm biến</summary>

Nhóm so sánh 24 cấu hình qua kiểm định lồng nhau. Khi tính cả bước chọn mô hình trên các tổ huấn luyện, AUROC ở tổ giữ riêng đạt 0,77. [Vòng thử bổ sung](reports/tables/ml_nested_round2.csv) có điểm tổng hợp cao hơn nhưng kết quả nhận ra giai đoạn mất chúa kém hơn. Nhóm giữ lại cấu hình ban đầu.

![Mỗi mô hình ở hai câu hỏi khó: mất chúa và hồi phục](reports/figures/models.png)

Nhiệt độ, độ ẩm, áp suất và thời tiết có thể thay đổi cùng ngày với trạng thái của tổ. Chia ngẫu nhiên các giờ ghi làm điểm đánh giá của cảm biến tăng mạnh. Khi giữ riêng từng tổ, lợi thế này mất đi. Ứng dụng hiển thị cảm biến bên cạnh nhật ký để người nuôi đối chiếu. Mô hình tính điểm bằng âm thanh.

![Âm thanh, cảm biến và ghép cả hai dưới từng cách chia](reports/figures/environment.png)

![Nhắc nhầm và bắt đúng theo giờ trong ngày, nhiệt độ, độ ẩm, gió và nhiệt độ trong tổ](reports/figures/weather.png)

</details>

## Hai mức cảnh báo

Nhóm đặt ngưỡng từ ba tổ rồi kiểm tra trên tổ còn lại. Mức *theo dõi* phát hiện **65%** số giờ có vấn đề và bỏ qua 81% số giờ ổn định. Mức *báo động* giảm số lần nhắc nhầm nhưng chỉ phát hiện **38%** số giờ có vấn đề.

| Tổ ong | Theo dõi | Báo động |
| --- | ---: | ---: |
| S1 | 38% | 0% |
| S3 | 71% | 23% |
| S4 | 96% | 95% |
| S5 | 60% | 50% |
| **Cả bốn tổ** | **65%** | **38%** |

Mỗi tỉ lệ cho biết trong số giờ tổ có vấn đề, bao nhiêu phần trăm được đánh dấu ở từng mức. Tỉ lệ chung tính trên số giờ của cả bốn tổ.

**Độ trễ theo dõi** là 3,9 giờ ở S4, 18 giờ ở S3 và 48 giờ ở S1. S5 đã mất chúa khi bắt đầu chấm nên không đo được độ trễ. Với S3, mức theo dõi đã bật trong 46% thời gian trước khi mất chúa. Khi giữ riêng cả đợt, S1 không có cảnh báo trong bốn ngày quan sát. Một bản ghi rời rạc hoặc một ngày không có cảnh báo đều chưa đủ để kết luận tổ khỏe.

<details>
<summary>Tần suất ghi, độ dài mốc và số tổ huấn luyện</summary>

![Thêm tổ để học: điểm trên tổ chưa nghe tăng, phần lớn nhờ tổ cùng loại máy ghi và tổ cùng đợt với tổ đem chấm](reports/figures/hives_needed.png)

![Ghi âm càng thưa, điểm theo ngày càng yếu](reports/figures/per_day.png)

![Độ dài mốc và số giờ lấy trung bình](reports/figures/mark_sweep.png)

</details>

## Sổ theo dõi trên web

**Xem 29 bản ghi mẫu mà không cần cài thư viện.** Chạy lệnh sau từ thư mục gốc với Python 3.8 trở lên, rồi mở [sổ theo dõi](http://127.0.0.1:8000/). Chọn một bản ghi để đối chiếu phổ âm với điểm từng đoạn năm giây.

```bash
python -m http.server 8000 --bind 127.0.0.1 --directory web/static
```

Bản tĩnh đọc kết quả tính sẵn. Để phân tích tệp mới, dừng máy chủ tĩnh, cài môi trường theo [requirements.txt](requirements.txt) rồi chạy `python web/server.py` trên cùng cổng.

![Trang chủ: sổ của tổ S4, điểm từng giờ và kết luận trong ngày](assets/screenshots/trang-chu.jpg)

Ở chế độ này, người nuôi có thể tải tệp lên, đánh dấu các bản ghi ổn định để tạo mốc và xem trạng thái theo ngày.

<details>
<summary>Xem một bản ghi và nhật ký của tổ S4</summary>

![Một bản ghi mẫu: điểm so với mốc, từng đoạn 5 giây, phổ âm và ghi chú cảm biến](assets/screenshots/ban-ghi.jpg)

![Nhật ký từng giờ của tổ S4: điểm ngày, hai vạch, giờ báo động, nhiệt độ và độ ẩm](assets/screenshots/nhat-ky.jpg)

</details>

Mỗi lượt phân tích có mã truy vết để xem lại phiên bản mô hình, thời lượng đầu vào, thời gian xử lý và kết quả. Xem [tài liệu vận hành](docs/quan_ly_van_hanh.md) để tra cứu nhật ký và cách gỡ lỗi.

## Năng lực thể hiện qua dự án

Giao diện mới tóm tắt quy trình theo một dòng: **Thu âm → tạo mốc riêng → tính điểm 24 giờ → theo dõi hoặc báo động**.

- **Giao tiếp dữ liệu:** biến chỉ số âm thanh thành hành động dễ hiểu.
- **Phối hợp nhóm:** chia sẻ dữ liệu, kiểm chứng và phản hồi theo cùng một quy trình.
- **Tư duy phản biện:** đọc sai số theo từng tổ, thiết bị và đợt ghi.
- **Quản lý quy trình:** theo dõi từ bản ghi, mốc chuẩn đến cảnh báo.
- **Trình bày sản phẩm:** giải thích kết quả cho người nuôi ong không chuyên kỹ thuật.

Phần này mô tả năng lực của người làm dự án; kết quả AI vẫn chỉ là tín hiệu tham khảo và phải được đối chiếu với kiểm tra thực tế trong tổ.

## Nguồn dữ liệu và giấy phép

Mã nguồn, mô hình và tài liệu dùng [giấy phép MIT](LICENSE). Điều kiện sử dụng dữ liệu tùy từng nguồn.

| Bộ dữ liệu | Giấy phép |
| --- | --- |
| Smart Bee Colony Monitor | CC0 1.0 |
| [NU-Hive](https://doi.org/10.5281/zenodo.1321278) | CC BY 4.0 |
| Bulić 2026 | Chưa công bố |
| Bee Together | Chưa xác minh |

- **Smart Bee Colony Monitor** của Anna Yang trên Kaggle (`annajyang/beehive-sounds`) cung cấp dữ liệu huấn luyện, kiểm thử và bản ghi mẫu trên web.
- **NU-Hive** của Nolasco và Benetos trên Zenodo chỉ dùng để nhận biết có tiếng ong hay không.
- **Bulić 2026** gồm ba tổ dùng máy ESP32, chỉ dùng để đối chiếu. **Bee Together** trên Kaggle (`augustin23/beetogether`) gồm các đoạn NU-Hive và TBON, chỉ dùng trong thử nghiệm. Cả hai bộ này đều nằm ngoài kho và mô hình phát hành.

Xem [thông tin ghi công và phạm vi sử dụng từng bộ dữ liệu](NOTICE.md).

[README trước khi biên tập](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/blob/4711ecf91bba69c08fac63520215ba71c43f4db8/README.md)

---

[Đặng Gia Khánh](https://giakhanh22102004abcd-cmyk.github.io/) · [Liên hệ](https://giakhanh22102004abcd-cmyk.github.io/#lien-he) · [GitHub](https://github.com/giakhanh22102004abcd-cmyk)
