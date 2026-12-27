# Nhật ký từng vòng, từ vòng 7

> **Mục tiêu:** lưu đủ chi tiết để làm lại từng vòng: luật đặt trước, số đo, bài học.\
> **Điểm nhấn:** 32 vòng, chưa vòng nào cho lý do để thay mô hình phát hành. Vòng 10 tới gần nhất; vòng 15, 17 và 18 đem mô hình ra một trại khác; vòng 19 đến 25 đo cách ghi âm và cách dùng; vòng 26 đo chính cái nhãn; vòng 27 đến 29 hỏi một con số đơn giản có đủ không; vòng 30 hỏi đàn bỏ đi thì có biết không; vòng 31 hỏi ong nội thì đèn còn đúng không; vòng 32 hỏi một máy ghi chia cho mấy tổ; vòng 33 hỏi ong trét keo bịt micro thì sao; vòng 34 hỏi tiếng ồn do người làm ra; vòng 35 hỏi tiếng lúc khỏe chịu được mấy giờ ồn; vòng 36 hỏi lấy mốc lúc khác thì 0,81 còn bao nhiêu; vòng 37 hỏi có nói được đèn nào chắc không; vòng 38 hỏi đổi micro thì có phải ghi lại tiếng khỏe không.

Mới nhất ở trên. Bản tóm tắt một dòng cho mỗi lần thử: [nhật ký huấn luyện](../nhat_ky_huan_luyen.md#bảng-tổng). Cách người khác làm: [ghi chú tài liệu](tai_lieu.md). Việc không được làm: [bộ quy tắc](quy_tac.md). Mọi bảng số nằm ở `reports/tables/`.

*Trong các mục trước chiều 26/12/2026, "loại máy ghi" là hai chiếc máy cùng một thiết kế ([câu 10 phần phản biện](../../docs/phan_bien.md#10-có-khi-nào-mô-hình-học-chiếc-micro)).*

## Vòng 38 (lần 62), 27/12/2026: đổi micro thì có phải ghi lại tiếng khỏe không

> **Mục tiêu:** đo một lời khuyên đang có trong hướng dẫn mà chưa ai đo, và nói được với người mua nên lấy micro nào.\
> **Điểm nhấn:** **thay cùng loại thì không phải làm gì, đổi loại thì phải ghi lại.** Đèn ra màu khác ở **7 trong 100 giờ** khi thay chiếc cùng loại, 14 đến 23 khi đổi loại (luật cho phép 10).

Tệp: `scripts/experiments/round38_another_microphone.py`, luật ở đầu tệp, lên GitHub trong commit [`3050c9a`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/3050c9a) lúc 19:57, trước khi có con số nào. Bảng: `round38_another_microphone.csv`, `round38_verdict.csv`; điểm từng bản ghi: `round38_another_microphone_scores.csv`.

**Vì sao có vòng này.** Hướng dẫn bảo đổi micro là phải mở tổ và ghi lại tiếng khỏe từ đầu, mất nửa ngày một tổ, và câu 28 phần phản biện thú nhận lời đó chỉ là suy ra. Trang thì viết về micro loại khác đúng một câu: chưa đo.

**Cách đo.** Phút đầu của 1.222 bản ghi được coi như tiếng thật trong tổ, cho đi qua một bộ lọc thay cho micro, rồi cộng tiếng xì trắng của chính micro, nhỏ hơn tiếng ong 40 dB. Công thức đang phát hành, học ở ba tổ kia, nghe từng bản. So với đèn của cùng giờ đó khi nghe bằng micro cũ, trên 1.123 giờ.

| Micro | Thay sau khi lấy mốc | Dùng từ đầu | AUROC, dùng từ đầu |
| --- | ---: | ---: | ---: |
| Cùng loại, chiếc 1, 2, 3, 4, 5 | 5,7; 12,8; 8,2; 2,2; 7,2% | 4,2; 2,6; 5,6; 3,4; 2,6% | 0,69 đến 0,72 |
| Mất tiếng dưới 100 Hz | 16,0% | 14,6% | 0,742 |
| Mất tiếng dưới 200 Hz | 18,0% | 17,8% | 0,755 |
| Mất tiếng dưới 300 Hz | 22,3% | 20,2% | 0,757 |
| Chỉ thu giọng nói, 300 đến 3.400 Hz | 20,0% | 17,6% | 0,770 |
| Tiếng cao to hơn, 2 dB mỗi quãng tám từ 500 Hz | 14,0% | 3,3% | 0,728 |
| Tiếng cao nhỏ hơn, 2 dB mỗi quãng tám từ 500 Hz | 22,6% | 7,9% | 0,663 |
| Trội 8 dB ở 2.500 Hz | 16,6% | 5,2% | 0,735 |
| Tiếng xì chỉ nhỏ hơn tiếng ong 25 dB | 17,4% | 10,8% | 0,672 |

**Quyết định theo luật.** L2: chiếc ở giữa trong năm chiếc cùng loại là 7,2%, trong mức 10%, nên thay micro cùng loại ở đúng chỗ cũ thì giữ mốc. L3: đổi loại, nặng nhất 22,6%, nên lời dặn ghi lại vẫn còn, nay có số. L4: micro bắt đầu từ 100, 200 hay 300 Hz đều vượt mức dù dùng từ đầu, nên khuyên người mua lấy INMP441; loại chỉ thu giọng nói và loại xì to cũng không dùng được, ba loại còn lại thì được. L5: phút để nguyên cho AUROC 0,700, đúng bằng vòng 25, nên lần chạy được tính. L6: mô hình và hai vạch giữ nguyên. Thêm quy tắc 62.

**Nhìn thêm sau khi có kết quả, không quyết định gì.** Bỏ phần trầm thì xếp hạng đúng hơn: 0,74 đến 0,77, còn micro cũ 0,70, tuy màu đèn khác đi ở 15 đến 20 trong 100 giờ. Bốn tổ này đã xem quá nhiều lần, nên chỉ ghi lại để viết thành luật cho lần có tổ mới. Riêng việc cộng thêm tiếng xì bình thường của micro cũng đổi màu đèn ở 3,9% số giờ: chừng 3 đến 5 giờ trong 100 là mức đèn vốn tự nhảy.

**Lần chạy đầu bị bỏ.** Lần bấm chạy lúc 19:57 dừng ngay vì tệp âm thanh trên máy này rỗng, chưa tô màu bản ghi nào. Nối lại âm thanh rồi chạy trọn một lần từ 20:06, không đổi thiết lập nào.

## Vòng 37 (lần 61), 27/12/2026: có nói được đèn nào chắc, đèn nào không

> **Mục tiêu:** trong bảy tổ đỏ, chỉ ra tổ nào ghi tiếng khỏe lúc khác thì vẫn đỏ, để mở trước.\
> **Điểm nhấn:** **không nói được.** Trong những giờ được gọi là chắc, mốc khác vẫn đổi màu **15 trong 100** (luật cho phép 10), và đèn đỏ *chắc* còn đúng ít hơn đèn đỏ còn lại. Không đưa vào sản phẩm.

Tệp: `scripts/experiments/round37_firm_lamps.py`, luật ở đầu tệp, lên GitHub trong commit [`bee1117`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/bee1117) lúc 16:10, trước khi có con số nào. Bảng: `round37_firm_lamps.csv`, `round37_right.csv`, `round37_verdict.csv`.

**Vì sao có vòng này.** Vòng 36 cho biết hai mốc của cùng một tổ cãi nhau ở 36 trong 100 giờ. Nếu biết trước giờ nào hay cãi nhau thì trang nói thẳng cho người nuôi được.

**Cách đo.** Sổ giữ điểm của mười hai bản khỏe, nên tính được sai số chuẩn của mốc. Một đèn gọi là *chắc* khi điểm ngày cách mọi vạch có thể làm nó đổi màu hơn hai lần sai số ấy. Con số hai lần định trước, không chỉnh lại. Tổ, cặp mốc và giờ chấm giống vòng 36.

| | Được gọi là chắc | Mốc khác đổi màu, trong số giờ chắc | trong số giờ còn lại |
| --- | ---: | ---: | ---: |
| S1 | 30,8% | 24,9% | 56,3% |
| S3 | 31,4% | 39,2% | 60,4% |
| S4 | 33,6% | 0,0% | 28,7% |
| Cả ba tổ | 32,1% | **15,4%** | 45,1% |

**Quyết định theo luật.** U1 không đạt: 15,4%, luật cho phép 10%. U2 đạt: 32,1%, luật đòi 30%. U3 không đạt: với mốc đã công bố, đèn đỏ chắc đúng 4 trong 11 giờ, đèn đỏ còn lại đúng 64,4% của 188 giờ. Vậy không đổi gì trong sản phẩm. U4: mọi giờ gộp lại vẫn là 35,5% của vòng 36, nên lần chạy được tính. Thêm quy tắc 61.

**Nhìn thêm sau khi có kết quả, không quyết định gì.** Đèn *xanh chắc* thì khác: trong 235 giờ chỉ 4 giờ có vấn đề (1,7%), còn 469 giờ xanh không chắc có 23,2%. Nếu đúng vậy ở tổ mới thì đây là thứ đáng giá: biết tổ nào chưa cần mở. Nhưng nhìn thấy sau khi chạy, trên bốn tổ đã xem quá nhiều lần, nên chỉ ghi lại để viết thành luật cho lần có tổ mới.

## Vòng 36 (lần 60), 27/12/2026: lấy tiếng khỏe vào lúc khác thì 0,81 còn bao nhiêu

> **Mục tiêu:** biết con số đã công bố và màu đèn dựa bao nhiêu vào đúng mười hai giờ đầu, và ba bản tiếng khỏe đã đủ tin chưa.\
> **Điểm nhấn:** **đây là chỗ yếu nhất của cả cách làm.** Lấy mười hai giờ khỏe khác thì AUROC ở giữa là **0,76** thay vì 0,81; hai mốc của cùng một tổ cho đèn khác màu ở **36 trong 100 giờ**, với ba bản thì 48.

Tệp: `scripts/experiments/round36_other_healthy_hours.py`, luật ở đầu tệp, lên GitHub trong commit [`be839bc`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/be839bc) lúc 15:43, trước khi có con số nào. Bảng: `round36_other_healthy_hours.csv`, `round36_by_hive.csv`, `round36_verdict.csv`.

**Vì sao có vòng này.** Vòng 35 thấy bớt một giờ mốc sạch cũng đổi màu đèn ở 9 trong 100 giờ. Vậy 0,81 có phải nhờ mười hai giờ đầu tình cờ đẹp không? Và trang, trạm, hướng dẫn cho bắt đầu từ ba bản mà chưa ai đo.

**Đếm trước (quy tắc 59).** Bản ghi khỏe trước khi bắt chúa: S1 78, S3 66, S4 29, S5 2. S5 không có gì để chọn, luôn giữ hai bản ấy.

**Cách đo.** Điểm đã công bố của các mô hình chưa nghe tổ đem chấm. Mốc là K bản khỏe liền nhau bất kỳ, trừ khỏi trung bình 24 giờ; các bản làm mốc không được chấm. AUROC tính trên mọi cách chọn cho S1, S3, S4 cùng lúc (66.330 cách với mười hai bản). Màu đèn so giữa hai mốc không chung bản nào, trên các giờ sau quãng khỏe.

| Số bản làm mốc | Lấy từ giờ đầu | Ở giữa | 90% số cách | Hai mốc, đèn khác màu |
| --- | ---: | ---: | ---: | ---: |
| 3 | 0,838 | 0,721 | 0,552–0,841 | 47,8% |
| 6 | 0,774 | 0,755 | 0,599–0,838 | 39,6% |
| 12 | 0,811 | 0,764 | 0,644–0,835 | 35,5% |
| 24 (màu đèn: chỉ S1 và S3) | 0,747 | 0,752 | 0,694–0,824 | 46,1% |

**Quyết định theo luật.** T1: 0,811 nằm trong khoảng 90% và con số giữa không dưới 0,75, nên luật không buộc phải đưa vào phần giới hạn; nhóm vẫn đưa vào, vì con số 36 trong 100 giờ là điều người nuôi phải biết. Từ nay 0,81 kể kèm con số giữa và khoảng của nó. T2: ba bản hơn mười hai bản 12,3 điểm (vạch 5), nên trang, trạm và hướng dẫn đòi đủ mười hai bản, dưới sáu bản thì nói thẳng là đèn chưa chắc. T3: không đổi mô hình, hai vạch hay mười hai giờ. T4: mười hai giờ đầu cho lại 0,8109, nên lần chạy được tính. Thêm quy tắc 60.

**Nhìn thêm sau khi có kết quả, không quyết định gì.** Điểm của từng giờ khỏe lên xuống 0,29 (S1), 0,32 (S3), 0,47 (S4), trong khi vạch vàng chỉ cách mốc 0,12. Ở S3, ban ngày cao hơn ban đêm 0,35; hai tổ kia thì không. Với hai mươi bốn bản, S3 chỉ còn khác màu 7,3% số giờ, S1 vẫn 57,6%. Muốn biết mốc cả ngày đêm có hơn không thì phải có tổ mới.

## Vòng 35 (lần 59), 27/12/2026: tiếng lúc khỏe chịu được mấy giờ ồn

> **Mục tiêu:** trả lời người nuôi lỡ có một hai giờ ồn lúc ghi tiếng khỏe, và người làm thống kê hỏi sao không lấy trung vị.\
> **Điểm nhấn:** **không chịu được giờ nào.** Một giờ ồn trong mười hai giờ đã làm đèn sai tới 13 trong 100 giờ về sau. Trung vị không cứu được, lại đọc kém hơn hẳn: AUROC **0,58** thay vì 0,70.

Tệp: `scripts/experiments/round35_few_noisy_hours.py`, luật ở đầu tệp, lên GitHub trong commit [`ac4ffe8`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/ac4ffe8) lúc 15:32, trước khi có con số nào. Bảng: `round35_few_noisy_hours.csv`, `round35_by_hive.csv`, `round35_verdict.csv`.

**Vì sao có vòng này.** Vòng 34 làm ồn cả mười hai giờ mốc. Ngoài đời thường chỉ lỡ một hai giờ: máy bơm chạy buổi sáng, một trận mưa chiều. Hướng dẫn chưa nói lúc đó phải làm gì.

**Cách đo.** Đọc lại điểm đã lưu của vòng 22 và 34. Trong mười hai giờ mốc, một, hai, ba, bốn hay sáu giờ liền nhau đổi thành chính giờ đó có tiếng ồn to ngang tiếng ong. Thử đủ mọi chỗ đặt rồi lấy trung bình; mọi giờ sau mốc đều sạch. Đèn sai là đèn khác màu so với lúc mốc sạch.

| Đèn đổi màu, phần trăm số giờ | Một giờ | Hai giờ | Ba giờ | Bốn giờ | Sáu giờ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Trung bình, máy nổ | 12,3% | 25,2% | 33,6% | 41,4% | 53,2% |
| Trung bình, xe chạy | 9,2% | 16,8% | 24,1% | 30,1% | 42,2% |
| Trung bình, người nói, loa | 10,8% | 19,7% | 24,2% | 27,0% | 35,2% |
| Trung bình, mưa to | 13,0% | 21,1% | 26,5% | 30,8% | 34,6% |
| Trung bình, gió lớn | 4,5% | 7,9% | 11,4% | 15,3% | 23,0% |
| Trung vị, máy nổ | 7,2% | 15,8% | 21,3% | 29,8% | 50,2% |
| Trung vị, xe chạy | 6,2% | 14,1% | 20,9% | 29,7% | 44,2% |
| Trung vị, người nói, loa | 9,1% | 18,7% | 28,2% | 35,1% | 42,4% |
| Trung vị, mưa to | 16,7% | 31,5% | 39,7% | 42,3% | 50,7% |
| Trung vị, gió lớn | 3,6% | 6,5% | 9,5% | 14,6% | 26,4% |

**Quyết định theo luật.** M1: số giờ ồn chịu được là không, với cả hai cách lấy mốc; hướng dẫn nói đúng như vậy. M2: trung vị không được để dành cho mô hình kế tiếp, vì trên bản sạch nó chỉ được 0,576 (trung bình 0,700). M3: sản phẩm không đổi cách lấy mốc. M4: bản sạch cho lại đúng 0,700 của vòng 25, nên lần chạy được tính. Thêm quy tắc 59.

**Luật viết sót một điều.** Luật nói mười hai giờ đầu của mỗi tổ, mà S5 chỉ có hai giờ trước khi mất chúa. Vì vậy ở hai giờ, mốc của S5 ồn trọn vẹn; từ ba giờ trở lên, S5 chỉ góp giờ chấm mà không góp giờ sai, nên các cột bên phải thấp hơn thật một chút. Lần chạy giữ nguyên. Tính riêng ba tổ có đủ mười hai giờ (`round35_by_hive.csv`): một giờ ồn làm sai 4,8% tới 13,9% số giờ, kết luận không đổi.

**Nhìn thêm sau khi có kết quả, không quyết định gì.** Bỏ bớt một trong mười hai giờ mốc, không có tiếng ồn nào, cũng làm 9,3% số giờ đổi màu; bỏ sáu giờ thì 17,8%. Cái mốc mười hai giờ tự nó đã lung lay. Đây là điều đầu tiên phải xem lại khi có dữ liệu của tổ mới.

## Vòng 34 (lần 58), 27/12/2026: máy nổ, đường xe, loa cạnh trại thì đèn có còn đúng

> **Mục tiêu:** biết tiếng ồn do người làm ra hại tới đâu, và phải đặt thùng xa bao nhiêu.\
> **Điểm nhấn:** **cả ba thứ tiếng đều làm đèn sai.** Nặng nhất không phải ngày ồn mà là *tiếng lúc khỏe ghi trong tiếng ồn*: máy nổ chạy đúng lúc đó thì về sau đèn sai ở **74 trong 100 giờ**, nặng nhất trong mười bốn thứ đã thử.

Tệp: `scripts/experiments/round34_noise_of_people.py`, luật ở đầu tệp, lên GitHub trong commit [`c12bae2`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/c12bae2) lúc 14:50, trước khi phủ tiếng nào lên bản ghi nào. Bảng: `round34_noise_of_people.csv`, `round34_noise_of_people_scores.csv`, `round34_verdict.csv`.

**Vì sao có vòng này.** Mưa, gió, keo ong đã thử. Trại ở ta còn có máy bơm, máy phát điện, đường xe máy, nhà có loa, mà hướng dẫn chưa có một chữ nào về chúng.

**Cách đo.** Ba tiếng do máy tính dựng, đi qua vách thùng (tiếng cao trên 500 Hz bị chặn dần, 6 dB mỗi quãng tám), phủ lên phút đầu của 1.222 bản ghi SBCM ở ba mức: to bằng tiếng ong lúc chính tổ đó khỏe, nhỏ hơn 10 dB, nhỏ hơn 20 dB. Mức ồn đứng yên, không to nhỏ theo ong. Công thức phát hành học trên ba tổ kia, đọc như sản phẩm đọc.

| Đèn đổi màu, phần trăm số giờ | Máy nổ | Xe chạy | Người nói, loa |
| --- | ---: | ---: | ---: |
| N1: sáu giờ, to ngang tiếng ong | 21,3% | 27,0% | 21,9% |
| N2: sáu giờ, nhỏ hơn 10 dB | 9,6% | 14,1% | 16,7% |
| N2: sáu giờ, nhỏ hơn 20 dB | 2,4% | 2,3% | 4,1% |
| N3: suốt ngày đêm, cả lúc ghi tiếng khỏe | 29,2% | 55,9% | 39,6% |
| N3: ba giờ mỗi tối, cả lúc ghi tiếng khỏe | 10,3% | 18,6% | 15,0% |
| N4: chỉ lúc ghi tiếng khỏe | 73,8% | 66,2% | 60,0% |
| Đã yên 18 giờ, sau một đợt sáu giờ | 15,3% | 17,8% | 15,8% |

Phút giữ nguyên cho AUROC 0,700, đúng bằng vòng 25, nên lần chạy được tính (N5).

**Quyết định theo luật.** N1: cả ba đều làm đèn sai. N2: máy nổ dời ra xa gấp ba là đủ (vừa trong mức cho phép), đường xe và loa phải xa gấp mười. N3: chỗ ồn suốt ngày đêm thì đừng đặt máy ghi, vì ghi tiếng khỏe trong đúng tiếng ồn ấy cũng không cứu được. N4: lúc ghi tiếng khỏe phải tắt máy nổ, tắt loa. N6: không đi tìm dấu hiệu tự nhận. Mô hình và hai vạch giữ nguyên. Thêm quy tắc 58.

**Nhìn thêm sau khi có kết quả, không quyết định gì.** Khi ồn suốt ngày đêm và to ngang tiếng ong, máy nổ không làm hỏng việc xếp giờ xấu trên giờ yên (AUROC 0,76), còn đường xe thì hỏng hẳn (0,50, bằng đoán mò). Tiếng máy nổ đều đều; tiếng xe lúc có lúc không, mà mô hình lại nghe chính độ đều của tiếng.

**Chưa biết.** Chưa có bản ghi thật nào của một thùng có máy nổ chạy bên cạnh. Vách thùng thật có thể chặn nhiều hơn, còn cửa tổ thì hở.

## Vòng 33 (lần 57), 27/12/2026: ong trét keo bịt micro thì đèn sai từ lúc nào

> **Mục tiêu:** biết tấm lưới bọc micro bị bịt tới đâu thì đèn hết tin được, và máy có tự nhận ra không.\
> **Điểm nhấn:** **đèn sai ở cả ba mức bịt**, kể cả khi còn một trong hai mươi lỗ (**47 trong 100 giờ** đổi màu, luật cho phép 10). Dấu hiệu đem thử chỉ bắt được một mức, nên không vào sản phẩm; việc cạo lưới vào động tác cuối của mỗi lần mở tổ.

Tệp: `scripts/experiments/round33_sealed_microphone.py`, luật ở đầu tệp, lên GitHub trong commit [`d8e67df`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/d8e67df) lúc 13:43, trước khi chạy. Bảng: `round33_sealed_microphone.csv`, `round33_false_calls.csv`, `round33_clearness.csv`, `round33_sealed_microphone_scores.csv`, `round33_verdict.csv`.

**Vì sao có vòng này.** Ong trét keo và sáp lên mọi vật lạ. Hướng dẫn đã bảo bọc lưới và cạo sạch, nhưng chưa ai hỏi trong lúc lưới bịt dần thì đèn nói gì.

**Cách đo.** Khung bọc micro rộng 10 × 10 cm, dày 2 cm, hai mặt lưới mắt 3,2 mm, tổng cộng 1.950 lỗ. Phòng nhỏ có lỗ thì cho tiếng trầm vào và chặn tiếng cao, bắt đầu từ một tần số tính được theo số lỗ còn hở. Cho phút đầu của 1.222 bản ghi SBCM đi qua ba mức bịt, cộng nhiễu theo thông số micro INMP441 vào mọi mức, kể cả lưới mới. Tiếng lúc khỏe luôn lấy qua lưới mới. Công thức phát hành học trên ba tổ kia, đọc như sản phẩm đọc.

| Lưới còn hở | Chặn từ | Đèn đổi màu | AUROC | Yên ổn mà sáng đèn | Có vấn đề mà sáng đèn | Dấu hiệu bắt được |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.950 lỗ | – | – | 0,701 | 25% | 53% | 0% |
| 97 lỗ | 1,9 kHz | **47%** | 0,603 | 57% | 68% | 3% |
| 10 lỗ | 600 Hz | **64%** | 0,492 | 82% | 55% | 97% |
| 1 lỗ | 190 Hz | **37%** | 0,698 | 39% | 70% | 11% |

Phút giữ nguyên, không cộng nhiễu, cho AUROC 0,700, đúng bằng vòng 25, nên lần chạy được tính (K6). Riêng nhiễu của micro làm 4% số giờ đổi màu.

**Dấu hiệu.** Tiếng cao (1,5–4 kHz) so với dải tiếng rì (150–600 Hz), trừ mức lúc khỏe; nhỏ hơn 10 dB ở N bản liền thì gọi là *đục*. Trên bốn tổ California và ba tổ Montréal, lưới mới, chưa lần nào bị gọi nhầm dù chỉ đòi ba bản liền (bản thấp nhất: nhỏ hơn 10,3 dB, đứng một mình). Nhưng khi lưới còn 97 lỗ, tiếng cao mới giảm 5,8 dB; còn một lỗ thì tiếng rì cũng bị chặn và nhiễu của micro lấp mất phần cao, nên chênh lệch lại chỉ còn 6,0 dB.

**Quyết định theo luật.** K1: cả ba mức đều làm đèn sai. K3 đòi dấu hiệu bắt được ít nhất 80% số giờ ở mọi mức làm đèn sai; chỉ một mức đạt. Vậy theo K4: hướng dẫn nói thẳng là đèn sai mà máy không tự biết, và cạo lưới mỗi lần mở tổ. Mô hình và hai vạch giữ nguyên. Thêm quy tắc 57.

**Nhìn thêm sau khi có kết quả, không quyết định gì.** Nếu tiếng lúc khỏe cũng lấy qua đúng tấm lưới đã bịt thì đèn đổi màu ở 14%, 20%, 27% số giờ, AUROC 0,67, 0,62, 0,63. Phần lớn cái sai là do micro *đổi* sau khi đã lấy tiếng lúc khỏe.

**Chưa biết.** Chưa có bản ghi nào qua một tấm lưới bị ong bịt thật. Keo mỏng rung theo tiếng như mặt trống và cho một phần tiếng lọt qua, nên ngoài đời có thể nhẹ hơn. Micro trần bị trét ngay ở miệng thì chưa thử.

## Vòng 32 (lần 56), 27/12/2026: một máy ghi đi vòng nhiều tổ thì mấy ngày mới biết

> **Mục tiêu:** người nuôi không đủ tiền mua mỗi tổ một máy thì biết chia thế nào, và mất gì.\
> **Điểm nhấn:** **đạt, tới bốn tổ.** Một hộp cho bốn tổ thì trung bình **83 giờ** mới biết tổ mất chúa, thay vì 27; luật cho phép 84. Nhưng 29 trong 100 lần không có tin nào.

Tệp: `scripts/experiments/round32_shared_recorder.py`, luật ở đầu tệp, lên GitHub trong commit [`a7e629d`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/a7e629d) lúc 13:34, trước khi chạy. Bảng: `round32_shared_recorder.csv`, `round32_shared_recorder_hives.csv`.

**Vì sao có vòng này.** Mọi con số tới giờ đều của máy ghi nằm yên một chỗ. Người có bốn mươi tổ khó mua bốn mươi máy. Micro 45.000 đồng thì để lại từng tổ được; cái hộp 262.000 đồng (bo, đồng hồ, khe thẻ) thì đem đi vòng được.

**Cách đo.** Lấy điểm từng giờ của bốn tổ SBCM đúng như trang đang dùng (chấm bằng mô hình chưa từng nghe tổ đó), bỏ mọi giờ máy không có mặt, cho phần còn lại qua đúng luật của trạm. Máy đứng mỗi tổ 24 giờ rồi sang tổ kế; thử mọi giờ bắt đầu nên không ai chọn được ngày đẹp. Lần nào hết đợt mất chúa mà không có tin thì tính 168 giờ, vì người mở cả trại mỗi tuần một lượt tới lúc đó cũng thấy. Vạch 84 giờ là độ chờ trung bình của chính người đó.

| Một hộp cho | S1 | S3 | S4 | S5 | Trung bình | Không có tin | Tin chậm nhất | Nhắc nhầm mỗi tổ mỗi 30 ngày |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 tổ | 45 giờ | 20 | 5 | 39 | **27** | 0% | 45 giờ | 5,6 |
| 2 tổ | 56 giờ | 44 | 17 | 70 | **46** | 6% | 99 giờ | 3,4 |
| 3 tổ | 83 giờ | 60 | 28 | 100 | **68** | 20% | 122 giờ | 2,2 |
| 4 tổ | 97 giờ | 79 | 39 | 117 | **83** | 29% | 121 giờ | 1,6 |

Dòng đầu ra đúng bản chạy lại đã công bố của trạm (45, 20, 5, 39 giờ; 16 lời nhắc, 6 nhầm), nên phép tính được nhận (P4).

**Quyết định theo luật.** P1 đạt ở cả bốn cách chia. Theo P2, trang và câu 30 nêu cả ba cách chia, mỗi cách kèm độ chậm và số lần không có tin ngay cạnh giá. Mô hình, hai vạch và luật của trạm giữ nguyên.

**Cộng công dời hộp vào thì chia hai là dở nhất.** Một phút mỗi lần, cách ngày một lần, là 15 phút mỗi tổ mỗi tháng, gần bằng số công máy đỡ được. Chia bốn thì còn 7,5 phút, và tiền công hai năm trả hết tiền mạch. Phần này là phép tính, không phải phép đo; thêm quy tắc 56.

**Chưa biết.** Bốn lần mất chúa, hai ngày bắt chúa, đợt nào cũng hết sau năm tới bảy ngày. Để đàn mất chúa hai tuần thì tuần thứ hai có kêu như tuần đầu không, dữ liệu này không trả lời được. Rút ra cắm lại mà micro vẫn nghe như cũ là điều giả định.

## Vòng 31 (lần 55), 27/12/2026: tiếng cao như ong nội thì đèn còn đúng không

> **Mục tiêu:** biết phải nói gì với người nuôi ong nội, khi chưa có bản ghi nào của giống này.\
> **Điểm nhấn:** **không đạt.** Kéo tiếng lên cao 1,30 lần thì đèn đổi màu ở **27 trong 100 giờ**, luật cho phép 10. Trang và trạm thôi thắp đèn cho ong nội.

Tệp: `scripts/experiments/round31_higher_hum.py`, luật ở đầu tệp, lên GitHub trong commit [`38cda9d`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/38cda9d) lúc 12:50, trước khi có con số nào. Bảng: `round31_higher_hum.csv`, `round31_higher_hum_scores.csv`, `round31_verdict.csv`.

**Vì sao có vòng này.** Nhiều người nuôi ở ta có ong nội (*Apis cerana*), còn mọi bản ghi mô hình học và được chấm đều là ong ngoại. Trang vẫn thắp đèn cho mọi tổ, chỉ nhắc "ong nội chưa đo" ở một dòng chữ nhỏ. Chưa có bản ghi ong nội kèm tình trạng chúa, nên chỉ thử được một phần của câu hỏi: ong nội đập cánh 306 lần một giây, ong ngoại 235 ([Park và cộng sự 2015, bảng 1](https://doi.org/10.1186/1471-2164-16-1)), nên tiếng rì cao hơn chừng 1,3 lần.

**Cách đo.** Phút đầu của 1.222 bản ghi SBCM, phát nhanh lên cho mọi tần số cùng cao, cả lúc khỏe lẫn về sau; cắt cả ba bản còn 46 giây cho bằng nhau. Công thức phát hành học trên ba tổ kia, đọc như sản phẩm đọc.

| Độ cao | Đèn đổi màu | AUROC | S1 | S3 | S4 | S5 | Mất chúa báo được | Nhắc, nhắc nhầm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Giữ nguyên | – | 0,671 | 0,69 | 0,56 | 0,83 | 0,97 | 3 trong 4 | 14, 6 |
| 1,15 lần | 33,2% | 0,635 | 0,35 | 0,34 | 0,91 | 0,75 | 1 trong 4 | 10, 5 |
| 1,30 lần, như ong nội | **27,2%** | 0,728 | 0,71 | 0,98 | 0,84 | 0,36 | 3 trong 4 | 14, 4 |

**Quyết định theo luật.** P1 a) không đạt (27,2% so với 10%), P1 b) đạt (AUROC không giảm). Theo P2: trang, trạm và hướng dẫn nói với người nuôi ong nội là đừng dựa vào đèn, và nêu kết quả này làm lý do; lời báo im tiếng và lịch mở giữ nguyên vì không dùng mô hình. Theo P3 không thêm bước hạ tiếng xuống trước khi nghe. Mô hình giữ nguyên.

**AUROC tăng không cứu được kết quả.** Từng tổ nhảy từ 0,97 xuống 0,36, hay từ 0,56 lên 0,98, theo những hướng không ai giải thích được. Bốn tổ và hai ngày bắt chúa thì con số chung lên xuống như vậy là may rủi.

**Lần chạy đầu bị bỏ, không đổi luật nào.** Nó đọc nhầm một kho âm thanh gần như trống (tệp 7 GB mà chỉ có 69 MB dữ liệu thật). Lộ ra vì bản *giữ nguyên* chỉ được 0,59 trong khi cùng phút đó ở vòng 25 được 0,70, và cả ba độ cao cho đúng một AUROC ở từng tổ. Nay chương trình dừng ngay khi gặp bản ghi trống. Thêm quy tắc 54 và 55.

## Vòng 30 (lần 54), 27/12/2026: đàn bỏ đi hay chết thì máy có biết không

> **Mục tiêu:** biết lời nhắc "tổ gần như im tiếng" có gọi nhầm một đàn còn ong hay không.\
> **Điểm nhấn:** **0 lần nhầm** trong 76 ngày ghi âm của bảy đàn, ở hai trại, hai loại máy ghi. Bắt trúng được bao nhiêu thì **chưa đo được**.

Tệp: `scripts/experiments/round30_silent_hive.py`, luật ở đầu tệp, lên GitHub trong commit [`222bf10`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/222bf10) lúc 12:04, trước khi có con số nào. Trước đó mã chỉ được chạy thử bằng số tự đặt. Bảng: `round30_silent_hive.csv`, `round30_silent_hive_by_hive.csv`, `round30_how_soft.csv`, `round30_loudness.csv`, `round30_verdict.csv`.

**Vì sao có vòng này.** Đàn bỏ đi hay chết thì máy vẫn ghi. Bản nào không nghe thấy ong thì trạm bỏ ra khỏi phép tính mà không kể lại, nên sau 36 giờ nó nhắn "không có bản ghi, xem lại pin": sai lý do, và người nuôi đi xem pin trong khi thùng đã trống.

**Cách đo.** Độ to của mỗi cửa sổ năm giây trong dải 150–600 Hz, lấy trung vị cả bản ghi, trừ trung vị của các bản lúc khỏe của chính tổ đó. Tổ "im" khi N bản liền đều nhỏ hơn ít nhất 10 dB. Vạch 10 dB lấy từ lý lẽ: nhiều nguồn tiếng không cùng nhịp thì công suất tỉ lệ với số nguồn, nên một phần mười công suất là chừng một phần mười số ong. Mọi thùng trong hai bộ dữ liệu đều còn đông ong, nên lần gọi nào cũng là gọi nhầm.

| Nơi | Tổ | Bản ghi | Ngày có ghi | Gọi nhầm, N = 3 | Yên nhất | 1 trong 100 bản yên hơn |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| California | 4 | 1.184 | 47,9 | 0 | −6,0 dB | −5,7 dB (tổ S5) |
| Montréal | 3 | 1.354 | 28,5 | 0 | −6,0 dB | −5,0 dB (tổ 3690) |

**Quyết định theo luật.** S1 và S2 cùng đạt ngay với N = 3, nên lời nhắc vào sản phẩm (S3), nói bằng thứ đo được và nêu cả khả năng micro hỏng. Theo S4, công bố cùng lúc: 0 lần trong 76,5 ngày, tức nhiều nhất chừng 3,9 lần trong 100 ngày của một tổ (khoảng 95%), và chưa đo được bắt trúng bao nhiêu. Mô hình giữ nguyên.

**Sửa sau khi chạy, không đổi luật nào.** Lần chạy đầu đếm ngày từ bản đầu tới bản cuối của mỗi tổ, ra 184 ngày, kể cả những quãng không ghi. Nay chỉ đếm lúc thật sự có ghi, còn 76,5 ngày, nên lời khẳng định nhỏ đi.

## Vòng 29 (lần 53), 27/12/2026: cũng một con số, nhưng chọn mà không nhìn tổ đem chấm

> **Mục tiêu:** biết 0,86 của vòng 28 có bao nhiêu là nhờ nhìn trước.\
> **Điểm nhấn:** bỏ phần nhìn trước thì ở tổ lạ còn **0,67**, mô hình được 0,81. Ở máy ghi lạ hai bên cùng **0,69**.

Tệp: `scripts/experiments/round29_number_chosen_blind.py`, luật ở đầu tệp, lên GitHub trong commit [`ca24c50`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/ca24c50) lúc 01:28, trước khi có con số nào. Trước đó mã chỉ được chạy thử bằng nhiễu ngẫu nhiên. Bảng: `round29_number_chosen_blind.csv`, `round29_choices.csv`, `round29_noise.csv`.

**Cách đo.** Một họ 24 con số, bằng số cấu hình mà mô hình phát hành được chọn ra: sáu dải tần, mỗi dải bốn cách đo (độ chênh giữa mười hai đoạn, mức lên xuống trong năm giây, mức đổi giữa hai khoảnh khắc liền nhau, nhịp phồng xẹp). Để riêng một tổ, chọn trên các tổ còn lại con số có AUROC xa 0,5 nhất, lấy luôn chiều và đơn vị ở đó, rồi chấm tổ để riêng. Làm vậy với máy ghi và đợt thay chúa. Phần còn lại dùng chung mã với vòng 27.

| AUROC | Tổ lạ | Máy ghi lạ | Đợt lạ | Montréal |
| --- | ---: | ---: | ---: | ---: |
| Mô hình phát hành | 0,811 | 0,691 | 0,594 | 0,565 |
| Một con số, chọn không nhìn | 0,668 | 0,691 | 0,656 | 0,500 |
| Vòng 28: một con số, chọn sau khi nhìn | 0,857 | 0,857 | 0,857 | 0,500 |

| Để riêng | Con số được chọn | AUROC nơi chọn | AUROC nơi để riêng |
| --- | --- | ---: | ---: |
| S1 | mức lên xuống trong năm giây, 300–600 Hz | 0,93 | 0,52 |
| S3 | độ chênh giữa mười hai đoạn, 1200–2400 Hz | 0,85 | 0,85 |
| S4 | độ chênh giữa mười hai đoạn, 1200–2400 Hz | 0,89 | 0,84 |
| S5 | độ chênh giữa mười hai đoạn, 300–600 Hz | 0,86 | 0,86 |
| Máy ghi 1 | độ chênh giữa mười hai đoạn, 600–1200 Hz | 0,90 | 0,80 |
| Máy ghi 2 | mức lên xuống trong năm giây, 300–600 Hz | 0,95 | 0,58 |
| Đợt A | độ chênh giữa mười hai đoạn, 300–600 Hz | 0,85 | 0,81 |
| Đợt B | mức lên xuống trong năm giây, 300–600 Hz | 0,90 | 0,72 |
| Montréal | độ chênh giữa mười hai đoạn, 300–600 Hz | 0,86 | 0,50 |

**Quyết định theo luật.** R1 đòi con số chọn mù không kém mô hình quá 0,03 ở cả ba phép thử trong bốn tổ. Ở tổ lạ nó kém 0,143, nên R1 không đạt. Theo R2, câu 7 phần phản biện và phần giới hạn của README nói 0,86 của vòng 28 là nhờ nhìn trước, và nhờ bao nhiêu: 0,19. Mô hình giữ nguyên.

**Đọc thêm sau khi thấy số** (không nhận hay bỏ gì). Cho chọn trong 24 cột nhiễu ngẫu nhiên, 500 lần. Nơi chọn thì trông có vẻ được: trung vị 0,75 khi chọn trên ba tổ, 0,71 khi chọn trên cả bốn. Nơi để riêng thì trung vị 0,50, nhưng chín phần mười số lần trải từ 0,32 đến 0,70: với bốn tổ, một điểm 0,67 ở tổ lạ vẫn nằm trong tầm của may rủi, còn 0,81 của mô hình thì không.

## Vòng 28 (lần 52), 27/12/2026: con số mạnh nhất nhóm đã có sẵn

> **Mục tiêu:** đem đối thủ đơn giản khó nhất ra so với mô hình, kể cả khi nó làm mô hình trông kém đi.\
> **Điểm nhấn:** **0,86** ở tổ lạ, máy ghi lạ và đợt lạ, hơn cả mô hình. Ở Montréal **0,50**, không hơn đoán mò. Và nó được chọn sau khi đã nhìn cả bốn tổ.

Tệp: `scripts/experiments/round28_known_number.py`, luật ở đầu tệp, lên GitHub trong commit [`50b78b1`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/50b78b1) lúc 01:25. Bảng: `round28_known_number.csv`, `round28_intervals.csv`, `round28_verdict.csv`.

**Vì sao bỏ một câu của vòng 27.** Vòng 27 viết rằng sau ba con số thì không thử thêm. Viết xong nhóm mới nhớ ra câu 7 phần phản biện đã có sẵn một con số mạnh hơn cả ba: mười hai đoạn năm giây của một phút chênh nhau bao nhiêu. Dừng ở ba là né đúng đối thủ khó nhất, nên bỏ câu ấy một lần, nói rõ lý do trong luật mới, và chỉ cho con số này. Nó chỉ có thể làm mô hình trông kém đi.

| AUROC | Tổ lạ | Máy ghi lạ | Đợt lạ | Montréal |
| --- | ---: | ---: | ---: | ---: |
| Hơn mô hình (khoảng 95%) | 0,046 (−0,04 đến 0,13) | 0,166 (0,04 đến 0,29) | 0,262 (0,13 đến 0,39) | −0,064 (−0,33 đến 0,24) |

**Quyết định theo luật.** P1 đòi không kém quá 0,03 ở cả bốn phép; ở Montréal nó kém 0,064, nên P1 không đạt. Theo P4, trại mới đầu tiên có ngày mất chúa ghi rõ sẽ được chấm bằng cả con số này ([câu 31 phần phản biện](../../docs/phan_bien.md#31-điều-gì-sẽ-làm-nhóm-đổi-kết-luận)). Mô hình giữ nguyên.

## Vòng 27 (lần 51), 27/12/2026: một con số có thay được cả mô hình không

> **Mục tiêu:** trả lời câu hỏi đương nhiên sau câu 7: 97 trên 100 giờ đỏ tắt khi trả riêng một dải về như lúc khỏe, vậy 522 số để làm gì?\
> **Điểm nhấn:** ba con số của đúng dải đó, không con số nào đủ. Con số tốt nhất được **0,77** ở tổ lạ, kém mô hình 0,038; ở Montréal **0,45**.

Tệp: `scripts/experiments/round27_one_number.py`, luật ở đầu tệp, lên GitHub trong commit [`51c0f23`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/51c0f23) lúc 01:17. Trước đó tệp chỉ được chạy với điểm của chính mô hình, và ra đúng bốn con số đã công bố. Lần chạy đầu quên phần khoảng 95% mà luật hứa; phần này thêm vào sau, mọi con số khác không đổi. Bảng: `round27_one_number.csv`, `round27_intervals.csv`, `round27_verdict.csv`.

| AUROC | Tổ lạ | Máy ghi lạ | Đợt lạ | Montréal |
| --- | ---: | ---: | ---: | ---: |
| Mức lên xuống trong năm giây | 0,773 | 0,773 | 0,773 | 0,454 |
| Mức đổi giữa hai khoảnh khắc | 0,466 | 0,674 | 0,538 | 0,594 |
| Nhịp phồng xẹp | 0,579 | 0,421 | 0,579 | 0,463 |

**Quyết định theo luật.** O1 đòi một trong ba không kém mô hình quá 0,03 ở cả bốn phép thử. Không con số nào đạt, nên theo O3 câu 7 phần phản biện nói rõ kém ở đâu và hơn ở đâu.

## Vòng 26 (lần 50), 27/12/2026: giờ "đàn đã nhận chúa" sai một ngày thì sao

> **Mục tiêu:** biết con số 0,81 dựa bao nhiêu vào một giờ do người định.\
> **Điểm nhấn:** sớm hơn một ngày thì không đổi gì. Muộn hơn một ngày thì 0,81 còn **0,76**, học lại từ đầu thì còn **0,63**. Luật cho phép đổi 0,03, nên điều này vào phần giới hạn.

Tệp: `scripts/experiments/round26_hour_of_acceptance.py`, luật ở đầu tệp. Luật lên GitHub trong commit [`7b2151c`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/7b2151c), đẩy lên lúc 01:00, trước khi có con số nào. Trước đó tệp chỉ được chạy với độ dời bằng không, và ra đúng 0,8109 đã công bố. Bảng: `round26_hour_of_acceptance.csv`, `round26_verdict.csv`.

**Vì sao có vòng này.** Câu 5 phần phản biện nói giờ này chỉ đúng tới khoảng một ngày, vì tác giả bộ dữ liệu xem phim quay lồng chúa mỗi ngày một lần. Nói vậy mà không đo thì người đọc không biết phải trừ hao bao nhiêu.

**Cách đo.** Ba tổ có giờ nhận chúa: S1, S4, S5. Dời giờ đó 12 và 24 giờ, sớm hơn và muộn hơn; bản ghi nào đổi bên thì đổi nhãn. *Chấm lại:* giữ nguyên điểm đã công bố của từng giờ, chấm bằng nhãn mới. *Học lại:* công thức phát hành học trên nhãn mới, giữ riêng từng tổ, rồi chấm bằng nhãn mới.

| Dời ở cả ba tổ | Chấm lại | Học lại |
| --- | ---: | ---: |
| Sớm hơn 24 giờ | 0,811 | 0,811 |
| Sớm hơn 12 giờ | 0,811 | 0,811 |
| Muộn hơn 12 giờ | 0,789 | 0,758 |
| Muộn hơn 24 giờ | 0,756 | 0,629 |
| Bỏ hẳn 24 giờ quanh giờ đó | 0,809 | 0,748 |

| Dời muộn hơn 24 giờ | AUROC |
| --- | ---: |
| Riêng S1, chấm lại | 0,769 |
| Riêng S4, chấm lại | 0,816 |
| Riêng S5, chấm lại | 0,787 |
| Máy ghi lạ, học lại (công bố 0,691) | 0,495 |
| Đợt lạ, học lại (công bố 0,594) | 0,533 |

**Quyết định theo luật.** L1 đòi không lần dời nào làm AUROC đổi quá 0,03. Đo được 0,055 khi chấm lại và 0,182 khi học lại, nên L1 không đạt. Theo L2, câu 5 phần phản biện và phần giới hạn của README nói rõ mức đổi. Mô hình, nhãn và hai vạch giữ nguyên.

**Đọc thêm sau khi thấy số** (không nhận hay bỏ gì).

- Dời sớm hơn không đổi một nhãn nào. Bộ dữ liệu bỏ trống 47,8 giờ trước giờ đó ở S1, 26,2 giờ ở S4 và 50,6 giờ ở S5. Nhóm chưa từng để ý điều này. Nó làm bài dễ hơn: mô hình chưa bao giờ bị hỏi về lúc đàn đang ngả dần sang nhận chúa.
- Mỗi ngày xem một lần thì sổ dễ ghi muộn hơn thật, tức là sai theo hướng không đổi gì. Hướng làm tụt điểm là khi người xem ghi vội.
- Trong 24 giờ đầu sau giờ đó, điểm ngày trung bình là −0,16 ở S1, 0,18 ở S4 và −0,02 ở S5. Hai trong ba tổ đã kêu như lúc khỏe, hợp với việc sổ không ghi vội; nhưng đây là lời của chính mô hình.
- Bỏ hẳn 74 giờ quanh giờ đó thì chấm lại gần như không đổi, còn học lại thì mất 0,06. Vài chục giờ yên ổn đã đủ làm mô hình khác đi: đó là cỡ dữ liệu của bốn tổ.

## Vòng 25 (lần 49), 27/12/2026: máy ghi tự chỉnh âm lượng

> **Mục tiêu:** biết người nuôi có phải tránh loại máy ghi tự vặn to vặn nhỏ không.\
> **Điểm nhấn:** trong phép thử bằng máy tính thì không: đèn đổi màu ở **9,1%** và **9,4%** số giờ, luật cho phép 10%. Dấu hiệu để tự nhận ra loại máy này thì **không đạt**, nên trang không nhắc gì.

Tệp: `scripts/experiments/round25_automatic_volume.py`, luật ở đầu tệp. Luật lên GitHub trong commit [`858f977`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/858f977), đẩy lên lúc 00:28, trước khi có con số nào. Bảng: `round25_automatic_volume_scores.csv`, `round25_automatic_volume.csv`, `round25_verdict.csv`.

**Vì sao có vòng này.** Khi ghi thẳng trên trang, trang xin điện thoại đừng tự chỉnh âm lượng, nhưng chưa ai hỏi cùng điều đó cho máy ghi người nuôi mua về. Nhiều máy loại này kéo tiếng nhỏ lên, ép tiếng to xuống. Mô hình nghe độ đều của tiếng ù, đúng thứ mà chúng động vào.

**Cách đo.** Máy dựng theo bảng thông số của MAX9814 ([ghi chú tài liệu 28](tai_lieu.md#28-máy-ghi-tự-chỉnh-âm-lượng-bảng-thông-số-của-max9814)): tiếng vượt vạch thì ép xuống trong 1,1 mili giây, giữ 30 mili giây, rồi thả dần, nhiều nhất 20 dB. Kiểu chậm thả hết 20 dB trong 4,4 giây, kiểu nhanh trong 0,7 giây. Vạch đặt sao cho tiếng lúc khỏe của chính tổ bị ép 10 dB. Phút đầu của 1.222 bản ghi, kể cả 12 giờ ghi mốc, đi qua máy đó rồi được chấm như sản phẩm, đặt cạnh chính phút đó để nguyên.

| | Để nguyên | Kiểu chậm | Kiểu nhanh |
| --- | ---: | ---: | ---: |
| Số giờ đèn khác màu hoặc tắt | | 9,1% | 9,4% |
| AUROC, cả bốn tổ | 0,700 | 0,715 | 0,699 |
| AUROC, tổ S1 | 0,728 | 0,750 | 0,793 |
| AUROC, tổ S3 | 0,593 | 0,520 | 0,502 |
| AUROC, tổ S4 | 0,838 | 0,840 | 0,850 |
| AUROC, tổ S5 | 0,924 | 0,890 | 0,973 |
| Giờ yên ổn mà đèn sáng | 23,3% | 22,3% | 22,4% |
| Giờ có vấn đề mà đèn sáng | 52,9% | 50,0% | 45,9% |
| Lời nhắc của trạm | 14, nhầm 6 | 15, nhầm 7 | 14, nhầm 6 |
| Mất chúa được nhắn, trong bốn lần | 3 | 4 | 3 |
| Tiếng nhấp nhô từ giây này sang giây khác (trung vị) | 0,54 dB | 0,43 dB | 0,25 dB |
| Giờ mang dấu hiệu "máy tự chỉnh" | 0,0% | 0,0% | 75,3% |

**Quyết định theo luật.**

| Điều | Mức cho phép | Kiểu chậm | Kiểu nhanh | |
| --- | --- | ---: | ---: | --- |
| A1 a) số giờ đèn khác màu hoặc tắt | 10% | 9,1% | 9,4% | Đạt |
| A1 b) AUROC mất | 0,02 | −0,015 | 0,001 | Đạt |
| A3 giờ của máy tự chỉnh mà không mang dấu hiệu | 20% | 100,0% | 24,7% | Không đạt |

A1 đạt đủ, nên theo A2: README, hướng dẫn, bước đặt máy trên trang và hướng dẫn trạm nói là đã thử bằng máy tính và không hại, không đòi người nuôi làm gì. A3 không đạt, dù giờ để nguyên không giờ nào mang dấu hiệu nhầm, nên trang và trạm không có lời nhắc.

**Đọc thêm sau khi thấy số** (không nhận hay bỏ gì).

- 9% không có nghĩa là không có gì xảy ra. Nó thấp hơn mức đèn tự nhảy khi cùng những giờ ấy được ghi hai lần (12%, vòng 21), nên với mỗi giờ một phút thì không tách nổi hai chuyện.
- Kiểu nhanh làm bớt 7 điểm phần trăm số giờ có vấn đề mà đèn sáng, và S3, tổ khó nhất, tụt sát mức đoán mò. Cả hai không nằm trong luật nên không quyết định gì, nhưng là chỗ phải nhìn trước khi có máy thật.
- Lượt chạy đầu dừng ngay lúc đọc bảng, chưa nghe bản ghi nào, vì thiếu một cột. Nhóm thêm cột đó rồi chạy lại; luật và thông số giữ nguyên như trong commit.

## Vòng 24 (lần 48), 26/12/2026: biết giờ mưa rồi bỏ những bản ghi đó

> **Mục tiêu:** tìm cách dùng đèn trong mùa mưa, khi không bao giờ có đủ 24 giờ khô để chờ.\
> **Điểm nhấn:** đạt ba trong bốn điều của luật viết trước, nên **không** đưa vào sản phẩm. Sau sáu giờ mưa, đèn vẫn khác màu hoặc tắt ở **22,5%** số giờ; luật cho phép 10%.

Tệp: `scripts/experiments/round24_known_rain.py`, luật ở đầu tệp. Luật lên GitHub trong commit [`e884fda`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/e884fda), đẩy lên lúc 23:37, trước khi có con số nào. Bảng: `round24_spells.csv`, `round24_seasons.csv`, `round24_verdict.csv`.

**Vì sao có vòng này.** Vòng 22 cho thấy mưa làm hỏng đèn, và máy không tự nghe ra mưa đủ chắc. Nhưng người nuôi thì biết trời mưa lúc nào, dịch vụ thời tiết cũng biết. Câu hỏi là: bỏ hẳn những bản ghi lúc mưa thì phần còn lại có đủ không.

**Cách đo.** Bốn tổ SBCM, từng giờ một, điểm đã công bố của bản chưa nghe tổ đó. Mưa chỉ là một danh sách giờ; bản ghi trong giờ đó coi như không có. *W1:* trung bình 24 giờ trước bản ghi cuối còn được tính, đúng như trạm làm khi thiếu bản ghi. *W2:* lùi thêm cho đủ 24 giờ khô, nhiều nhất 48 giờ.

| Một đợt mưa, đèn khác màu hoặc tắt | Lúc vừa tạnh | 6 giờ sau | 12 giờ sau | 18 giờ sau |
| --- | ---: | ---: | ---: | ---: |
| W1, mưa 3 giờ | 15,0% | 10,2% | 8,8% | 8,9% |
| W1, mưa 6 giờ | 22,5% | 18,3% | 13,1% | 13,8% |
| W1, mưa 12 giờ | 33,7% | 32,3% | 24,3% | 13,8% |
| W2, mưa 6 giờ | 22,5% | 23,1% | 17,6% | 14,8% |

| Mưa cả mùa, cùng giờ mỗi ngày | AUROC | Lời nhắc, nhầm | Mất chúa được nhắn | Chậm nhất |
| --- | ---: | ---: | ---: | ---: |
| Khô ráo | 0,807 | 16, nhầm 6 | 4 | 45,2 giờ |
| W1, 14 đến 18 giờ | 0,796 | 14, nhầm 4 | 4 | 45,2 giờ |
| W2, 14 đến 18 giờ | 0,796 | 16, nhầm 4 | 4 | 52,4 giờ |
| W1, 13 đến 21 giờ | 0,748 | 11, nhầm 3 | 4 | 45,2 giờ |
| W2, 13 đến 21 giờ | 0,744 | 10, nhầm 3 | 4 | 78,4 giờ |

**Quyết định theo luật.** M1 đòi đủ bốn điều:

| Điều | Mức cho phép | W1 | W2 | |
| --- | --- | ---: | ---: | --- |
| a) sau sáu giờ mưa, số giờ đèn khác màu hoặc tắt | 10% | 22,5% | 23,1% | Không đạt |
| b) mưa mỗi chiều, AUROC mất | 0,02 | 0,011 | 0,011 | Đạt |
| c) mưa mỗi chiều, một lần mất chúa được nhắn muộn thêm | 12 giờ | 4,9 giờ | 9,9 giờ | Đạt |
| d) mưa mỗi chiều, nhắc nhầm nhiều thêm | 2 | −2 | −2 | Đạt |

Điều a) không đạt ở cả hai cách, nên theo M2: không đưa vào sản phẩm, hướng dẫn giữ lời dặn chờ đủ 24 giờ khô.

**Đọc thêm sau khi thấy số** (không nhận hay bỏ gì). Lúc vừa tạnh, W1 là chính cái đèn của sáu giờ trước. Vậy 17% khác màu ở cột đầu là phần đèn tự đổi trong sáu giờ, kể cả khi trời khô. Điều a) có lẽ quá chặt cho một đèn đọc theo ngày; nhưng nới luật sau khi thấy số là điều quy tắc 31 cấm. Muốn dùng cách này thì phải có một trại có mưa thật và một luật viết lại từ đầu; ý 8 trong [hàng chờ](#hàng-chờ-ý-tưởng) nay gồm cả nó.

## Vòng 23 (lần 47), 26/12/2026: lấy tiếng lúc khỏe mới sau khi mở tổ

> **Mục tiêu:** đo một lời khuyên mà trang và hướng dẫn đang đưa: mở tổ thấy ổn thì lấy 24 giờ vừa qua làm mốc mới.\
> **Điểm nhấn:** lời khuyên đó hại. Giờ có vấn đề mà đèn sáng tụt từ **271** xuống **219** trong 417; nhắc nhầm chỉ bớt được một phần tám.

Tệp: `scripts/experiments/round23_healthy_sound_again.py`, luật ở đầu tệp. Luật lên GitHub trong commit [`3fe7259`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/3fe7259), đẩy lên lúc 22:29, trước khi có con số nào. Bảng: `round23_healthy_sound_again.csv`, `round23_verdict.csv`.

**Vì sao có vòng này.** Rà lại trạm để nó chạy được cả năm thì thấy trang có một nút mà trạm không biết: "dùng tiếng trong 24 giờ qua làm tiếng lúc khỏe mới". Quy tắc 48 cấm khuyên điều chưa đo, mà điều này chưa ai đo.

**Cách đo.** Bốn tổ SBCM, từng giờ một, điểm đã công bố của bản chưa nghe tổ đó, hai vạch phát hành, luật ba bản ghi liền của trạm. Người nuôi do máy đóng: đèn đỏ thì mở tổ sau một số giờ định trước, biết đúng trạng thái giờ đó.

| Cách làm | Mở sau | Lời nhắc, nhầm | Đèn sáng lúc yên ổn (767 giờ) | Đèn sáng lúc có vấn đề (417 giờ) | Lần đầu nhắn đúng, chậm nhất |
| --- | ---: | ---: | ---: | ---: | ---: |
| K0: giữ mốc ban đầu | | 16, nhầm 6 | 144 | 271 | 45,2 giờ |
| K1: đổi mốc nếu lần mở đầu thấy ổn | 24 giờ | 14, nhầm 6 | 94 | 219 | 45,2 giờ |
| K3: như K1, tổ có vấn đề thì bảy ngày sau mở lại | 24 giờ | 14, nhầm 6 | 126 | 219 | 45,2 giờ |
| K3 | 12 giờ | 12, nhầm 5 | 97 | 178 | 74,1 giờ |
| K3 | 48 giờ | 21, nhầm 11 | 264 | 271 | 45,2 giờ |

**Quyết định theo luật.** N1 đòi bốn điều, K3 so với K0:

| Điều | Mức cho phép | Đo được | |
| --- | --- | ---: | --- |
| Giờ yên ổn mà đèn sáng | còn nhiều nhất 0,75 lần | 0,875 | Không đạt |
| Giờ có vấn đề mà đèn sáng | bớt nhiều nhất 3 điểm | 12,5 | Không đạt |
| Lần mất chúa không được nhắn | 0 | 0 | Đạt |
| Nhắn muộn thêm | nhiều nhất 6 giờ | 8,7 | Không đạt |

Điều thứ hai và thứ tư hỏng nên theo N3: trang gỡ lời mời, hướng dẫn thôi khuyên, cả hai nói lý do. Mô hình và hai vạch giữ nguyên.

**Đọc thêm sau khi thấy số** (không nhận hay bỏ gì). Hại đến chủ yếu từ S3: tổ này báo đỏ nhầm khi chúa còn, hôm sau mở thấy ổn, và 24 giờ được lấy làm mốc có điểm trung bình 0,85, cao hơn mốc cũ (0,745) gần bằng cả vạch vàng. Sau đó chúa bị bắt thật thì đèn chỉ còn sáng 31 trong 123 giờ, thay vì 83.

## Vòng 22 (lần 46), 26/12/2026: mưa trên nắp, gió vào vách

> **Mục tiêu:** trả lời câu đầu tiên người nuôi ở xứ mưa sẽ hỏi, mà báo cáo chưa từng nhắc tới.\
> **Điểm nhấn:** đèn không chịu được mưa. Sáu giờ mưa to ngang tiếng ong đổi màu đèn ở **53%** số giờ, gió ở **16%**; luật cho phép 10%.

Tệp: `scripts/experiments/round22_rain_and_wind.py`, luật ở đầu tệp. Luật lên GitHub trong commit [`3fe7259`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/3fe7259), đẩy lên lúc 22:29, trước khi có con số nào. Bảng: các tệp `round22_*.csv`.

**Vì sao có vòng này.** Bốn tổ được ghi ở California, tháng 6 và 7, mùa khô. Việt Nam có hàng tuần mưa liền. Nhóm không có bản ghi mưa thật nào trong tổ kèm bản ghi khô bên cạnh, nên phải dựng.

**Cách dựng.** *Mưa:* tiếng rào đều, giảm dần dưới 500 Hz, cộng 60 giọt mỗi giây, mỗi giọt là một tiếng tách tắt trong 4 ms, mạnh yếu khác nhau; nửa năng lượng ở giọt. *Gió:* tiếng ù từ 20 Hz, càng cao càng nhỏ (6 dB mỗi quãng tám), lên xuống thành từng cơn chậm hơn 0,5 Hz. Mỗi thứ phủ lên phút đầu của 1.222 bản ghi, ở ba mức: nhỏ hơn tiếng ong 10 dB, to ngang, to hơn 10 dB. Mốc ghi lúc khô.

| Số giờ đổi màu đèn, khi mưa gió to ngang tiếng ong | Mưa | Gió |
| --- | ---: | ---: |
| 1 giờ cuối trước lúc xem đèn | 13,5% | 5,1% |
| 3 giờ cuối | 29,7% | 10,3% |
| 6 giờ cuối | 53,4% | 16,0% |
| 12 giờ cuối | 66,0% | 25,2% |
| 24 giờ cuối | 66,2% | 28,9% |
| 6 giờ mưa gió, đã tạnh 6 giờ | 46,5% | 14,2% |
| 6 giờ mưa gió, đã tạnh 18 giờ | 42,6% | 12,5% |
| Chỉ 12 giờ ghi mốc có mưa gió | 39,7% | 39,3% |

Nhỏ hơn tiếng ong 10 dB, sáu giờ: mưa 41,7%, gió 6,1%. Điểm của một phút nhảy (trung vị) 0,98 vì mưa và 0,31 vì gió; ở 200 bản ghi UrBAN: 1,04 và 0,55. Không phút nào bị nhận là "không có tiếng ong".

**Luật bỏ bản ghi mưa gió, thử cùng lượt.** Dải 2400–4000 Hz (mưa) và 50–150 Hz (gió) so với dải 300–600 Hz, trừ cùng số đó của mốc; vượt mức 99,5% của ba tổ kia thì không tính bản ghi đó.

| Điều phải đạt đủ | Mức cho phép | Đo được | |
| --- | --- | ---: | --- |
| G1: lúc khô ráo, số giờ đổi đèn hay tắt đèn | 2% | 7,8% | Không đạt |
| G1: lúc khô ráo, AUROC đổi | 0,01 | 0,035 | Không đạt |
| G2, G3: sau sáu giờ mưa, mức nào cũng vậy | 10% | 16,0% | Không đạt |
| G2, G3: sau sáu giờ gió, ba mức | 10% | 12,9% đến 19,4% | Không đạt |
| G4: bản ghi bị bỏ ở Montréal, nơi có mưa gió thật | 10% | 6,7% | Đạt |

**Quyết định theo luật.** R1 không đạt với cả hai, nên theo R2: ghi vào phần giới hạn của README; hướng dẫn bảo chờ đủ 24 giờ khô ráo, và không ghi mốc trong mưa gió. G1 đến G3 không đạt nên không có luật bỏ bản ghi. Mô hình và hai vạch giữ nguyên.

**Điều vòng này không nói được.** Mưa thật nghe trong tổ to hay nhỏ, và đàn ong có tự kêu khác đi khi trời mưa không (ong đi làm về hết, quạt gió khác). Chỉ một máy ghi đặt ở trại có mưa mới trả lời được; đó là ý 8 trong [hàng chờ](#hàng-chờ-ý-tưởng).

## Vòng 21 (lần 45), 26/12/2026: máy ghi bắt đầu muộn vài giây

> **Mục tiêu:** biết đèn có tùy máy ghi bắt đầu ở giây nào không, vì mô hình cắt mỗi phút thành mười hai đoạn từ giây đầu tiên.\
> **Điểm nhấn:** có. Mỗi giờ một phút thì **18%** số giờ đổi màu đèn, không đạt luật viết trước (10%). Một phần là vì bản ghi nào của bộ dữ liệu cũng mở đầu bằng tiếng bật máy.

Tệp: `scripts/experiments/round21_first_second.py`, luật ở đầu tệp. Luật lên GitHub trong commit [`0df8459`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/0df8459), đẩy lên lúc 20:49, trước khi có con số nào. Đọc lại sau khi thấy số: `round21b_after.py`. Bảng: các tệp `round21_*.csv`.

**Vì sao có vòng này.** Thử chương trình ghi từ micro với hai bản ghi mẫu thì điểm của bản ghi lại khác điểm của tệp phát ra, dù phổ giống nhau tới 0,1 dB. Khác nhau ở chỗ các đoạn năm giây bắt đầu từ đâu.

**Cách đo.** Phút đầu của mỗi bản ghi SBCM (1.222 phút, 8 kHz) được đọc từ giây 0, 0,5, 1 … 4,5, mỗi lần mười một đoạn năm giây, chấm bằng công thức phát hành học trên ba tổ kia, rồi như sản phẩm: trừ mốc của tổ, trung bình 24 giờ, hai vạch phát hành. 200 lần bốc, mỗi bản ghi một giây bắt đầu riêng.

| So với đọc từ giây 0 | Luật | Đo được |
| --- | ---: | ---: |
| AUROC đổi (trung vị) | nhiều nhất 0,02 | 0,029 |
| Số giờ đổi màu đèn (trung vị) | nhiều nhất 10% | 17,7% |

Điểm của một phút nhảy 0,18 (trung vị), 0,50 ở một phần mười số phút nhảy nhiều nhất. Ở 200 bản ghi UrBAN: 0,11 và 0,45. Nghe mỗi phút hai lần, lệch 2,5 giây: 15,5% số giờ đổi đèn.

**Đọc lại sau khi thấy số** (không nhận hay bỏ gì)

1. *Tiếng bật máy.* Trong 0,4 giây đầu, mọi bản ghi đều to hơn phần còn lại, nhiều nhất 23 dB ở giây 0,1 đến 0,2. Đọc từ giây 0 thì điểm trung bình là 0,39 khi yên ổn và 0,64 khi có vấn đề; đọc từ giây 0,5 trở đi thì 0,48 và 0,71.
2. *May rủi.* Bỏ tiếng bật máy ra, cùng những giờ ấy ghi hai lần với hai giây bắt đầu ngẫu nhiên: 12% số giờ ra hai màu với mỗi giờ một phút; 66% số giờ đó sản phẩm đã gắn nhãn "Chưa chắc".
3. *Mỗi giờ năm phút* chỉ ước tính được, vì chỉ có phút đầu ở đủ mười giây: 10% số giờ ra hai màu, 90% số đó đã có nhãn. Độ lệch của điểm ngày giảm từ 0,063 xuống 0,030.
4. *Trạm.* Với năm phút, cả 100 lần thử đều nhắn đủ bốn lần mất chúa, lần chậm nhất 45 giờ; 18 lời nhắc, 7 nhầm. Với một phút, chỉ 55 trong 100 lần thử nhắn đủ.

**Quyết định theo luật.** B2: ghi vào phần giới hạn của README. B4: mô hình, hai vạch và cách cắt đoạn giữ nguyên. Hai ý để dành cho lần được phép đổi mô hình: bỏ nửa giây đầu của mọi bản ghi lúc học và lúc chấm; nghe mỗi phút hai lần.

**Sửa sau khi chạy.** Hai cột `lit_in_trouble` và `lit_in_calm` của `round21_first_second.csv` lúc đầu lấy trạng thái theo thứ tự hàng khác với đèn nên sai. Đã sửa; không luật nào dựa vào hai cột này, AUROC và số giờ đổi đèn y nguyên.

## Vòng 20 (lần 44), 26/12/2026: mỗi giờ nghe mấy phút

> **Mục tiêu:** đo chính lời khuyên "mỗi giờ ghi một phút" mà hướng dẫn đã đưa cho người nuôi.\
> **Điểm nhấn:** lời khuyên đó sai. Một phút mỗi giờ được **0,74** và đỏ nhầm 18 trong 100 giờ yên ổn; năm phút được **0,78** và 13.

Tệp: `scripts/experiments/round20_minutes_per_hour.py`. Bảng: `round20_minutes_per_hour.csv`; điểm từng phút: `round20_minutes_per_hour_scores.csv`. Không học mô hình mới: chấm bằng công thức phát hành, giữ riêng từng tổ, học trên mọi phút như bản phát hành.

**Vì sao có vòng này.** Đối chứng của vòng 19 chỉ dùng phút đầu của mỗi bản ghi và ra 0,70, trong khi cả bản ghi cho 0,81. Trước khi viết tệp, nhóm đã thấy: từng phút một (0,66 đến 0,82), hai đến năm phút đầu (0,78 đến 0,80), và 200 lần bốc một phút (trung bình 0,74). Vì vậy vòng này không nhận hay bỏ gì; nó chỉ đo lời khuyên cho đàng hoàng.

**Cách đo.** Mỗi bản ghi bốc ngẫu nhiên 1, 2, 3 hoặc 5 phút, không bao giờ lấy phút lặp; mỗi ngày giữ mọi giờ, cách một giờ, hoặc cách hai giờ. Trung bình xác suất, trừ mốc của tổ, trung bình 24 giờ, hai vạch phát hành. Mỗi kiểu 200 lần bốc; trong ngoặc là khoảng chứa chín phần mười số lần.

| Bản ghi mỗi ngày | Phút mỗi bản | AUROC | Đỏ khi có vấn đề | Đỏ khi yên ổn |
| ---: | --- | --- | ---: | ---: |
| 24 | như bộ dữ liệu, kể cả phút lặp | 0,811 | 38% | 10% |
| 24 | mọi phút thật | 0,780 | 43% | 13% |
| 24 | 1 | 0,739 (0,63 đến 0,83) | 44% | 18% |
| 24 | 2 | 0,758 (0,68 đến 0,83) | 42% | 15% |
| 24 | 3 | 0,773 (0,73 đến 0,81) | 41% | 13% |
| 24 | 5 | 0,780 | 43% | 13% |
| 12 | 1 | 0,680 (0,56 đến 0,81) | 45% | 25% |
| 12 | 5 | 0,701 (0,70 đến 0,70) | 36% | 20% |
| 8 | 1 | 0,685 (0,52 đến 0,82) | 46% | 24% |
| 8 | 5 | 0,726 (0,61 đến 0,79) | 45% | 16% |

**Đọc kết quả.**

1. Nhiều phút hơn thì chắc hơn: trung bình nhích lên từng chút, còn khoảng may rủi hẹp đi nhanh.
2. Bớt giờ hại hơn bớt phút: 24 bản một phút vẫn hơn 12 bản năm phút.
3. Mọi nơi trong kho viết "mỗi giờ một phút" nay viết "mỗi giờ năm phút". Trang và trạm lấy năm phút của mỗi giờ từ tệp dài, thay vì một (quy tắc 48).
4. Giới hạn: vẫn là bốn tổ. Sáu phút của một bản ghi liền nhau, nên bảng này không nói được ghi rải (ví dụ 5 lần một phút) có hơn ghi liền năm phút hay không.

## Vòng 19 (lần 43), 26/12/2026: tệp nén có làm đèn đổi màu không

> **Mục tiêu:** biết máy ghi lưu MP3, M4A thì đèn còn đúng không, vì mọi con số đều đo trên tiếng không nén.\
> **Điểm nhấn:** từ 128 kbit/s thì như không nén. Nén mạnh hơn, nhất là đổi loại tệp giữa chừng, thì đèn đổi vì tệp.

Tệp: `scripts/experiments/round19_compressed_files.py`, luật ở đầu tệp. Luật lên GitHub trong commit [`2c6aa5a`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/2c6aa5a), đẩy lên lúc 17:38, trước khi có con số nào. Bảng: `round19_compressed_files.csv`, `round19_compressed_files_urban.csv`; điểm từng phút: hai tệp `_scores.csv`.

**Cách đo.** Phút đầu của mỗi bản ghi (1.222 phút, 8 kHz) được lưu ra từng loại tệp rồi đọc lại, chấm bằng công thức phát hành học trên ba tổ kia. *Từ đầu*: mọi bản ghi đều nén, kể cả lúc khỏe. *Giữa chừng*: tiếng lúc khỏe không nén, sau đó mới nén. Không nén, mỗi giờ một phút: AUROC 0,696.

| Loại tệp | Điểm lệch (trung vị) | Từ đầu: AUROC đổi | Đổi đèn | Giữa chừng: AUROC đổi | Đổi đèn | Kết luận |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| WAV 44,1 kHz (đối chứng) | 0,030 | −0,006 | 1,9% | −0,001 | 5,2% | K1 |
| M4A 128 | 0,031 | −0,005 | 1,9% | −0,006 | 4,8% | K1 |
| MP3 128 | 0,030 | −0,002 | 1,7% | −0,005 | 5,0% | K1 |
| MP3 64 | 0,034 | −0,005 | 2,6% | −0,008 | 5,7% | K1 |
| M4A 64 | 0,043 | +0,003 | 3,5% | −0,020 | 4,7% | K2, sát mức |
| MP3 32 | 0,143 | −0,013 | 5,0% | −0,093 | 32,2% | K2 |
| Opus 32 | 0,287 | +0,007 | 23,6% | −0,127 | 34,8% | K3 |
| OGG Vorbis 8 kHz | 0,087 | −0,029 | 13,1% | +0,023 | 7,6% | K3 |

Trên 200 bản ghi 16 kHz của UrBAN, điểm lệch (trung vị): WAV 0,002; M4A 128 0,013; MP3 128 0,010; MP3 64 0,029; M4A 64 0,058; OGG 0,098; Opus 0,204; MP3 32 0,274. Tệp thật có nhiều tiếng trên 4 kHz hơn nên nén hại hơn bảng trên.

**Đọc kết quả.**

1. Luật nói trang cảnh báo dưới mức kbit thấp nhất mà M4A và MP3 cùng "qua K1". Câu đó đọc được hai cách: K1 chỉ xét dùng từ đầu (thì mức là 64), hay phải là loại "như WAV" (thì là 128, vì M4A 64 thuộc K2). Nhóm lấy cách chặt hơn, 128, và ghi ra đây để ai cũng thấy chỗ luật viết chưa kín. Phép đo trên UrBAN cũng nghiêng về phía đó.
2. Tệp đặt 128 kbit/s thật ra nặng 113 đến 137 kbit/s, nên trang và trạm chỉ nhắc khi dưới 109.
3. Tin nhắn thoại (Opus) và bản nén 32 kbit/s không dùng để theo dõi tổ.
4. Không đổi mô hình hay hai vạch (luật K4).

## Vòng 18 (lần 42), 26/12/2026: một phần sáu số phút là một đoạn lặp lại

> **Mục tiêu:** biết lỗi có sẵn trong dữ liệu gốc làm con số công bố sai bao nhiêu.\
> **Điểm nhấn:** bỏ các phút lỗi rồi học lại, tổ lạ nhích từ 0,81 lên **0,90**, nhưng trại mới vẫn **0,57**. Mô hình không đổi.

Tệp: `scripts/experiments/round18_repeated_minutes.py`, luật ở đầu tệp. Luật nằm riêng trong commit `f7c12cc`, trước commit có kết quả; hai commit lên GitHub cùng một lần, nên người ngoài kiểm được thứ tự, không kiểm được giờ. Bảng: `round18_repeated_minutes.csv` (bốn tổ), `round18_repeated_minutes_urban.csv` (trại mới), điểm từng bản ghi: `round18_repeated_minutes_urban_scores.csv`.

**Lỗi là gì.** Một bản ghi theo giờ của SBCM dài khoảng 304 giây, được cắt thành các tệp 60 giây. Tệp cuối chỉ còn 4,2 giây và bị lặp lại cho đủ một phút. Sóng âm của 1.135 trong 7.100 phút lặp lại đúng sau 4,224 giây. Mã của nhóm không lặp tín hiệu ở đâu cả, nên lỗi đến từ bộ dữ liệu.

**Trên bốn tổ (AUROC của điểm ngày, đã thấy trước khi viết luật nên không quyết định gì).**

| Học trên | Chấm trên | Tổ lạ | Máy ghi lạ | Đợt lạ |
| --- | --- | ---: | ---: | ---: |
| Mọi phút (bản phát hành) | Mọi phút | 0,811 | 0,691 | 0,594 |
| Mọi phút | Bỏ phút lặp | 0,780 | 0,639 | 0,604 |
| Bỏ phút lặp | Mọi phút | 0,900 | 0,733 | 0,567 |
| Bỏ phút lặp | Bỏ phút lặp | 0,896 | 0,731 | 0,558 |

**Ở trại mới (một lần chấm).**

| Phép đo | Học lại, bỏ phút lặp | Mô hình phát hành | Hiệu (khoảng 95%) |
| --- | --- | --- | --- |
| **Cả ba tổ, chấm như sản phẩm** | 0,57 (0,46 đến 0,71) | 0,56 | +0,00 (−0,03 đến +0,03) |
| Trong tổ 3690 | 0,97 (0,90 đến 1,00) | 0,99 | −0,02 (−0,08 đến +0,01) |
| Trong tổ 3693 | 0,32 (0,12 đến 0,65) | 0,27 | +0,04 (−0,03 đến +0,14) |
| Trung bình trong tổ | 0,49 | 0,47 | +0,02 |

**Đọc kết quả.**

1. Theo luật ghi trước (nhánh C3): phép đo này chưa cho biết được. Khoảng của số chính vẫn trùm qua 0,5.
2. Tăng 0,09 trên bốn tổ mà không tăng gì ở Montréal. Đây là lần thứ hai (sau vòng 17) số đẹp trên bốn tổ không mang ra ngoài được.
3. Con số 0,81 đã công bố được giữ nguyên: nó là điểm của đúng mô hình đang phát hành, trên đúng dữ liệu đã dùng. Bỏ các phút lặp lúc chấm thì mô hình đó đạt 0,78, nằm trong khoảng 0,70 đến 0,91.
4. Lần học lại sau, khi có thêm sự kiện mới, phải bỏ các phút này trước (quy tắc 47).

## Vòng 17 (lần 41), 25/12/2026: đem ứng viên sáng nhất ra trại mới

> **Mục tiêu:** biết mô hình trông đẹp nhất trên bốn tổ (tìm thấy ở lần 40) có thật sự tốt hơn không.\
> **Điểm nhấn:** 0,84 trên bốn tổ, chỉ còn **0,47** ở Montréal. Đóng ứng viên theo luật ghi trước.

Tệp: `scripts/experiments/round17_shelf_candidate.py`. Bảng: `round17_shelf_candidate.csv`, điểm từng bản ghi: `round17_shelf_candidate_scores.csv`. Ứng viên là biểu diễn CNN14 với rừng ngẫu nhiên, đúng công thức đã có trong vườn mô hình. Mọi thứ khác giữ như vòng 15: bản ghi, nhãn, mốc, cách gộp, cách lấy khoảng.

| Phép đo | Ứng viên | Mô hình phát hành | Hiệu (khoảng 95%) |
| --- | --- | --- | --- |
| **Cả ba tổ, chấm như sản phẩm** | 0,47 (0,36 đến 0,58) | 0,56 | −0,10 (−0,25 đến +0,02) |
| Trong tổ 3690 | 0,57 (0,25 đến 0,85) | 0,99 | −0,42 (−0,74 đến −0,14) |
| Trong tổ 3693 | 0,37 (0,15 đến 0,68) | 0,27 | +0,10 (−0,12 đến +0,32) |
| Trong tổ 6 | 0,01 (0,00 đến 0,04) | 0,14 | −0,14 (−0,51 đến −0,00) |
| Trung bình trong tổ | 0,32 | 0,47 | −0,15 |
| Từng bản ghi, không mốc | 0,51 (0,44 đến 0,59) | 0,50 | +0,01 (−0,05 đến +0,08) |
| Tổ 6 trong tháng 6, mất chúa so với chúa mới | 0,27 (0,20 đến 0,37) | 0,22 | +0,05 (−0,01 đến +0,12) |

**Luật ghi trước khi chấm.** Đáng một vòng xác nhận nếu khoảng của số chính nằm trên 0,5, trung bình trong tổ trên 0,5, và hơn mô hình phát hành trên 0,03. Đóng nếu dưới 0,5 hoặc thua mô hình phát hành. Trong mọi trường hợp, sản phẩm không đổi (quy tắc 40).

**Đọc kết quả.**

1. Số chính dưới 0,5 và dưới mô hình phát hành: đóng. Khoảng của hiệu còn trùm qua 0, nên chưa nói được nó tệ hơn hẳn; điều nói được là lợi thế trên bốn tổ không còn.
2. Mức hơn 0,20 khi giấu cả đợt ở bốn tổ California không báo trước được gì về Montréal. Đây là lý do nhóm không chọn thêm mô hình trên bốn tổ này (quy tắc 45).
3. Cả hai mô hình đều xếp ngược ở tổ 6 trong tháng 6, nên đổi mô hình không sửa được lỗi này.
4. Luật được viết trước khi chấm nhưng đẩy lên GitHub cùng lúc với kết quả, nên người ngoài không kiểm được thứ tự.

Lần chạy đầu cho 0,463 vì thiếu 39 bản ghi ngày 11/7 trong cửa sổ 24 giờ của tổ 6 và tính cửa sổ dài thêm một bản ghi. Phép kiểm "trả lại số của vòng 15" bắt được lỗi này; sửa xong là 0,467. Luật không đổi.

## Đọc lại cả vườn mô hình (lần 40), 25/12/2026

> **Mục tiêu:** chấm cả 15 mô hình bằng cùng thước đo của sản phẩm, để không ai hỏi "còn mô hình kia thì sao".\
> **Điểm nhấn:** câu yếu nhất của mọi mô hình đều không quá 0,61. Năm mô hình học từ màu âm nghe ra mùa (0,79 đến 0,97) nhiều hơn nghe ra ong chúa.

Tệp: `scripts/experiments/season_check.py`, chỉ đọc lại dự đoán đã lưu. Bảng: `season_check.csv`. AUROC của điểm ngày, mốc riêng của tổ. *Câu yếu nhất* là số thấp nhất giữa mất chúa và hồi phục trên cả ba phép thử. *Kiểm mùa* so đầu mùa với cuối mùa, đều yên ổn, trên tổ lạ: lý tưởng là 0,50.

| Mô hình | Tổ lạ | Máy ghi lạ | Đợt lạ | Câu yếu nhất | Kiểm mùa |
| --- | --- | --- | --- | --- | --- |
| CNN14, XGBoost | 0,72 | 0,65 | 0,72 | 0,61 | 0,58 |
| CNN14, hồi quy logistic | 0,63 | 0,64 | 0,70 | 0,61 | 0,37 |
| CNN14, LightGBM | 0,73 | 0,60 | 0,72 | 0,60 | 0,59 |
| CNN14, rừng ngẫu nhiên | 0,84 | 0,77 | 0,80 | 0,59 | 0,55 |
| **Mô hình phát hành** | 0,81 | 0,69 | 0,59 | 0,58 | 0,64 |
| Dao động, LightGBM | 0,74 | 0,66 | 0,54 | 0,52 | 0,51 |
| Dao động, rừng ngẫu nhiên | 0,70 | 0,63 | 0,77 | 0,51 | 0,52 |
| CNN14, SVM | 0,65 | 0,63 | 0,64 | 0,50 | 0,53 |
| Dao động, XGBoost | 0,71 | 0,64 | 0,55 | 0,49 | 0,50 |
| Dao động, hồi quy logistic | 0,77 | 0,71 | 0,49 | 0,48 | 0,68 |
| Dao động, SVM | 0,80 | 0,58 | 0,59 | 0,48 | 0,75 |
| Màu âm, hồi quy logistic | 0,63 | 0,55 | 0,57 | 0,24 | 0,79 |
| Màu âm, LightGBM | 0,84 | 0,27 | 0,80 | 0,19 | 0,97 |
| Màu âm, rừng ngẫu nhiên | 0,84 | 0,24 | 0,85 | 0,19 | 0,83 |
| Màu âm, SVM | 0,59 | 0,30 | 0,62 | 0,18 | 0,86 |
| Màu âm, XGBoost | 0,85 | 0,24 | 0,79 | 0,13 | 0,97 |

Vì sao trước đây bỏ sót: lần 5 và 10 chấm từng bản ghi, không mốc. Theo cách đó CNN14 với rừng ngẫu nhiên chỉ đạt 0,44 trên tổ lạ. Bảng công bố cũng chỉ có CNN14 với LightGBM.

## Vòng 16 (lần 39), 25/12/2026: cột chỉ chứa nhiễu làm tròn

> **Mục tiêu:** đo ảnh hưởng của một cột đặc trưng đúng ra phải bằng 0 (quy tắc 44).\
> **Điểm nhấn:** nhiều nhất 0,012, dưới mức nhiễu. Không đổi mô hình.

Tệp: `scripts/experiments/round16_noise_column.py`. Bảng: `round16_noise_column.csv`. Học lại công thức phát hành trên ba phép thử, bỏ cột `spread:mfcc_mean_0`.

| Thiết lập | Tổ lạ | Máy ghi lạ | Đợt lạ |
| --- | --- | --- | --- |
| Đang phát hành, 522 cột | 0,811 | 0,691 | 0,594 |
| Bỏ cột nhiễu, 521 cột | 0,821 | 0,698 | 0,594 |
| Đang phát hành, đặc trưng làm tròn xuống 16 bit | 0,814 | 0,703 | 0,589 |

Dòng cuối là thước đo của nhiễu: chỉ làm tròn số, không liên quan gì tới ong, đã làm điểm đổi ngang với việc bỏ cột. Cột này cũng là nguồn duy nhất làm bản chạy trong trình duyệt lệch với bản Python (nhiều nhất 0,007 xác suất). Nó sẽ được bỏ ở phiên bản đặc trưng sau.

## Vòng 15 (lần 38), 14 đến 25/12/2026: mô hình phát hành ở trại mới

> **Mục tiêu:** đo lần đầu câu "dùng được ở trại khác, máy ghi khác không".\
> **Điểm nhấn:** AUROC **0,56**, khoảng 0,45 đến 0,73. Theo luật ghi trước: phép đo chưa cho biết được.

Tệp: `scripts/experiments/round15_urban.py`, tải bằng `urban_fetch.py`. Bảng: `round15_urban_summary.csv`, `round15_urban_days.csv`, `round15_urban_recordings.csv`, `round15_urban_loudness.csv`. Dữ liệu: UrBAN 2022, Montréal, CC BY 4.0, ba tổ 6, 3690, 3693; giây 30 đến 90 của mỗi bản ghi; 1.623 bản ghi, 1.394 có tiếng ong, 1.315 được chấm (449 lúc mất chúa, 866 lúc yên ổn).

**Luật có trước kết quả.** Luật ở [`a628215`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/a628215) (21:46 ngày 14/12), bổ sung phạm vi dữ liệu ở [`4711ecf`](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/commit/4711ecf) (22:02). Điểm được tính xong lúc 22:07.

| Phép đo | AUROC (khoảng 95%) | Cần biết |
| --- | --- | --- |
| **Cả ba tổ, chấm như sản phẩm** (số chính) | 0,56 (0,45 đến 0,73) | Khoảng trùm qua 0,5 |
| Trong tổ 3690 | 0,99 (0,96 đến 1,00) | p dịch thời gian 0,002. Mất chúa trùng tháng 6, có chúa trùng tháng 7 |
| Trong tổ 3693 | 0,27 (0,11 đến 0,57) | p 0,83. Ngược chiều; 66% bản ghi tháng 6 bị coi là không có tiếng ong |
| Trong tổ 6 | 0,14 (0,00 đến 0,54) | p 0,87. Ngược chiều |
| Trung bình trong ba tổ | 0,47 | Không gộp p: cả ba tổ cùng mất chúa một đợt vào tháng 6 |
| Từng bản ghi, không mốc | 0,50 (0,45 đến 0,57) | Cách chấm của các bài báo; bài lớn nhất đạt 0,63 |
| Tổ 6 trong tháng 6, mất chúa so với chúa mới | 0,22 (0,16 đến 0,29) | Cặp duy nhất trong cùng một tháng; ngược chiều |
| Tổ 6 trong tháng 7, ngày 4/7 so với ngày 12/7 | không tính được | Ngày 4/7 chỉ có 7 bản ghi, đều nằm trong mốc |
| Số chính, giữ cả bản ghi "không có tiếng ong" | 0,47 (0,34 đến 0,60) |  |

**Đọc kết quả theo luật.**

1. R2 (được nói "xếp đúng chiều ở trại mới"): không đạt. Khoảng của số chính trùm qua 0,5, và tổ 6 trong tháng 6 xếp ngược.
2. R3 (được nói "ngang mức đã công bố"): không đạt. Từng bản ghi 0,50, bài lớn nhất 0,63.
3. R4: số chính nằm giữa, nên kết luận là *phép đo chưa cho biết được*.
4. Báo nhầm: trong những ngày có chúa của tổ 3690 và 3693, 20% số bản ghi bị báo động và 49% bị nhắc theo dõi. Phát hiện: tổ 6 ngày 12/7 kết thúc ở mức theo dõi.
5. Bước nhận ra tiếng ong coi 66% bản ghi tháng 6 của tổ 3693 là vắng ong, dù đàn vẫn ở đó (biên bản 7/6 ghi có mũ chúa). Máy ghi mới có thể bị nghe thành "không có ong".

Điều này đổi cái gì: không đổi mô hình (luật R1). README và trang web đặt 0,56 cạnh 0,81.

*Bổ sung ngày 25/12/2026.* Luật R1 buộc báo mọi con số, nhưng bản đầu của mục này thiếu ba thứ: trung bình trong ba tổ, p dịch thời gian của từng tổ, và câu không tính được ở tổ 6. Cả ba vẫn có trong bảng `round15_urban_summary.csv` từ đầu; bảng trên nay đã đủ.

## Vòng 14 (lần 37), 14/12/2026: được phép nói gì từ bốn tổ

> **Mục tiêu:** biết bốn tổ cho phép kết luận tới đâu; không học mô hình nào.\
> **Điểm nhấn:** bốn tổ chỉ là *hai* ngày bắt chúa. Giấu cả đợt thì còn 0,59, p = 0,12: chưa phân biệt được với may rủi.

Script: `scripts/experiments/round14_claims.py` (dưới một phút, chỉ đọc lại dự đoán đã lưu ngày 8/12). Bảng: `reports/tables/round14_claims_placebo.csv`, `round14_claims_composition.csv`, `round14_claims_events.csv`. Luật được ghi vào đầu tệp trước khi tính.

Vì sao: 4 tổ SBCM là hai đợt. S1 và S4 bị lấy chúa cùng một buổi chiều (25/6/2022) và nhận chúa mới cùng một giờ; S3 và S5 cũng vậy (8 và 9/6). Mỗi đợt có một tổ mỗi loại máy ghi. Phép thử "để riêng tổ" đứng sau con số 0,81 vẫn để tổ cùng đợt và tổ cùng loại máy ghi nằm trong lúc học. Phép thử "để riêng cả đợt" đã chạy từ ngày 8/12 (0,594 [0,45; 0,73] gộp, 0,70 trong từng tổ) nhưng chưa từng lên README.

**Kiểm tra giả thời điểm** (luật chính): với mỗi tổ, lấy câu yếu hơn trong hai câu tổ đó có (mất chúa hoặc hồi phục), AUROC trong tổ của điểm sản phẩm; so với mọi cách dịch vòng chuỗi trạng thái dọc theo các giờ của chính tổ đó (giữ nguyên điểm, mốc và việc gộp 24 giờ). Gộp z trong mỗi đợt rồi gộp hai đợt.

| Phép thử | S1 | S3 | S4 | S5 | p một phía, gộp hai đợt |
| --- | --- | --- | --- | --- | --- |
| Để riêng cả đợt | mất chúa 0,389 (p 0,55) | mất chúa 0,621 (0,23) | hồi phục 0,595 (0,26) | hồi phục 0,817 (0,02) | **0,121** |
| Để riêng tổ | 0,715 (0,08) | 0,719 (0,13) | 0,864 (0,04) | 0,861 (0,04) | **0,017** |
| Để riêng loại máy ghi | 0,586 (0,11) | 0,326 (1,00) | 0,803 (0,04) | 0,819 (0,04) | p = 1,00 (suy biến) |

Ở phép thử máy ghi, S3 thấp hơn mọi lần dịch (p = 1), nên z của nó là âm vô cùng và cách gộp đã ghi trước cho p = 1,00, một số suy biến không đọc được; ghi nguyên như vậy, không sửa cách gộp sau khi đã thấy.

**Bảng A, điểm trong tổ theo thứ có trong lúc học** (đọc lại `ml_hives.csv`, mỗi dòng là trung bình 4 tổ đem chấm; cột mất chúa và hồi phục là 3 tổ có câu đó):

| Lúc học có | Mọi vấn đề | Mất chúa | Hồi phục |
| --- | --- | --- | --- |
| Tổ không liên quan | 0,633 | 0,514 | 0,747 |
| Tổ cùng đợt | 0,565 | 0,736 | 0,552 |
| Tổ cùng loại máy ghi | 0,700 | 0,888 | 0,614 |
| Cùng đợt + không liên quan (để riêng máy ghi) | 0,664 | 0,629 | 0,783 |
| Cùng máy ghi + không liên quan (để riêng đợt) | 0,701 | 0,666 | 0,749 |
| Cùng đợt + cùng máy ghi | **0,854** | 0,956 | 0,818 |
| Cả ba (để riêng tổ, số của README) | 0,805 | 0,811 | 0,835 |

Thêm một tổ vào lúc học, giữ nguyên phần còn lại: tổ cùng loại máy ghi +0,17 (11 trên 12 lần tăng), tổ cùng đợt +0,10 (9 trên 12), tổ không liên quan +0,02 (4 trên 12).

**Ba lần mất chúa đo được độ trễ** (S5 chỉ có 2 giờ trước khi mất chúa, đều là mốc, nên không đo được), ngưỡng "theo dõi" đặt như sản phẩm (80% giờ yên ổn của các tổ khác không bị nhắc):

| Phép thử | S1 | S3 | S4 |
| --- | --- | --- | --- |
| Để riêng cả đợt | không bắt trong 96 giờ | 29,9 giờ | 5,9 giờ |
| Để riêng tổ | 48,2 giờ, nhưng mức theo dõi đã bật ở 21% số giờ trước khi mất chúa | 18,3 giờ, đã bật ở 46% số giờ trước | 3,9 giờ |

### Đọc kết quả (theo luật đã ghi)

1. **R2: để riêng cả đợt, p = 0,121 > 0,10.** Trên dữ liệu này, khi tổ cùng ngày bị lấy chúa không có trong lúc học, kết quả chưa phân biệt được với may rủi. README phải nói đúng câu đó cạnh 0,81. Khi có tổ cùng đợt trong lúc học, p = 0,017: điểm bám giờ thật của sự kiện hơn phần lớn các lần dịch. Nhưng phép dịch vòng không loại được một xu hướng chậm ở S3 và S5, vì mỗi tổ chỉ có một câu: một điểm chỉ tăng dần theo giờ đã cho S3 p = 0,006, một điểm chỉ giảm dần cho S5 p = 0,01. Riêng đợt S1 và S4, nơi xu hướng cho p = 1, chỉ được p khoảng 0,06. Tổ cùng ngày trong lúc học cũng có thể dạy mô hình chính ngày đó. Luật ghi trước không có cách đọc cho số này.
2. **"Thêm tổ thì tăng" là thêm tổ giống tổ đem chấm.** Đường 1 tổ 0,63, 2 tổ 0,74, 3 tổ 0,80 phần lớn là tổ cùng máy ghi và tổ cùng đợt; tổ không liên quan gần như không thêm gì, và có tổ cùng đợt + cùng máy ghi thì hai tổ đã được 0,854, hơn cả ba tổ. Một tổ ở trại khác, máy khác là "tổ không liên quan".
3. **Với 4 tổ, không phép thử dấu hay hoán vị nào phân xử được hai mô hình ở mức 0,10.** Câu mất chúa có ở 3 tổ: phép thử theo tổ nhỏ nhất có thể là (1/2)³ = 0,125; theo ngày lấy chúa là 0,25. Đơn vị độc lập là 2 ngày lấy chúa, không phải 61 ngày-tổ.
4. **Bảng cảnh báo trong README cần sửa:** S5 "ngay giờ đầu" không phải độ trễ (S5 mất chúa từ trước giờ chấm đầu tiên); S3 "18 giờ" đi kèm mức theo dõi đã bật gần nửa số giờ trước khi mất chúa.
5. **R3 có hiệu lực từ nay:** không vòng nhận mô hình nào được phân xử bằng SBCM và Bulić cho tới khi có ít nhất 5 lần mất chúa độc lập mới, có ngày (quy tắc 39, 40). Đường nhận mô hình về sau đã ghi sẵn (R4).

Điều này đổi cái gì: không đổi mô hình. README đổi cách báo số chính (R1, R2). Mục tiêu "đạt mốc cao nhất đã công bố" giờ có điều kiện đo được: cần sự kiện mất chúa mới, không cần thêm một công thức nào ([moc_cong_bo.md](moc_cong_bo.md)).

## Vòng 13 (lần 36), 14/12/2026: NU-Hive chấm theo cách các bài báo chấm

> **Mục tiêu:** làm lại mốc "tổ chưa nghe" cao nhất đã công bố (0,91 đến 0,94) trước khi so với nó.\
> **Điểm nhấn:** chưa làm lại được: công thức của bài chỉ cho 0,69 trên bản dữ liệu nhóm có.

Script: `scripts/experiments/round13_published_protocols.py` (lần chạy thứ ba), hai phép kiểm phụ `round13b_controls.py` và `round13c_full_files.py`, đều ghi luật đọc trước khi chạy. Bảng: `reports/tables/round13_published_protocols.csv` (và `_runs.csv`), `round13b_controls.csv`, `round13c_full_files.csv`.

Vì sao: mốc "tổ chưa nghe" cao nhất đã công bố là 0,91 đến 0,94 trên NU-Hive (Nolasco 2019; BioME 2026): học một tổ, chấm tổ kia. NU-Hive chỉ có 2 tổ, mỗi trạng thái của mỗi tổ là một ngày. Hai câu hỏi: công thức của bài có tái lập được số đó trên dữ liệu mình có không; và số đó là "chúa" hay là "ngày".

Hai lần chạy đầu bị bỏ, chưa đọc số nào: lượt soát mã bằng trợ lý AI cho thấy bộ đệm TBON còn giữ các đoạn mà chính kho dữ liệu đánh dấu "không có tiếng ong" (436 trên 2.151 đơn vị, 38% lớp có chúa của N3 ngày 20/7), và cột MFCC đầu tiên bằng 0 theo cách tính (quy tắc 42, 44). Lần thứ ba chạy trên bộ đệm đã dựng lại.

AUROC (đơn vị 10 giây, trừ khi ghi khác); ba công thức: `motion` (công thức đang xuất), `all` (cả 644 cột, có màu âm), `mfcc_svm` (công thức của bài 2019: SVM trên 19 MFCC trung bình):

| Cách chia | motion | all | mfcc_svm |
| --- | --- | --- | --- |
| 1. Ngẫu nhiên (đoạn của cùng một tệp ở hai phía) | 0,909 | 0,996 | 0,998 |
| 2. Để riêng tệp (cùng tổ, cùng ngày ở hai phía) | 0,896 | 0,993 | 0,992 |
| 4. Cách chia 2019: học N1, chấm N3 | 0,528 | 0,593 | 0,584 |
| 4. Cách chia 2019: học N3, chấm N1 | 0,449 | 0,540 | 0,646 |
| 13b: cách chia 2019, chấm theo tệp, trung bình hai chiều (1 phút mỗi tệp) | 0,479 | | 0,632 |
| 13c: như trên, cả tệp 10 phút (SVM: một dòng mỗi tệp, như bài) | 0,483 | | 0,688 (học N1 chấm N3 0,551; học N3 chấm N1 0,825) |
| 4. Cùng mô hình học N1, chấm các lát ngày khác của N3 | 0,271 | 0,229 | 0,288 |
| ... chỉ chiều 12/7 so với sáng 20/7 | 0,026 | 0,000 | 0,112 |
| ... chỉ sáng 15/7 so với sáng 20/7 (cùng giờ) | 0,661 | 0,594 | 0,570 |
| 5. Học NU-Hive, chấm OSBH (mỗi tổ một trạng thái) | 0,393 | 0,459 | 0,741 |
| 5. Học OSBH (mỗi tổ một trạng thái), chấm NU-Hive | 0,550 | 0,466 | 0,660 |
| 6. Học 4 tổ SBCM, chấm NU-Hive | 0,461 | 0,377 | 0,638 |

Lớp "có chúa" của các lát ngày khác chỉ có 2 tệp (52 đơn vị). Ba hạt giống chỉ đổi rừng ngẫu nhiên, nên độ chênh giữa chúng (0 đến 0,07) không phải độ chính xác.

Phép kiểm phụ 13b, phần B: cùng tổ N1, cùng 17 tệp, cùng giờ, chỉ khác loại đơn vị (phút cố định của tệp so với đoạn được đánh dấu có tiếng ong), mô hình học N3. SVM 0,678 so với 0,848; motion 0,680 so với 0,642, nhưng điểm dịch 0,94 đến 1,07 độ lệch chuẩn. Cả hai vượt ngưỡng đã ghi (chênh 0,10 hoặc dịch 0,5 độ lệch chuẩn).

### Đọc kết quả (theo luật đã ghi)

1. **Chia ngẫu nhiên hay theo tệp, mọi công thức đều 0,90 đến 1,00**, kể cả công thức của sản phẩm. Đó là mức 99% của Bee Together và các kho mã khác: tái lập được, và không nói gì về tổ mới.
2. **Cách chia 2019: chưa tái lập được.** Với bộ đệm 1 phút mỗi tệp, công thức của bài cho 0,58 và 0,65 theo đơn vị, 0,63 theo tệp (13b). Dựng lại trên cả tệp 10 phút, mỗi tệp một dòng như bài (13c): 0,551 và 0,825, trung bình 0,688, dưới ngưỡng 0,75 đã ghi trước. Hai chiều lệch nhau 0,27, đúng kiểu một con số đứng trên hai tổ. Lý do có thể: đoạn 8 kHz (bài dùng dải tần rộng hơn), đoạn đã chuẩn hóa công suất (mất mức âm lượng), cài đặt MFCC; chưa kiểm cái nào. Công thức của sản phẩm cho 0,48 theo cả hai cách: không học được chúa từ một tổ NU-Hive để chấm tổ kia.
3. **Giờ trong ngày lấn át mọi thứ ở các lát ngày khác.** Chiều 12/7 so với sáng 20/7 cho 0,00 đến 0,23 ở mọi cách học và mọi công thức, tức là ngược hẳn; sáng 15/7 so với sáng 20/7 cho 0,57 đến 0,92 khi học trên NU-Hive (cách chia 3 và 4) và 0,42 đến 0,44 khi học trên SBCM. Thêm vào đó, loại đơn vị tự nó đã làm điểm dịch (13b). Theo luật ghi trước, các hàng này không tách được ngày khỏi giờ và loại đơn vị, nên vòng này không trả lời được 0,91 của bài là "chúa" hay "ngày".
4. **Công thức của sản phẩm, học trên 4 tổ SBCM, chấm từng đơn vị NU-Hive: 0,46.** Ở đây không có mốc riêng của tổ: mỗi trạng thái là một ngày riêng, 12 giờ đầu chỉ có một trạng thái. Đây đúng là trường hợp sản phẩm không làm được, và README đã ghi giới hạn đó (cần mốc của chính tổ).
5. **Cách chia 5 đo tên tổ nhiều như đo chúa:** ở OSBH mỗi tổ chỉ có một trạng thái. 0,741 của SVM ở đó không phải bằng chứng.

Điều này đổi cái gì: không đổi mô hình. Mốc 0,91 đến 0,94 trên NU-Hive chưa so được với Nghe Tổ, vì ngay công thức của bài cũng không cho lại số đó trên kho Bee Together (đoạn 2 giây đã chuẩn hóa công suất, 8 kHz). Muốn so đúng cần âm thanh gốc của NU-Hive (Zenodo, CC BY 4.0), chưa tải; ngay cả khi tái lập được, đó vẫn là 2 tổ, 4 ngày.

## Vòng 12 (lần 35), 14/12/2026: đo sức phân xử của hai bộ chấm

> **Mục tiêu:** trước khi xét thêm ứng viên, đo xem bộ chấm phân biệt được chênh lệch cỡ nào.\
> **Điểm nhấn:** bốn tổ chỉ thấy được mức tăng cỡ 0,15. Trại Bulić không phân xử được giữa hai mô hình.

Script: `scripts/experiments/round12_referee.py` (phần A đến D, khoảng 10 phút). Bảng: `reports/tables/round12_referee_sbcm.csv`, `round12_referee_bulic.csv`, `round12_referee_nuhive_days.csv`, `round12_referee_nuhive_pairs.csv`, `round12_referee_scoring_ladder.csv`, `round12_referee_ladder_intervals.csv`, `round12_referee_per_hive.csv`. Ba lượt soát mã độc lập bằng trợ lý AI đọc lại tệp và bảng; những gì tìm ra đã sửa và chạy lại trước khi ghi các số dưới đây (ghi ở đầu tệp script, hai mục sau lần soát mã: khoảng ở A chỉ là cận dưới, cột nhiễu ở B và phép thử ghi trước ở B yếu vì cặp phiên 8 và 9 đổi vị trí).

Vì sao: vòng 7 đến 11 đều do hai bộ chấm quyết định, SBCM (để riêng tổ, để riêng máy ghi) và trại Bulić. Trước khi xét thêm ứng viên nào, đo xem hai bộ chấm phân biệt được chênh lệch cỡ nào. Cách dùng các con số được ghi trong đầu tệp trước khi chạy.

**A. SBCM, công thức đang xuất, chấm như sản phẩm, lấy mẫu lại 61 ngày-tổ 2.000 lần:**

| Phép thử | Câu hỏi | AUROC | Khoảng 95% | Độ lệch chuẩn |
| --- | --- | --- | --- | --- |
| Tổ chưa nghe | Mọi vấn đề | 0,816 | 0,70 đến 0,91 | 0,053 |
| | Mất chúa | 0,781 | 0,61 đến 0,93 | 0,085 |
| | Hồi phục | 0,823 | 0,70 đến 0,92 | 0,057 |
| | Câu yếu nhất | 0,781 | 0,60 đến 0,88 | 0,073 |
| Máy ghi chưa nghe | Mọi vấn đề | 0,696 | 0,56 đến 0,81 | 0,064 |
| | Mất chúa | 0,605 | 0,33 đến 0,83 | 0,128 |
| | Hồi phục | 0,716 | 0,57 đến 0,84 | 0,069 |
| | Câu yếu nhất | 0,605 | 0,33 đến 0,77 | 0,113 |

Khoảng này chỉ là cận dưới của độ bất định: nó lấy mẫu lại ngày, không lấy mẫu lại tổ, máy ghi, lần học lại hay việc đã chọn công thức trên chính 4 tổ này, và các giờ trong một tổ không độc lập (gộp 24 giờ, mỗi tổ một lần mất chúa, hai tổ cùng đợt bị lấy chúa cùng giờ). Câu mất chúa đứng trên 9 ngày-tổ có chúa và 21 ngày-tổ mất chúa.

Chênh lệch giữa hai mô hình trên máy lạ có độ lệch chuẩn khoảng 0,07 (vòng 8 và 10). Với luật "hơn trong 90% lần lấy mẫu lại", mức tăng quan sát phải từ khoảng +0,09 mới qua, và mức tăng thật phải cỡ +0,15 mới qua được bốn lần trong năm. Vòng 10 (+0,095, 82%) nằm đúng ở mép đó.

**B. Bulić, mô hình đang xuất, từng cặp phiên trong cùng một tổ và một máy ghi:**

| Cặp | Cách nhau | Vị trí theo bảng phiên | Số tệp | AUROC "phiên mất chúa cao hơn" | Nhiễu (độ lệch chuẩn khi không có gì) |
| --- | --- | --- | --- | --- | --- |
| Tổ 1, máy 2: phiên 14 (mất chúa) và 8 (có chúa) | 29 phút | cùng | 17 và 17 | 0,730 | 0,100 |
| Tổ 1, máy 3: phiên 7 (có chúa) và 13 (mất chúa) | 15 phút | cùng | 11 và 19 | 0,636 | 0,111 |
| Tổ 1, máy 2: phiên 14 (mất chúa) và 9 (có chúa) | 48 phút | khác | 17 và 15 | 0,439 | 0,104 |
| Tổ 2, máy 1: phiên 12 (mất chúa) và 6 (có chúa) | 32 phút | khác | 18 và 42 | 0,754 | 0,082 |
| | | | | **AUROC "phiên sau cao hơn", cùng trạng thái** | |
| Tổ 1, máy 2: phiên 8 và 9, cùng có chúa | 20 phút | khác | 17 và 15 | **0,874** | 0,104 |
| Tổ 4, máy 2: phiên 3 và 4, cùng có chúa | 48 phút | khác | 21 và 53 | 0,524 | 0,075 |
| Tổ 4, máy 3: phiên 10 và 11, cùng mất chúa | 21 phút | cùng | 10 và 12 | 0,425 | 0,126 |

Cột nhiễu là độ lệch chuẩn của một AUROC khi không có khác biệt nào và các tệp độc lập; các tệp của một phiên thì không độc lập, nên nhiễu thật lớn hơn. Đọc như vậy:

- Chỉ hai cặp so sạch (cùng tổ, cùng máy, cùng vị trí, khác trạng thái): 0,730 và 0,636, đúng chiều, cách 0,5 khoảng 1,2 đến 2,3 lần nhiễu.
- Khi máy ghi chuyển sang vị trí kia mà trạng thái không đổi (phiên 8 và 9), điểm tách 0,874, khoảng 3,6 lần nhiễu. Vị trí đặt tổ làm điểm dịch mạnh hơn trạng thái chúa, và hai cặp khác trạng thái còn lại đều đổi vị trí. Nhưng đây là một quan sát, không phải phép đo nhiễu: phiên 8 và 9 cùng nhóm ba phiên (tổ 1, máy 2) với cặp sạch 0,730, và cặp cùng trạng thái sạch duy nhất (phiên 10 và 11, cùng vị trí) là 0,425, trong nhiễu. Hai nhóm của tổ 4 chỉ có một trạng thái nên không vào điểm 0,66.
- Với hai cặp sạch, mỗi cặp nhiễu khoảng ±0,1, số trung bình của Bulić có nhiễu cỡ ±0,07 trước cả tương quan trong phiên. Nhiễu của hiệu hai mô hình chấm trên cùng tệp thì chưa đo, và vị trí, máy ghi đi cùng nhãn. Vì vậy không chênh lệch nào mà vòng 7 đến 11 đọc trên Bulić (0,008 đến 0,14) là bằng chứng mô hình này phát hiện mất chúa tốt hơn mô hình kia.

Đọc lại bảng phiên của chính bộ dữ liệu (`data/raw/bulic/README.md`) còn thấy thêm:

- Mỗi tổ được chia đôi, một nửa giữ chúa; tài liệu không ghi ngày chia, nên không biết nửa mất chúa đã mất chúa bao lâu khi ghi. Mọi phiên nằm gọn trong hai buổi sáng.
- 79% số tệp của máy esp32-03 là phiên mất chúa; ở hai máy kia 13 đến 14%.
- Cột "vị trí" không đọc được thành một nửa tổ cố định: ở tổ 1 và tổ 4, cùng một vị trí mang cả hai trạng thái trong cùng buổi sáng (tổ 1 "bên trong": có chúa lúc 8:49, mất chúa lúc 9:04, có chúa lúc 9:28).

**C. NU-Hive và các lát ngày TBON, chấm bằng công thức học trên 4 tổ SBCM (thiết lập norm2; chạy lại sau khi bỏ các đoạn "không có tiếng ong" khỏi TBON, xem quy tắc 42):** AUROC giữa các đơn vị trong từng tổ: N1 0,577 (đúng chiều), N3 0,314 (ngược chiều); trung bình hai tổ 0,446. Tổ N3 có hai ngày trọn (14/7 mất chúa, 28/7 có chúa, cả ngày, thư mục NUHIVE) và ba lát vài giờ (12/7 15 đến 17 giờ và 15/7 6 đến 7 giờ mất chúa; 20/7 hai tệp lúc 6 giờ có chúa, thư mục TBON). Điểm trung bình đi theo lịch chứ không theo chúa: 12/7 0,592; 14/7 0,678; 15/7 0,712; 20/7 0,740; 28/7 0,731. Cặp cùng giờ trong ngày (15/7 và 20/7, đều sáng sớm) 0,421; cặp hai ngày trọn (14/7 và 28/7) 0,340; cả sáu cặp của N3 ngược chiều. Sáu cặp đó là một lưới 3 × 2 của một tổ, không phải sáu bằng chứng. Trước khi bỏ đoạn không có tiếng ong, sáu cặp là 0,20 đến 0,44; kết luận không đổi.

**D. Cùng một bộ dự đoán, bốn cách chấm** (thêm sau khi đọc A đến C, chỉ để mô tả):

| Cách chấm | Tổ chưa nghe | Máy ghi chưa nghe |
| --- | --- | --- |
| Từng đoạn 1 phút, một ngưỡng cho mọi tổ | 0,574 | 0,593 |
| Từng bản ghi một giờ | 0,601 | 0,637 |
| Trừ mốc 12 giờ đầu của chính tổ | 0,662 | 0,596 |
| Rồi trung bình 24 giờ (sản phẩm) | **0,816** | **0,696** |

Chấm theo dạng của bài "Bee Together" (từng đoạn, ngưỡng 0,5, để riêng từng tổ): độ đúng 56,2 / 63,2 / 29,4 / 56,3% cho S1 / S3 / S4 / S5, trong khi một đáp án cho cả tổ đã được 73,6 / 65,2 / 76,7 / 72,1%.

### Đọc kết quả

1. **SBCM đo được, nhưng thô.** Khoảng tin cậy của số chính rộng khoảng ±0,1. Với 4 tổ, mỗi tổ một lần mất chúa, không vòng nào có thể chứng nhận một mức tăng vừa phải. Thêm hạt giống không làm hẹp lại; chỉ thêm tổ và thêm ngày làm được.
2. **Bulić không phân xử được giữa hai mô hình.** Phép thử ghi trước (một cặp cùng trạng thái xa 0,5 bằng trung bình các cặp khác trạng thái) có kích hoạt, nhưng một lượt soát mã chỉ ra nó yếu: khoảng cách tới 0,5 luôn dương kể cả khi không có gì, và cặp kích hoạt nó (phiên 8 và 9) còn đổi vị trí, nên không phải cặp cùng trạng thái sạch. Kết luận đứng trên cả bảng: chỉ hai cặp so sạch, nhiễu mỗi cặp ±0,1, vị trí và máy ghi đi cùng nhãn, không rõ đàn đã mất chúa bao lâu, bảng phiên mâu thuẫn. Hai cặp sạch đều đúng chiều, nên mô hình không sụp ở máy ghi ESP32; nhưng 0,66 không đo được nó phát hiện mất chúa tốt đến đâu. Bulić chỉ còn là phép thử khói (quy tắc 35).
3. **Hệ quả cho các vòng trước:** quyết định của vòng 8 và 10 vẫn đúng (không nhận gì), nhưng câu giải thích "hỏng ở trại ngoài" trong quy tắc 26, 27, 32 chỉ còn là quan sát. Phương án phụ NS2 của vòng 11 (+0,045 trên Bulić) cũng nằm trong nhiễu này.
4. **Số của sản phẩm và số của bài báo là hai bài toán khác nhau** (quy tắc 37). Ở phép thử để riêng tổ, phần lớn điểm của sản phẩm đến từ mốc riêng của tổ và việc gộp 24 giờ (0,601 lên 0,662 rồi 0,816), không đến từ việc nghe một bản ghi lẻ; ở phép thử máy ghi, trừ mốc làm điểm giảm (0,637 xuống 0,596) và chỉ việc gộp 24 giờ đưa lên 0,696.
5. **Mô hình học trên SBCM không mang sang NU-Hive**: nó xếp các ngày của N3 theo lịch. Đây là cùng một dấu hiệu "bẫy mùa" của quy tắc 2, thấy ở một bộ dữ liệu khác.

Điều này đổi cái gì: không đổi mô hình. Đổi cách báo số: README ghi khoảng tin cậy cạnh số chính, ghi rõ 0,66 ở Bulić không phải bằng chứng, và so với bài báo bằng đúng cách chấm của họ ([moc_cong_bo.md](moc_cong_bo.md)).

## Vòng 11 (lần 34), 14/12/2026: học trò ồn trên tổ của máy ghi khác

> **Mục tiêu:** xem bản ghi không nhãn của trại khác có dạy được mô hình không.\
> **Điểm nhấn:** không đạt. Nhãn mô hình tự chấm chỉ đúng 48,6%, ngang tung đồng xu, nên không có gì để học.

Script: `scripts/experiments/round11_noisy_student.py` (57 phút). Bảng: `reports/tables/round11_noisy_student.csv`, `round11_noisy_student_runs.csv`. Đây là ý 5 trong hàng chờ, học từ Xie và cộng sự 2020 và các đội thắng BirdCLEF (tài liệu mục 2, 8, 9).

Cách làm: thầy là công thức đang xuất, học trên 4 tổ SBCM. Thầy chấm nhãn cho 3.450 đơn vị 10 giây của hai tổ NU-Hive (máy ghi khác, CC BY 4.0); nhãn thật của NU-Hive không dùng để học. Trò học trên SBCM cộng các nhãn đó (NS). Phương án phụ NS2 làm thêm một lượt với NS làm thầy. Mọi thứ ở thiết lập "norm2", đơn vị 10 giây, ba hạt giống.

| Luật đặt trước cho NS | Thầy T0 | NS (chính) | NS2 (phụ) |
| --- | --- | --- | --- |
| 1. Bulić hơn ít nhất 0,03 | 0,669 | 0,681: **hỏng** | 0,714: đạt |
| 2. Ít nhất 2 trong 3 nhóm Bulić không tụt quá 0,02 | 0,647 / 0,498 / 0,862 | 0,626 / 0,501 / 0,916: đạt | 0,640 / 0,557 / 0,945: đạt |
| 3. Trung bình 4 tổ SBCM để riêng không tụt quá 0,01 | 0,566 | 0,570: đạt | 0,580: đạt |

Nhãn thầy chấm cho NU-Hive, so với nhãn thật để riêng: đúng 48,6% (NS) và 49,6% (NS2), tức là ngang tung đồng xu; thầy gọi "có vấn đề" cho 78% rồi 88% số đơn vị.

### Đọc kết quả

1. **Phương án chính không đạt**: +0,012, dưới ngưỡng 0,03 và dưới mức nhiễu đã biết (quy tắc 4).
2. **NS2 vượt cả ba điều kiện nhưng là phương án phụ** (quy tắc 18): chỉ là tín hiệu, không được nhận. Và mức tăng +0,045 của nó nằm gần hết trong một nhóm (B2 với máy esp32-01: 0,862 lên 0,945).
3. **Thầy đoán mò trên NU-Hive (48,6%) thì trò không học được gì về ong chúa từ đó.** Nếu trò có khác thầy thì nhiều khả năng là do cách chuẩn hóa và trọng số giữa các tổ đổi đi khi thêm 3.450 đơn vị của một máy ghi khác (giả thuyết, chưa đo), không phải do kiến thức mới.
4. **Vòng 12 ngay sau đó đo được rằng Bulić không phân xử nổi chênh lệch cỡ này** (chỉ hai cặp phiên so sạch, mỗi cặp nhiễu khoảng ±0,1), nên tín hiệu của NS2 không thể xác nhận bằng chính Bulić.

Điều này đổi cái gì: ý 5 đóng lại với dữ liệu hiện có. Nó chỉ mở lại khi có bản ghi không nhãn của tổ khác mà thầy chấm đúng rõ ràng hơn may rủi (kiểm trước, quy tắc 34).

## Vòng 10 (lần 33), 14/12/2026: máy ghi giả lập

> **Mục tiêu:** cho mô hình nghe qua nhiều "micro" giả lập để bớt phụ thuộc máy ghi.\
> **Điểm nhấn:** kết quả gần nhất từ trước tới nay (0,700 so với 0,605) nhưng chỉ qua 4 trong 5 điều kiện. Không nhận.

Script: `scripts/experiments/round10_recorder_aug.py` (16 phút, có GPU để tính lại đặc trưng). Bảng: `reports/tables/round10_recorder_aug.csv`, `round10_recorder_aug_runs.csv`. Đây là ý 4 trong hàng chờ, học từ các hệ thống DCASE (tài liệu mục 7).

Cách làm: mỗi bản ghi của tổ huấn luyện được cho qua hai "máy ghi" ngẫu nhiên (đáp ứng tần số, nhiễu nền 5 đến 30 dB, cắt đỉnh mềm, 8 đến 12 bit), tính lại đặc trưng từ âm thanh, rồi huấn luyện công thức đang xuất trên bản sạch cộng hai bản đó. Chấm luôn trên bản sạch. Không có nhánh nhãn mềm (quy tắc 21, 22).

| Điều kiện đặt trước | C0 đang xuất | Có máy ghi giả lập | Kết quả |
| --- | --- | --- | --- |
| 1. Robust hơn ít nhất 0,03 | 0,605 | 0,700 | Đạt |
| 2. Không tình huống nào tụt quá 0,01 (tổ lạ / máy lạ) | 0,781 / 0,605 | 0,815 / 0,700 | Đạt |
| 3. Bulić không tụt quá 0,01 | 0,660 | 0,652 | Đạt |
| 4. Không tụt quá 0,02 ở ít nhất 2 trong 3 tổ (máy lạ) | S1 0,583; S3 0,333; S4 0,973 | S1 0,697; S3 0,554; S4 0,998 | Đạt |
| 5. Máy lạ: hơn trong ít nhất 90% lần lấy mẫu lại theo ngày | | 82,0%; chênh +0,087 [−0,046; +0,231] | **Hỏng** |

Độ lệch giữa 3 hạt giống: 0,003 đến 0,006. Mô tả thêm: đặc trưng motion lệch 0,36 độ lệch chuẩn khi đổi máy ghi giả lập (không bất biến như tên gọi); mô hình cũ nghe bản thử qua máy giả lập cho tổ lạ 0,809 và máy lạ 0,646, tức là nhiễu thêm vào không làm nó kém đi.

### Đọc kết quả

1. **Đây là lần gần nhất trong 33 lần thử**, và khác vòng 8 ở ba chỗ: không thêm đặc trưng nào, cả ba tổ cùng tăng, trại ngoài không tụt.
2. **Vẫn không nhận, vì hai lý do.** Luật ghi trước đòi 90% và chỉ được 82%. Và ở trại ngoài Bulić, nơi máy ghi lạ thật, không có gì cải thiện (0,652 so với 0,660): thứ được cho là chữa bệnh "máy lạ" lại không giúp ở máy lạ thật.
3. **Khoảng tin cậy rộng là do số ngày ít, không phải do phương pháp.** Thêm bản giả lập hay thêm hạt giống không làm nó hẹp lại; chỉ thêm tổ và thêm ngày mới làm được.
4. Không được chạy lại vòng này với luật nới ra hay với cấu hình chỉnh cho đến khi qua (quy tắc 5, 31).

Điều này đổi cái gì: ý 4 không đóng. Nó là ứng viên đầu tiên đáng chạy lại **khi có thêm tổ**, với đúng luật này.

*Sửa sau vòng 12 (cùng ngày):* lý do thứ hai ở ý 2 không đứng được: 0,652 với 0,660 trên Bulić không nói gì về máy lạ thật, vì bộ này không phân xử được giữa hai mô hình. Lý do còn lại là điều kiện 5, và nó đủ. Khi chạy lại với thêm tổ, điều kiện 3 về Bulić chỉ còn là phép thử khói.

## Vòng 9 (lần 32), 14/12/2026: tổ mất chúa có to hơn không

> **Mục tiêu:** lặp lại một kết quả của bài báo trên 3.285 tổ: tổ mất chúa kêu to hơn 1 đến 3 dB.\
> **Điểm nhấn:** không lặp lại được: 0,505, ngang đoán mò. Chỉ một trong ba tổ to lên.

Script: `scripts/experiments/round9_loudness.py` (vài giây, không huấn luyện gì). Bảng: `reports/tables/round9_loudness.csv`.

Nguồn ý: bài Nectar 2026 (tài liệu mục 12) thấy tổ mất chúa to hơn 1 đến 3 dB. Mình đo độ to của mỗi giờ so với 12 giờ đầu của chính tổ, trung bình 24 giờ, chiều cố định trước (to hơn = báo động). Luật: là tín hiệu nếu số yếu nhất ≥ 0,65 và câu mất chúa trong mọi tổ > 0,55.

| Điểm | Mất chúa | Hồi phục | S1 | S3 | S4 | Chênh dB khi mất chúa (S1 / S3 / S4) |
| --- | --- | --- | --- | --- | --- | --- |
| Độ to chung | 0,505 | 0,647 | 0,508 | 0,760 | 0,690 | −0,16 / +0,99 / +0,20 |
| 6 dải mel thấp nhất | 0,451 | 0,620 | 0,534 | 0,611 | 0,272 | −0,16 / +0,72 / −0,45 |

Kết luận: không mang sang được. Chỉ S3 to lên gần 1 dB; S1 không đổi, S4 dải thấp còn nhỏ đi. Mức 1 đến 3 dB của họ là trung bình trên hàng trăm cặp đã ghép theo cỡ đàn; trong một tổ theo thời gian, độ to còn đổi theo cỡ đàn và thời tiết.

### Kết quả tìm kiếm ngày 14/12 (chi tiết ở tài liệu mục 12 đến 15)

- Không có bộ dữ liệu công khai mới nào theo dõi cùng một tổ qua lúc có chúa và mất chúa.
- Nhóm có 3.285 tổ cũng chỉ đạt 0,63 ở trại chưa nghe và cũng thấy mô hình học sẵn không giúp.
- Việc duy nhất còn mở mà không cần huấn luyện: nhờ người mở trang Kaggle của bộ "with Queen and without Queen" xem có mã tổ và ngày ghi không.

## Vòng 8 (lần 31), 14/12/2026: ghép năm mô hình

> **Mục tiêu:** kiểm con số 0,675 thấy tình cờ ở vòng 7 có thật không.\
> **Điểm nhấn:** không xác nhận được: mức tăng dồn hết vào tổ S3 và chỉ đúng trong 84% số lần lấy mẫu lại (cần 90%).

Script: `scripts/experiments/round8_big_confirm.py` (5 phút). Bảng: `reports/tables/round8_big_confirm.csv`, `round8_big_confirm_runs.csv`, `round8_big_confirm_bootstrap.csv`.

Câu hỏi duy nhất: con số 0,675 thấy tình cờ ở vòng 7 có thật không. Không chưng cất, không chọn lựa. Luật đặt trước: phải đạt cả bốn điều.

| Điều kiện | C0 đang xuất | BIG 5 mô hình | Kết quả |
| --- | --- | --- | --- |
| 1. Robust hơn ít nhất 0,03 (3 hạt giống) | 0,605 | 0,677 | Đạt |
| 2. Không tình huống nào tụt quá 0,01 (tổ lạ / máy lạ) | 0,781 / 0,605 | 0,805 / 0,677 | Đạt |
| 3. Máy lạ: hơn trong ít nhất 90% lần lấy mẫu lại theo ngày | | 83,7%; chênh +0,058 [−0,054; +0,203] | **Hỏng** |
| 4. Trại ngoài Bulić không tụt quá 0,01 | 0,660 | 0,519 | **Hỏng** |

Chỉ để mô tả (không dùng để chọn), robust / Bulić của từng phần: motion logistic 0,541 / 0,650; motion rừng 0,528; motion LightGBM 0,496 / 0,495; CNN14 LightGBM 0,618 / 0,383; CNN14 logistic 0,577 / 0,516; ba mô hình motion 0,563 / 0,588; hai mô hình CNN14 0,624 / 0,409.

Câu mất chúa trong từng tổ (máy lạ): C0 là S1 0,583, S3 0,333, S4 0,973; BIG là S1 0,503, S3 0,673, S4 0,954. Toàn bộ mức tăng đến từ một tổ (S3).

### Bài học

1. **Mức tăng +0,07 trên SBCM là thật về mặt số học nhưng không mang đi được.** Ở trại ngoài, BIG gần như đoán mò (0,519), còn công thức đang xuất giữ 0,660.
2. **CNN14 đảo chiều trên máy ghi ESP32** (0,383 đến 0,409, dưới 0,5). "Máy ghi lạ" trong SBCM chỉ là loại máy thứ hai của cùng một thí nghiệm; nó không đại diện cho máy lạ thật. CNN14 mắc đúng bệnh của họ màu âm (lần 6).
3. **Mức tăng dồn vào một tổ** (S3 từ 0,33 lên 0,67) nên khoảng tin cậy của hiệu trùm qua 0.
4. **Phép thử ở trại ngoài là thứ đã chặn một lần đổi mô hình sai.** Nếu chỉ nhìn SBCM thì BIG đã qua điều kiện 1 và 2.

*Sửa sau vòng 12 (cùng ngày):* ý 4 nói quá. BIG đã hỏng điều kiện 3 ngay trên SBCM (83,7%), nên không cần Bulić cũng không nhận. Và vòng 12 cho thấy Bulić không phân biệt được hai mô hình: chênh 0,660 với 0,519 nằm trong khoảng hai phiên cùng trạng thái có thể lệch nhau. Ý 1 và ý 2 chỉ còn là quan sát.

Hệ quả cho hàng chờ: ý 1, 2, 3 và 6 bên dưới đều dựa vào thầy có CNN14 hoặc biểu diễn học sẵn, nay đóng lại. Còn ý 4 và 5, cả hai đều cần dữ liệu mới.

## Vòng 7 (lần 30), 14/12/2026: chưng cất mô hình

> **Mục tiêu:** dạy mô hình nhỏ bằng nhãn mềm của mô hình lớn hơn.\
> **Điểm nhấn:** cả 8 cách dạy đều thua công thức đang phát hành (tốt nhất 0,581 so với 0,605).

Script: `scripts/experiments/round7_distill.py` (chạy 27 phút, CPU). Bảng: `reports/tables/round7_distill.csv` (tóm tắt), `round7_distill_runs.csv` (từng hạt giống), `round7_distill_teachers.csv` (chất lượng nhãn mềm).

### Luật đặt trước khi chạy

- Trò = công thức đang xuất (motion, logistic C = 0,01 + rừng lá 15), học trên 0,5 × nhãn mềm của thầy + 0,5 × nhãn cứng.
- Hai thầy: `self` (chính công thức đang xuất), `big` (5 mô hình: motion × {logistic, rừng, LightGBM} + CNN14 × {LightGBM, logistic}).
- Bốn kiểu nhãn mềm: `in` (thầy chấm lại thứ đã học), `oof` (thầy chấm tổ thầy chưa nghe), `own` (oof rồi trừ mốc của tổ), `ctx` (oof, trừ mốc, trung bình 24 giờ).
- Chấm như sản phẩm: mốc 12 giờ + trung bình 24 giờ; tổ chưa nghe và máy ghi chưa nghe; số yếu nhất giữa câu mất chúa và câu hồi phục; `robust` = số thấp hơn của hai tình huống; 3 hạt giống.
- Phương án chính `big/ctx` chỉ được nhận nếu robust ≥ đối chứng + 0,03, không tình huống nào tụt quá 0,01, và trại ngoài Bulić không tụt quá 0,01. Bảy phương án còn lại chỉ là phụ.

### Kết quả (AUROC, trung bình 3 hạt giống)

| Mô hình | Tổ lạ: mất chúa | Tổ lạ: hồi phục | Máy lạ: mất chúa | Máy lạ: hồi phục | Robust | So với C0 | Bulić |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **C0 công thức đang xuất** | 0,781 | 0,823 | 0,605 | 0,716 | **0,605** | | 0,661 |
| C1 đường trò, nhãn cứng 2 lớp | 0,746 | 0,816 | 0,553 | 0,753 | 0,553 | −0,052 | 0,643 |
| self/in | 0,763 | 0,818 | 0,554 | 0,757 | 0,554 | −0,051 | 0,658 |
| self/oof | 0,738 | 0,847 | 0,581 | 0,841 | 0,581 | −0,024 | 0,694 |
| self/own | 0,706 | 0,844 | 0,560 | 0,818 | 0,560 | −0,045 | 0,683 |
| self/ctx | 0,752 | 0,823 | 0,555 | 0,783 | 0,555 | −0,050 | 0,654 |
| big/in | 0,769 | 0,821 | 0,559 | 0,763 | 0,559 | −0,046 | 0,652 |
| big/oof | 0,708 | 0,854 | 0,520 | 0,858 | 0,520 | −0,085 | 0,684 |
| big/own | 0,697 | 0,832 | 0,497 | 0,838 | 0,497 | −0,108 | 0,661 |
| **big/ctx (phương án chính)** | 0,757 | 0,807 | 0,548 | 0,802 | 0,548 | **−0,057** | 0,635 |
| Thầy `big` dùng thẳng làm mô hình (1 hạt giống) | 0,803 | 0,797 | 0,675 | 0,726 | 0,675 | +0,070 | chưa đo |

Độ lệch giữa các hạt giống: 0,001 đến 0,014. Đối chứng C0 khớp `reports/final.json` (0,778 và 0,606 ở hạt giống 42).

Quyết định theo luật: **big/ctx thua, giữ mô hình đang xuất.** Không phương án phụ nào vượt ngưỡng.

### Vì sao hỏng

1. **Thầy không biết gì hơn nhãn cứng ở mức đoạn ghi.** Nhãn mềm `oof` chỉ xếp đúng 0,58 đến 0,60 trong tổ thầy chưa nghe; `ctx` 0,72 đến 0,77. Trộn thứ đó vào nhãn là thêm nhiễu, không thêm kiến thức.
2. **Nhãn mềm ngoài tổ đẩy câu hồi phục lên, kéo câu mất chúa xuống.** Máy lạ: hồi phục 0,75 lên 0,84 đến 0,86, mất chúa 0,55 xuống 0,50 đến 0,52. Thầy ở tổ lạ chủ yếu thấy "đầu mùa khác cuối mùa" (bẫy lần 9) và dạy lại đúng cái đó.
3. **Nhãn mềm `in` gần như là nhãn cứng** (xếp đúng 0,95 đến 0,99): trò bằng C1, không học thêm gì.
4. **Đường trò tự nó đã thua 0,05.** Trò học 2 lớp (có vấn đề hay không) và cân lớp bằng trọng số; công thức đang xuất học 3 trạng thái. So với C1, chưng cất chỉ xê dịch trong mức nhiễu ở câu mất chúa. Lần 25 đo ở đơn vị 10 giây thấy 2 lớp và 3 lớp ngang nhau; ở thiết lập sản phẩm thì không ngang.
5. **Trò không lấy được lợi thế của thầy lớn.** Thầy `big` tự nó đạt 0,675 trên máy lạ, trò của nó 0,50 đến 0,56. Lợi thế nằm ở đặc trưng CNN14 mà trò không có.

### Tín hiệu để lại (chưa phải kết quả)

- Thầy `big` dùng thẳng: robust 0,675 so với 0,605. Đây là quan sát ngoài luật, một hạt giống, và cần mạng CNN14 327 MB khi chạy (lần 5 đã bỏ vì lý do này). Muốn dùng phải khai báo một vòng riêng: 3 hạt giống, quy trình lồng nhau, tính đặc trưng CNN14 cho Bulić để chấm trại ngoài.
- `self/oof` cho Bulić 0,694 so với 0,661, nhưng thua trên SBCM. Ba nhóm của Bulić quá ít để tin.

## Hàng chờ ý tưởng

> **Mục tiêu:** giữ lại ý chưa thử, kèm điều kiện trước khi thử.\
> **Điểm nhấn:** bốn trong chín ý đã đóng; năm ý còn lại đều chờ thêm tổ hoặc thêm trại.

| # | Ý tưởng | Từ bài | Điều kiện trước khi thử |
| --- | --- | --- | --- |
| 1 | Xác nhận tập hợp `big` làm mô hình (không chưng cất), rồi mới tính chuyện thu nhỏ | 2 | Khai báo trước; đo riêng từng thành viên chỉ để mô tả, không để chọn; cân nhắc 327 MB **Đã đóng sau vòng 8** |
| 2 | Trò 3 trạng thái: nhãn mềm là phân phối 3 lớp của thầy, để không mất 0,05 của đường 2 lớp | 1 | Chỉ đáng làm nếu ý 1 xác nhận thầy hơn thật **Đã đóng sau vòng 8** |
| 3 | Trò học cả đặc trưng CNN14 nén (PCA) thay vì chỉ motion | 7 | Như trên; khi đó là đổi đặc trưng, không còn là chưng cất **Đã đóng sau vòng 8** |
| 4 | Giả lập máy ghi lạ cho thầy (đáp ứng xung micro, Freq-MixStyle) | 7 | Phải tính lại đặc trưng từ âm thanh gốc; kiểm trước xem lỗi trên máy lạ có phải do micro **Đã thử ở vòng 10: +0,095 trên SBCM, Bulić không đổi, bootstrap 82%. Chờ thêm tổ rồi chạy lại đúng luật cũ** |
| 5 | Chấm nhãn mềm cho bản ghi không nhãn của tổ khác (học trò ồn) | 2, 8, 9 | Cần tổ không nhãn ngoài SBCM và ngoài Bulić **Đã thử ở vòng 11 với NU-Hive: phương án chính +0,012, không đạt; nhãn thầy chấm chỉ đúng 48,6%. Đóng với dữ liệu hiện có** |
| 6 | Thầy là bộ mã hóa âm thanh sinh vật (BioME) | 11 | Kiểm giấy phép và kích thước; lần 4, 5 cho thấy biểu diễn chung không hơn **Đã đóng sau vòng 8** |
| 7 | Bỏ nửa giây đầu của mọi bản ghi lúc học và lúc chấm, vì đó là tiếng bật máy; nghe mỗi phút hai lần, lệch nhau 2,5 giây | Vòng 21 | Phải tính lại đặc trưng từ âm thanh gốc và học lại, nên chờ đủ 5 lần mất chúa mới (quy tắc 40). Đo bằng số giờ đổi màu đèn, không chỉ bằng AUROC |
| 8 | Đo mưa thật: một máy ghi trong tổ ở trại có mưa, kèm sổ ghi giờ mưa hoặc một micro ngoài thùng; lấy những giờ khô ngay trước và sau cơn mưa làm đối chứng | Vòng 22 | Cần một trại thật vào mùa mưa. Viết luật trước, dùng lại đúng hai mức 10% của vòng 22. Đo luôn cách bỏ những giờ mưa đã biết (vòng 24) |
| 9 | Lấy cả trại làm đối chứng: nhiều tổ cùng đổi điểm trong một giờ thì trừ phần chung đó ra, vì mưa gió đến với mọi tổ còn mất chúa thì không | Vòng 22 | Cần trại từ chừng mười tổ ghi cùng lúc, có ít nhất một lần mất chúa có ngày. Bốn tổ SBCM không đủ: hai tổ mất chúa cùng ngày |

Ý nào cũng bị chặn bởi cùng một giới hạn: 4 tổ. Thêm tổ có trạng thái đổi theo thời gian, ở trại khác, vẫn là việc cần nhất, trước hết để làm trọng tài; vòng 14 cho thấy đường "thêm tổ thì tăng" (lần 13) phần lớn nhờ tổ cùng máy ghi và tổ cùng đợt (quy tắc 41).
