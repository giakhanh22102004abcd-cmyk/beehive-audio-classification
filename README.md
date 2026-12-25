[![Nghe Tổ · Phân loại âm thanh tổ ong · Đặng Gia Khánh](docs/images/portfolio-cover.jpg)](https://giakhanh22102004abcd-cmyk.github.io/#du-an-hive)

# Nghe Tổ · Phân loại âm thanh tổ ong

[Portfolio](https://giakhanh22102004abcd-cmyk.github.io/) · [Dự án trên website](https://giakhanh22102004abcd-cmyk.github.io/#du-an-hive) · [Nhật ký dự án](https://app.notion.com/p/Ph-n-lo-i-m-thanh-t-ong-71f9a2d45069831b8726812e0b46d84c) · [CV PDF](https://giakhanh22102004abcd-cmyk.github.io/assets/Dang-Gia-Khanh-CV.pdf)

**Tổ ong nào cần người nuôi kiểm tra trước?** Nghe Tổ so tiếng ong trong 24 giờ gần nhất với lúc chính tổ đó còn ổn. Tiếng ong đổi kéo dài thì sổ nhắc mở tổ, vì đó có thể là dấu hiệu ong chúa có vấn đề.

| Nhìn nhanh | |
| --- | --- |
| **Mục tiêu** | Giúp người nuôi mở đúng tổ cần mở, thay vì mở lần lượt mọi tổ. |
| **Điểm nhấn** | Trên tổ chưa từng nghe, máy xếp đúng **81** trên 100 lần so. Ở đợt thay chúa khác và ở trại khác, kết quả **chưa phân biệt được với đoán mò**. |
| **Dùng thử** | [Trang web](#dùng-thử-trên-máy-của-bạn) phân tích bản ghi ngay trong trình duyệt, không gửi âm thanh đi đâu. |
| **Tự kiểm chứng** | [Một lệnh, 5 giây](#tự-kiểm-chứng), không cần cài gì: tính lại mọi con số chính từ điểm từng giờ. |
| **Không dùng để** | Kết luận tổ đang khỏe, hoặc thay việc mở tổ kiểm tra. |

**Đặng Gia Khánh** · Trưởng nhóm · Đồ án DPL302, Đại học FPT Đà Nẵng · Phiên bản 2.0.0

## Kết quả: tin được tới đâu

> **Mục tiêu:** biết máy còn đúng bao nhiêu khi gặp thứ nó chưa từng nghe.\
> **Điểm nhấn:** có tín hiệu trên tổ lạ và máy ghi lạ; chưa đủ bằng chứng ở đợt lạ và trại lạ.

![Bốn phép thử và khoảng ước lượng: tổ lạ 0,81; loại máy ghi lạ 0,69; đợt thay chúa lạ 0,59; trại mới 0,56](reports/figures/results.png)

| Thứ chưa từng nghe | AUROC | Khoảng 95% | Đọc là |
| --- | ---: | ---: | --- |
| Tổ ong | **0,81** | 0,70–0,91 | Nhận ra được |
| Loại máy ghi | 0,69 | 0,56–0,82 | Nhận ra được, yếu hơn |
| Đợt thay chúa | **0,59** | 0,45–0,73 | Chưa phân biệt được với đoán mò |
| Trại ở Montréal, Canada | **0,56** | 0,45–0,73 | Chưa phân biệt được với đoán mò |

**AUROC** cho biết khi so một giờ tổ có vấn đề với một giờ yên ổn, máy xếp đúng bao nhiêu lần: 0,50 là đoán mò, 1,00 là đúng hết. Khoảng 95% lấy mẫu lại theo ngày, giữ nguyên tổ và máy ghi, nên độ bất định thật còn rộng hơn.

**Dữ liệu.** Ba dòng đầu đo trên 4 tổ ở California, 118 giờ âm thanh, 1.222 bản ghi theo giờ trong **2 đợt lấy ong chúa**; 1.184 giờ được chấm, 417 giờ có vấn đề. Dòng cuối đem nguyên mô hình phát hành sang 3 tổ ở Montréal, 1.315 bản ghi được chấm.

**Vì sao 0,81 mà cũng là 0,59?** Bốn tổ chỉ có hai ngày bắt chúa, mỗi ngày hai tổ. Khi giữ riêng một tổ, tổ bị bắt chúa cùng ngày vẫn nằm trong phần học. Khi giấu cả hai tổ cùng ngày, mô hình phải nhận ra vấn đề ở một thời điểm nó chưa từng thấy, và điểm giảm còn 0,59.

![Ba tổ ở trại mới: tổ 3690 xếp đúng, tổ 3693 và tổ 6 xếp ngược chiều](reports/figures/new_farm.png)

Ở trại mới, tổ 3690 xếp đúng gần hết nhưng tổ 3693 và tổ 6 xếp ngược chiều. Luật đọc kết quả được đẩy lên GitHub trước khi chấm, và theo luật đó phép đo này chưa cho biết sản phẩm có dùng được ở trại khác hay không.

**Có mô hình nào điểm cao hơn không?** Có, trên bốn tổ: 0,84 so với 0,81. Đem ra trại mới, nó chỉ còn **0,47**. Vì vậy nhóm không chọn thêm mô hình trên bốn tổ này mà chờ thêm sự kiện mất chúa mới. Chi tiết: [câu 12 trong phần phản biện](docs/phan_bien.md#12-trong-bảng-có-mô-hình-điểm-cao-hơn-sao-không-dùng).

## Cách hoạt động: ba bước

> **Mục tiêu:** hiểu vì sao sổ nhắc hoặc không nhắc.\
> **Điểm nhấn:** so tổ với chính nó rồi gộp cả ngày đưa AUROC trên tổ lạ từ 0,60 lên 0,81.

1. **Nghe.** Mỗi phút âm thanh thành 522 con số mô tả tiếng ong *dao động* ra sao. Hồi quy logistic và rừng ngẫu nhiên cùng chấm khả năng tổ có vấn đề.
2. **So với mốc của chính tổ.** Mốc là 12 giờ ghi đầu tiên, khi người nuôi biết tổ còn ổn. Trừ mốc để bỏ phần khác nhau giữa các tổ và máy ghi. (Tổ S5 mất chúa sớm nên chỉ có 2 giờ làm mốc.)
3. **Gộp 24 giờ gần nhất.** Tiếng ong đổi theo ngày đêm, nên kết luận dựa trên trung bình cả ngày, không dựa trên một bản ghi.

![Điểm từng giờ 0,60; trừ mốc 0,66; trừ mốc và gộp 24 giờ 0,81 trên tổ lạ](reports/figures/own_mark.png)

![Nhật ký từng giờ của bốn tổ: điểm ngày, hai vạch và ghi chép của người nuôi](reports/figures/timeline.png)

## Hai mức nhắc: bắt được bao nhiêu, nhầm bao nhiêu

> **Mục tiêu:** chọn giữa bắt được nhiều hơn và bị làm phiền ít hơn.\
> **Điểm nhấn:** mức theo dõi bắt 65% số giờ có vấn đề, đổi lại nhắc nhầm 19% số giờ yên ổn.

| Tổ | Theo dõi: bắt được | nhắc nhầm | nhắc sau | Báo động: bắt được | nhắc nhầm |
| --- | ---: | ---: | ---: | ---: | ---: |
| S1 | 38% | 7% | 48 giờ | 0% | 0% |
| S3 | 71% | 46% | 18 giờ | 23% | 0% |
| S4 | 96% | 27% | 4 giờ | 95% | 24% |
| S5 | 60% | 16% | không đo được | 50% | 12% |
| **Cả bốn tổ** | **65%** | **19%** | | **38%** | **11%** |

*Bắt được* tính trên số giờ có vấn đề, *nhắc nhầm* tính trên số giờ yên ổn, *nhắc sau* tính từ lúc bắt chúa. Vạch của mỗi tổ đặt từ ba tổ còn lại. S5 đã mất chúa khi bắt đầu chấm nên không có độ trễ để đo. S1 và S3 đã ở mức theo dõi trong 21% và 46% số giờ *trước* khi mất chúa, nên lời nhắc sau đó chưa chắc là do mất chúa.

## Dùng thử trên máy của bạn

> **Mục tiêu:** tự nghe, tự xem, tự đưa bản ghi vào.\
> **Điểm nhấn:** chỉ cần Python 3.8 trở lên, không cài thư viện nào.

```bash
git clone https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification.git
cd beehive-audio-classification
python -m http.server 8000 --bind 127.0.0.1 --directory web/static
```

Mở [127.0.0.1:8000](http://127.0.0.1:8000/). Trang có sẵn sổ mẫu của bốn tổ thật và 29 bản ghi để nghe. Bạn cũng có thể thêm bản ghi của mình (WAV, FLAC, OGG, MP3, M4A): mô hình chạy ngay trong trình duyệt và cho cùng kết luận với bản Python.

![Sổ tổ trên trang web: kết luận trong ngày, điểm từng giờ và thanh trượt thời gian](assets/screenshots/so-to.jpg)

<details>
<summary>Xem thêm: một bản ghi mẫu, nhật ký từng giờ, trang kết quả</summary>

![Một bản ghi mẫu: điểm so với mốc, từng đoạn 5 giây, phổ âm và ghi chú cảm biến](assets/screenshots/ban-ghi.jpg)

![Nhật ký từng giờ của tổ S4 cạnh ghi chép của người nuôi](assets/screenshots/nhat-ky.jpg)

![Bốn phép thử trên trang kết quả](assets/screenshots/ket-qua.jpg)

</details>

Cần API hoặc muốn mỗi lần phân tích để lại mã truy vết thì chạy kèm máy chủ (Python 3.11):

```bash
pip install -r requirements.txt
python web/server.py
```

[Tài liệu vận hành](docs/quan_ly_van_hanh.md) nói rõ từng giao diện, giới hạn đầu vào, nhật ký và cách gỡ lỗi.

## Tự kiểm chứng

> **Mục tiêu:** không phải tin lời ai, kể cả lời nhóm.\
> **Điểm nhấn:** huấn luyện lại trên một máy khác cho ra đúng từng con số đã công bố.

| Muốn kiểm | Lệnh | Cần gì | Thời gian |
| --- | --- | --- | --- |
| Các con số trên trang này | `python scripts/check_report.py` | Chỉ Python 3.8 trở lên | khoảng 5 giây |
| Huấn luyện lại ba phép thử đầu | `python scripts/check_training.py` | `requirements.txt` | khoảng 3 phút |
| Trình duyệt và Python cho cùng kết quả, bảng khớp tài liệu | `python -m pytest` | `requirements.txt`, Node | khoảng 1 phút |
| Toàn bộ, từ âm thanh gốc | [các bước 01 đến 09](docs/quan_ly_van_hanh.md#6-chạy-lại-từ-đầu) | 23 GB âm thanh, GPU nếu chạy cả mạng sâu | nhiều giờ |

Có câu hỏi khó? [20 câu phản biện](docs/phan_bien.md) đã được trả lời sẵn: rò rỉ dữ liệu, cỡ mẫu, chọn mô hình, so với bài báo. Mỗi câu có số và cách tự kiểm.

## Giới hạn

> **Mục tiêu:** dùng đúng chỗ.\
> **Điểm nhấn:** máy không nhắc chưa có nghĩa là tổ khỏe.

- **Ít sự kiện.** Hai đợt bắt chúa ở một nơi, hai lần mất chúa ở một trại khác. Nhóm sẽ không thay mô hình cho tới khi có thêm ít nhất 5 lần mất chúa mới, có ghi ngày.
- **Bỏ sót.** Mức theo dõi bỏ sót 35% số giờ có vấn đề, mức báo động bỏ sót 62%.
- **Không gọi được tên.** Máy chưa tách được mất chúa với chúa mới chưa được đàn nhận, nên chỉ nhắc chung.
- **Không dựa vào một bản ghi.** Một phút ghi lẻ, có mốc, chỉ đạt AUROC 0,64.
- **Cần ghi đều.** Từ 24 xuống 4 bản ghi mỗi ngày, AUROC giảm từ 0,81 xuống 0,66.
- **Nhận ra "không có tiếng ong" còn thô.** Bước này chỉ loại được khoảng 19% số đoạn không có ong.

<details>
<summary>Hình cho từng giới hạn</summary>

![Ghi thưa thì điểm theo ngày yếu đi](reports/figures/per_day.png)

![Ba trạng thái còn bị nhầm với nhau](reports/figures/confusion.png)

![Học thêm tổ chỉ giúp rõ khi tổ mới giống tổ đem chấm](reports/figures/hives_needed.png)

![Cách chia dữ liệu quyết định điểm số](reports/figures/ladder.png)

![Cảm biến học thuộc lịch nên không được đưa vào mô hình](reports/figures/environment.png)

</details>

## Năng lực thể hiện qua dự án

> **Mục tiêu:** cho thấy kết quả này được làm ra như thế nào.\
> **Điểm nhấn:** mỗi năng lực đi kèm một bằng chứng mở ra xem được.

| Năng lực | Thể hiện ở đâu |
| --- | --- |
| **Giao tiếp dữ liệu** | Điểm số thành ba mức Ổn, Theo dõi, Báo động, mỗi mức kèm việc cần làm: [trang web](web/page/index.template.html) |
| **Phối hợp nhóm** | Một sổ chung, mỗi ngày ghi đã thử gì, đo được gì, đổi gì: [sổ cải tiến](NHAT_KY_CAI_TIEN.md) |
| **Tư duy phản biện** | Tự hỏi khó chính kết quả của mình, nêu cả chỗ chưa trả lời được: [hỏi và đáp phản biện](docs/phan_bien.md) |
| **Quản lý quy trình** | Luật nhận hay bỏ viết trước khi chạy, 46 quy tắc rút từ lần làm sai: [bộ quy tắc](reports/chung_cat/quy_tac.md) |
| **Trình bày sản phẩm** | Trang chạy trọn trong trình duyệt, người không chuyên dùng được ngay: [dùng thử](#dùng-thử-trên-máy-của-bạn) |

## Tài liệu

> **Mục tiêu:** mỗi câu hỏi có đúng một trang trả lời.\
> **Điểm nhấn:** nếu bạn có chuyên môn, mở *Hỏi và đáp phản biện* trước.

| Muốn biết | Mở |
| --- | --- |
| 20 câu hỏi khó và câu trả lời có số | [Hỏi và đáp phản biện](docs/phan_bien.md) |
| Mô hình học gì, dùng khi nào, không dùng khi nào | [Thẻ mô hình](models/nghe_to/README.md) |
| 41 lần thử, kể cả lần thua | [Nhật ký huấn luyện](reports/nhat_ky_huan_luyen.md) |
| So với các bài đã công bố, đúng đơn vị chấm | [So với các kết quả đã công bố](reports/chung_cat/moc_cong_bo.md) |
| Từng bảng số và từng hình trả lời câu hỏi nào | [Mục lục báo cáo](reports/README.md) |
| Chạy, theo dõi, gỡ lỗi, chạy lại từ đầu | [Vận hành](docs/quan_ly_van_hanh.md) |
| Mỗi ngày đã đổi gì | [Sổ cải tiến](NHAT_KY_CAI_TIEN.md) |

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
