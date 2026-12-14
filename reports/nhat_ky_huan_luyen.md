# Nhật ký huấn luyện Nghe Tổ

Mỗi lần huấn luyện đã làm gì, ra số bao nhiêu, học được gì, hỏng ở đâu và vì sao. Mục đích: lần sau không chạy lại thứ đã biết kết quả, và mọi thay đổi đều đứng trên bài học của lần trước.

## Cách đọc số

- **AUROC**: 0,5 là đoán mò, 1 là xếp đúng hết. Đây là khả năng xếp bản ghi "có vấn đề về chúa" cao hơn bản ghi "tổ ổn".
- **Chỉ tin số chấm trên tổ, nơi hoặc máy ghi mô hình chưa từng nghe.** Chia ngẫu nhiên luôn cho số gần 1 và không nói lên gì.
- **Trong tổ** là xếp hạng các bản ghi của cùng một tổ với nhau, không bị lệch mức giữa các tổ. Đây là việc ứng dụng thật sự làm, vì nó so mỗi tổ với mốc của chính tổ đó. **Gộp** là mọi tổ chung một thang.
- Dữ liệu: SBCM (4 tổ, 2022, 2 loại máy ghi) là bộ chính. Từ lần 19: thêm NU-Hive (2 tổ, 2017 và 2018) và Bulić (3 tổ, 2026, máy ESP32, chỉ để chấm).

## Bảng tổng

| # | Lần thử | Kết quả | Học được | Kết luận |
| --- | --- | --- | --- | --- |
| 1 | Bản v1 (môn DPL302): chia ngẫu nhiên trên 2 tổ | Độ đúng 0,82; để riêng phiên ghi: 0/35 bản ghi đúng | Chia ngẫu nhiên đánh lừa: mô hình nhớ phiên ghi, không nhớ tiếng ong | Bỏ cách chấm này |
| 2 | Bậc thang 6 cách chia, cùng một mô hình | Ngẫu nhiên 0,97–1,00; ngày chưa nghe 0,88–0,94; tổ chưa nghe 0,49–0,52; máy chưa nghe 0,38–0,49 | Mô hình học "tổ nào, ngày nào, máy nào" | Mọi lần sau chấm trên tổ chưa nghe |
| 3 | Cảm biến trong tổ và thời tiết làm đặc trưng | Ngẫu nhiên 1,00; tổ chưa nghe 0,46; tổ và đợt chưa nghe 0,38 | Nhiệt độ, độ ẩm đi theo lịch nên chỉ là đường rò rỉ. Trừ phần điểm do nhiệt độ và giờ giải thích cũng không giúp | Không đưa vào mô hình; chỉ dùng làm ngữ cảnh (giờ nóng trên 28 °C, khô dưới 40 % hay nhắc nhầm) |
| 4 | Học sâu: EfficientNet-B0 hợp nhất âm thanh và cảm biến | Tổ chưa nghe 0,45 (âm), 0,43 (cảm biến) | 4 tổ quá ít cho mạng sâu, nó học nhanh "tổ nào" | Đừng thử lại khi chưa có hàng chục tổ |
| 5 | Biểu diễn học sẵn CNN14 (AudioSet) + LightGBM | Tổ lạ 0,70; máy lạ 0,58 | Không hơn đặc trưng tự làm mà cần mạng 327 MB | Bỏ khỏi sản phẩm |
| 6 | Họ đặc trưng "màu âm" (acoustic) so với "độ dao động" (motion) | Acoustic: máy đã nghe 0,74 nhưng máy lạ đảo chiều 0,15–0,33. Motion: máy lạ 0,61–0,69 | Màu âm phụ thuộc micro; độ dao động thì không | Giữ motion |
| 7 | Mốc riêng của tổ (12 giờ đầu) và lấy trung bình | Tổ chưa nghe 0,53 lên 0,78; trung bình 24 giờ tốt hơn 6 giờ | So với chính tổ đó gỡ được khác biệt giữa các tổ; điểm dao động theo ngày đêm | Giữ, là lõi của ứng dụng |
| 8 | Trừ mốc ở mức đặc trưng; đo "độ lệch khỏi mốc" không nhãn | 0,58–0,69, chập chờn | Trên 4 tổ cùng một nơi, cách này không ổn định | Bỏ (xem lại ở lần 20) |
| 9 | Kiểm "bẫy thời gian": status 0 (chúa cũ) so với 3 (chúa mới đã nhận) | Mô hình 0,86 nhưng 0 với 3 là 0,92, còn 0 với mất chúa chỉ 0,53 | Nhãn "có chúa" gộp đầu mùa và cuối mùa, mô hình học mùa | Chấm riêng câu "mất chúa" và câu "hồi phục" |
| 10 | Vườn mô hình: hồi quy logistic, SVM, rừng ngẫu nhiên, XGBoost, LightGBM | Sát nhau; mô hình to không thắng | Nút thắt không nằm ở thuật toán | Giữ mô hình nhỏ |
| 11 | Chọn lồng nhau vòng 1 (24 phương án, tiêu chí trường hợp xấu nhất) | Chung 0,77; mất chúa 0,76; hồi phục 0,77; máy lạ 0,72 / 0,49 / 0,77 | Con số trung thực nhất, tính cả khâu chọn | Giữ: motion, logistic C = 0,01 + rừng ngẫu nhiên lá 15 |
| 12 | Vòng 2: mở rộng lên 41 phương án | Chung 0,84 nhưng mất chúa tụt 0,71; máy lạ 0,73 / 0,46 | Với 3 tổ để chọn, chọn giữa nhiều phương án thành may rủi | Đừng mở rộng tìm kiếm khi chưa thêm tổ |
| 13 | Đổi số tổ huấn luyện | 1 tổ 0,63; 2 tổ 0,74; 3 tổ 0,81 | Đường còn đi lên | Thêm tổ là đòn bẩy chính |
| 14 | Đổi số bản ghi mỗi ngày | 24 bản 0,81; 8 bản 0,76; 4 bản 0,66; 1 bản 0,65 | Cần máy ghi tự động theo giờ | Ghi vào yêu cầu phần cứng |
| 15 | Một đoạn ghi lẻ | Không mốc 0,57; mốc 3 bản ghi 0,64 | Một lần bấm không đủ để kết luận | Chỉ để tham khảo |
| 16 | Tách "mất chúa" với "chúa mới chưa được nhận" | 0,58 | Không đủ tín hiệu với 4 tổ | Gộp thành một lời nhắc |
| 17 | Cổng "có tiếng ong không" (NU-Hive, để riêng 1 tổ) | 0,67–0,70 | Thô | Chỉ dùng để loại bản ghi rõ ràng không có ong |
| 18 | Đem mô hình đang xuất ra một trại hoàn toàn mới (Bulić 2026, máy ESP32) | Gộp 0,50; trong cùng tổ và máy 0,59 / 0,64 / 0,75 (TB 0,66); học lại theo đơn vị 10 giây: 0,70 | Tín hiệu tương đối mang đi được, mức tuyệt đối thì không (mọi phiên quanh 0,7) | Ở nơi mới bắt buộc phải lấy mốc trước |
| 19 | Tìm dữ liệu mới nhất có nhãn ong chúa | Bulić 2026 (3 tổ, chỉ để chấm vì không ghi giấy phép); Bee Together 16 GB nhưng chỉ NU-Hive (2 tổ) là mới; BAD không có nhãn ong chúa; TBON trùng NU-Hive; UrBAN chỉ tải trọn gói qua Globus, hơn 185 GB; MSPB giấy phép phi thương mại và chỉ có đặc trưng làm sẵn; Nectar không công khai | Dữ liệu công khai dùng được cho sản phẩm thương mại gần như đã cạn | Chỉ thêm NU-Hive để thử |
| 20 | Thêm 2 tổ NU-Hive vào huấn luyện (công thức giữ nguyên) | Trại mới Bulić, trong tổ và máy: 0,665 xuống 0,619 (cân bằng tổ), 0,694 xuống 0,689 (không cân bằng). Để riêng từng tổ: 4 tổ SBCM 0,567 xuống 0,540; tổ N3 đảo chiều (0,34) | Mỗi tổ NU-Hive chỉ có đúng một ngày có chúa và một ngày mất chúa, nên nhãn trùng với ngày; mô hình học khác biệt giữa hai ngày | Bỏ. Thêm tổ chỉ có ích khi tổ đó đổi trạng thái theo thời gian như SBCM |
| 21 | Tiền xử lý chung: z-score từng mẩu 2 giây (bắt buộc vì NU-Hive chỉ có dạng này) | Để riêng tổ SBCM: 0,651, bằng cách cũ (0,650) | Độ to tuyệt đối không mang tín hiệu chuyển được | Dùng được khi cần gộp nguồn |
| 22 | Phân tích từng mẩu 2 giây (không có chỗ nối trong khung) | 0,651, bằng khung 5 giây | Chỗ nối 2 giây không làm hại | Không đổi |
| 23 | Phổ điều biến đầy đủ (16 nhóm tần số × 9 dải nhịp), ý từ Nectar | 8 cặp so: trung bình +0,007, 5 cặp tăng; riêng các công thức không chuẩn hoá: −0,003 | Không thêm gì đáng kể so với 48 cột điều biến tóm tắt đang có; Nectar có hơn ba nghìn tổ để khai thác biểu diễn này, mình có 4 | Không đưa vào |
| 24 | Chuẩn hoá đặc trưng trong từng tổ (không dùng nhãn) | Trại mới Bulić: gộp 0,51 lên 0,66, trong tổ và máy 0,665 lên 0,698; nhưng để riêng tổ SBCM: 0,651 xuống 0,573–0,580 | Nó làm việc của "mốc" (xoá lệch mức giữa các nơi) nhưng làm hỏng xếp hạng trong tổ, đúng thứ ứng dụng dùng | Bỏ: ứng dụng đã có mốc |
| 25 | Học thẳng "có vấn đề hay không" thay vì 3 trạng thái | 0,639–0,647 so với 0,651 | Không khác | Giữ 3 trạng thái |
| 26 | Chỉ giữ đặc trưng đổi cùng chiều ở mọi tổ huấn luyện (chọn trong từng lượt, không nhìn tổ đem chấm) | Chỉ cần cùng chiều: còn 170/522 cột, 0,638 so với 0,650. Cùng chiều và lệch ít nhất 0,03: dưới 10 cột qua, còn 0,55 | Gần như không có đặc trưng nào đổi cùng chiều ở mọi tổ khi mất chúa; tín hiệu nằm ở tổ hợp đặc trưng | Bỏ. Đây là lý do khó đem sang nơi khác |
| 27 | Kiểm lại chọn mô hình: rừng ngẫu nhiên riêng so với cặp bỏ phiếu | Theo từng bản ghi, không mốc: rừng 0,683–0,688 hơn cặp 0,650. Theo sản phẩm (mốc + 24 giờ): cặp 0,811 hơn rừng 0,695 | Hai thước đo trên cùng 4 tổ lệch nhau nhiều hơn khoảng cách giữa các mô hình | Giữ cặp bỏ phiếu; chênh dưới 0,03 là nhiễu khi chỉ có 4 tổ |
| 28 | Cách gộp điểm theo giờ: mốc trừ trung bình / chia độ phân tán / trung vị; cửa sổ 24, 36, 48 giờ; trung bình hay trung vị (18 cách, không huấn luyện lại) | Cách đang dùng (trừ trung bình, 24 giờ) đạt 0,606 theo luật chọn; 48 giờ: tổ lạ 0,822 nhưng máy lạ tụt; chia độ phân tán: tổ lạ 0,844 nhưng câu mất chúa tụt; trung vị: 0,613 (hơn 0,007, là nhiễu) | Cách gộp đã ở điểm tốt nhất; mọi thay đổi đổi được tình huống này thì mất tình huống kia | Không đổi |
| 29 | Học trực tiếp độ lệch khỏi mốc của chính tổ (đặc trưng trừ trung bình 12 giờ đầu, mô hình học trên đó) so với mô hình đang dùng (trừ mốc ở mức logit), leave-one-hive-out 4 tổ SBCM, đơn vị 10 giây, tiêu chí đặt trước | Mô hình đang dùng (chạy lại): loss 0,49, recovery 0,56, robust 0,49. Học trực tiếp độ lệch: loss 0,57, recovery 0,67, robust 0,57 | Cải thiện +0,08 nhưng chưa đạt ngưỡng đặt trước (0,60) | Hướng có tín hiệu, cần thêm tổ; số tuyệt đối khác 0,606 của nhật ký vì không dùng cùng thiết lập lồng nhau | Chưa thay mô hình; theo dõi khi có thêm tổ (`scripts/experiments/round6_deviation.py`, bảng `reports/tables/round6_deviation.csv`) |
| 30 | Chưng cất mô hình (vòng 7): thầy `self` hoặc tập hợp 5 mô hình `big`, 4 kiểu nhãn mềm, trò là công thức đang xuất; chấm như sản phẩm, 3 hạt giống, luật đặt trước | Đối chứng robust 0,605. Phương án chính big/ctx 0,548; cả 8 trò thua (0,497 đến 0,581). Đường trò 2 lớp chưa chưng cất đã 0,553. Thầy `big` dùng thẳng: 0,675 (ngoài luật, 1 hạt giống) | Thầy chấm tổ lạ ở mức đoạn ghi chỉ xếp đúng 0,58 đến 0,60 nên nhãn mềm là nhiễu; nó dạy lại bẫy mùa (hồi phục tăng, mất chúa giảm) | Không đổi mô hình. Chi tiết, quy tắc và hàng chờ: `reports/chung_cat/` |
| 31 | Xác nhận tập hợp 5 mô hình (motion × 3 + CNN14 × 2) dùng thẳng, luật 4 điều kiện đặt trước (vòng 8) | SBCM robust 0,677 so với 0,605 (đạt), nhưng lấy mẫu lại theo ngày chỉ hơn 83,7 % (cần 90 %) và trại ngoài Bulić 0,519 so với 0,660 | Mức tăng dồn vào tổ S3 và không mang sang máy ESP32; CNN14 đảo chiều ở trại ngoài (0,38 đến 0,41) | Không xác nhận, giữ mô hình. Đừng dùng CNN14; mọi thay đổi phải qua trại ngoài |
| 32 | Độ to so với mốc của chính tổ làm điểm báo động, không huấn luyện (ý từ bài Nectar 2026: tổ mất chúa to hơn 1 đến 3 dB) | Mất chúa 0,505, hồi phục 0,647; trong tổ S1 0,51, S3 0,76, S4 0,69; dải thấp 0,451 | Chỉ S3 to lên (+1 dB); độ to trong một tổ còn đổi theo cỡ đàn và thời tiết | Không dùng. Tìm kiếm cùng ngày: không có bộ dữ liệu công khai mới dùng được; nhóm có 3.285 tổ cũng chỉ 0,63 ở trại lạ |
| 33 | Máy ghi giả lập (vòng 10): huấn luyện công thức đang xuất trên bản sạch + 2 bản qua máy ghi ngẫu nhiên, 5 điều kiện đặt trước | Robust 0,700 so với 0,605; tổ lạ 0,815; cả ba tổ tăng; Bulić 0,652 so với 0,660; bootstrap máy lạ 82,0 % (cần 90 %) | Qua 4 trong 5. Khoảng tin cậy rộng vì ít ngày; trại ngoài không cải thiện | Không nhận, giữ mô hình. Gần nhất từ trước tới nay: chạy lại đúng luật này khi có thêm tổ, không chỉnh cho qua |

## Vòng 3 tóm gọn: mỗi lựa chọn so theo cặp

Mỗi công thức được so với công thức sinh đôi chỉ khác đúng một lựa chọn; điểm là trung bình 4 tổ SBCM, để riêng từng tổ, xếp hạng theo bản ghi trong tổ (chưa mốc, chưa lấy trung bình 24 giờ, nên thấp hơn số của sản phẩm).

| Lựa chọn | Số cặp | Điểm thay đổi | Số cặp tăng |
| --- | --- | --- | --- |
| Chuẩn hoá đặc trưng trong từng tổ | 12 | −0,054 | 0 |
| Thêm 2 tổ NU-Hive | 12 | −0,024 | 0 |
| Phổ điều biến đầy đủ | 8 | +0,007 | 5 |
| Mẩu 2 giây thay khung 5 giây | 8 | +0,008 | 7 |
| Học "có vấn đề hay không" | 12 | +0,003 | 8 |

Công thức tốt nhất trong 24 công thức vẫn là công thức đang dùng (0,651).

## Những điều đừng thử lại (với dữ liệu hiện có)

- **Mạng sâu và biểu diễn học sẵn cỡ lớn** (lần 4, 5): 4 tổ quá ít, mạng học "tổ nào".
- **Cảm biến môi trường làm đặc trưng** (lần 3): chỉ nhớ lịch.
- **Mở rộng tìm kiếm mô hình hay siêu tham số** (lần 12, 27): chênh lệch nằm trong nhiễu, chọn nhiều thành chọn may.
- **Họ đặc trưng màu âm** (lần 6): đảo chiều trên máy ghi khác.
- **Chuẩn hoá hay trừ mốc ở mức đặc trưng** (lần 8, 24): làm hỏng xếp hạng trong tổ.
- **Lọc đặc trưng cùng chiều** (lần 26): gần như không đặc trưng nào qua.
- **Chưng cất bằng nhãn mềm của thầy chấm tổ lạ** (lần 30): cả 8 phương án thua; xem `reports/chung_cat/quy_tac.md`.
- **Đổi mục tiêu học** (lần 25) và **đổi cách gộp điểm** (lần 28): không hơn.
- **Dữ liệu mỗi tổ chỉ một ngày mỗi trạng thái** (lần 20): nhãn trùng ngày, làm hại.
- **Bộ dữ liệu giấy phép phi thương mại** (MSPB) cho sản phẩm bán ra.

## Công thức tốt nhất hiện có (giữ nguyên mô hình đang xuất)

Đặc trưng độ dao động (motion, 522 cột), hồi quy logistic C = 0,01 và rừng ngẫu nhiên lá 15 bỏ phiếu, đơn vị đoạn 1 phút, trừ mốc 12 giờ đầu của chính tổ, lấy trung bình 24 giờ.

| Phép thử | AUROC |
| --- | --- |
| Tổ chưa nghe (SBCM) | 0,81 (cả khâu chọn: 0,77) |
| Máy ghi chưa nghe (SBCM) | 0,69 |
| Trại mới hoàn toàn, máy ESP32, năm 2026 (Bulić), so trong cùng tổ và máy, từng đoạn 10 giây | 0,66 (học lại theo đơn vị 10 giây: 0,70) |
| Trại mới, gộp mọi tổ chung một thang, không mốc | 0,50 |

## Muốn đặt ở đâu cũng dùng được thì cần gì

1. **Luôn lấy mốc tại chỗ** trong 12 giờ đầu, khi tổ đang ổn. Ở trại mới, mức tuyệt đối lệch hẳn (mọi phiên đều quanh 0,7), nhưng xếp hạng trong cùng tổ vẫn đúng 0,66–0,70. Mốc là thứ đưa con số gộp từ 0,5 lên mức dùng được.
2. **Ghi tự động mỗi giờ** và kết luận theo 24 giờ, không theo một lần bấm.
3. **Thêm tổ có trạng thái đổi theo thời gian** là cách duy nhất còn lại để tăng điểm thật (1 tổ 0,63, 2 tổ 0,74, 3 tổ 0,81, đường còn lên). Hai nguồn: UrBAN (CC BY 4.0, hơn 10 tổ ở Montréal, cần tài khoản Globus và ổ trống trên 200 GB), hoặc tự thu: mỗi trại dùng thử ghi âm theo giờ kèm sổ kiểm tra tay, vừa dùng vừa làm dữ liệu.

## Chạy lại

Mọi số ở trên đều chạy lại được bằng `scripts/experiments/` (từ gốc kho, dữ liệu tải bằng `python scripts/download_kaggle.py --dataset beetogether` và `git clone https://github.com/bulicp/beehive_dataset data/raw/bulic`):

| Bước | Lệnh | Bảng |
| --- | --- | --- |
| Đặc trưng ba nguồn | `norm2_feats.py`, `piece_feats.py`, `sbcm_units.py`, `bulic_feats.py` | `data/tmp/` |
| Mô hình đang dùng ở trại mới (lần 18) | `bulic_score.py`, `train_bulic.py` | |
| Thêm NU-Hive (lần 20, 24) | `more_hives.py`, `more_hives_center.py` | `reports/tables/more_hives_plain.csv`, `more_hives_per_hive.csv` |
| Vòng 3 (lần 21–25) | `round3.py`, rồi `factor_effects.py` | `reports/tables/round3_factors.csv` |
| Vòng 4 (lần 26, 27) | `round4.py` | `reports/tables/round4_models.csv` |
| Vòng 5 (lần 28) | `round5.py` | `reports/tables/round5_combining.csv` |
