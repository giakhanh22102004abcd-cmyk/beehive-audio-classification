# Mục lục báo cáo

> **Mục tiêu:** từ một câu hỏi tìm ra đúng hình, đúng bảng số, đúng tệp đã tạo ra nó.\
> **Điểm nhấn:** mỗi hình trả lời một câu, và tiêu đề của hình chính là câu trả lời.

| Bạn muốn | Mở |
| --- | --- |
| Xem kết quả nhanh nhất | [Hình kết quả chính](figures/results.png) |
| Biết mọi lần thử, kể cả lần thua | [Nhật ký huấn luyện](nhat_ky_huan_luyen.md) |
| So với các bài báo | [So với các kết quả đã công bố](chung_cat/moc_cong_bo.md) |
| Hiểu vì sao nhóm làm như vậy | [Bộ quy tắc](chung_cat/quy_tac.md) |
| Đọc chi tiết từng vòng thử từ vòng 7 | [Nhật ký từng vòng](chung_cat/nhat_ky_chung_cat.md) |
| Biết nhóm học từ những bài nào | [Ghi chú tài liệu](chung_cat/tai_lieu.md) |
| Biết máy nghe thấy gì mà báo | [`why.json`](why.json), giải thích ở [câu 7 phần phản biện](../docs/phan_bien.md#7-máy-báo-vì-nghe-thấy-gì-lý-do-đó-đã-thử-chưa) |
| Tự tính lại các con số | `python scripts/check_report.py` |

## 18 hình, 18 câu trả lời

> **Mục tiêu:** hiểu dự án chỉ bằng cách xem hình.\
> **Điểm nhấn:** xem bốn hình đầu là đủ nắm ý chính.

Vẽ lại tất cả bằng `python scripts/08_figures.py`; vẽ một hình bằng cách thêm tên, ví dụ `python scripts/08_figures.py results`.

| Hình | Câu hỏi | Câu trả lời |
| --- | --- | --- |
| [three_steps](figures/three_steps.png) | Máy làm việc thế nào? | Nghe từng phút, trừ mốc của chính tổ, gộp 24 giờ rồi mới nhắc |
| [results](figures/results.png) | Tin được tới đâu? | Nhận ra được trên tổ lạ; chưa chắc ở máy ghi lạ; chưa hơn đoán mò ở đợt lạ và trại lạ |
| [per_hundred](figures/per_hundred.png) | Nhắc đúng bao nhiêu, nhầm bao nhiêu? | Mức theo dõi: 65 trên 100 giờ có vấn đề, đổi lại 19 trên 100 giờ yên ổn |
| [timeline](figures/timeline.png) | Trong thực tế máy nhắc lúc nào? | Với vạch đặt từ ba tổ kia: S3, S4, S5 có lúc tới mức báo động sau khi mất chúa, S1 thì không |
| [new_farm](figures/new_farm.png) | Đem sang trại khác thì sao? | Một tổ xếp đúng gần hết, hai tổ xếp ngược chiều |
| [published](figures/published.png) | So với các bài đã công bố thì sao? | Ở trại lạ, bài tốt nhất tìm được đạt 0,63; Nghe Tổ đạt 0,50 |
| [own_mark](figures/own_mark.png) | Bước nào giúp nhiều nhất? | So tổ với chính nó rồi gộp cả ngày: 0,60 lên 0,81 |
| [ladder](figures/ladder.png) | Vì sao bài báo đạt 99%? | Vì chia ngẫu nhiên: 1,00, còn trên tổ lạ quanh 0,50 |
| [recorder](figures/recorder.png) | Mô hình có học chiếc micro không? | Học từ màu âm thì có; học từ độ dao động thì bớt nhiều, chưa hết hẳn |
| [environment](figures/environment.png) | Sao không dùng cảm biến? | Cảm biến học thuộc lịch: 1,00 rồi 0,46 |
| [models](figures/models.png) | Có mô hình nào tốt hơn không? | Trên bốn tổ thì có, nhưng nó rơi về 0,47 ở trại mới |
| [season](figures/season.png) | Mô hình nghe ra ong chúa hay nghe ra mùa? | Học từ màu âm thì nghe ra mùa; mô hình phát hành còn nghe ra một phần (0,64) |
| [mark_sweep](figures/mark_sweep.png) | Mốc dài bao lâu là đủ? | Có mốc hơn hẳn không có; dài hơn không tốt hơn |
| [per_day](figures/per_day.png) | Mỗi ngày cần ghi mấy lần? | Càng đều càng tốt: 24 bản 0,81, 4 bản 0,66 |
| [hives_needed](figures/hives_needed.png) | Thêm tổ có giúp không? | Chỉ giúp rõ khi tổ thêm vào giống tổ đem chấm |
| [weather](figures/weather.png) | Khi nào hay nhắc nhầm? | Buổi tối, và khi trong tổ 25–32 °C |
| [misleads](figures/misleads.png) | Cái gì làm đèn sai, cái gì không? | Bốn thứ không hại, mười ba thứ làm đèn sai; nặng nhất là ghi tiếng khỏe lúc máy nổ đang chạy |
| [confusion](figures/confusion.png) | Máy có gọi được tên vấn đề không? | Chưa: chỉ 27% bản ghi mất chúa được đoán đúng tên |

## Bảng số

> **Mục tiêu:** tra con số gốc đứng sau mỗi câu trong báo cáo.\
> **Điểm nhấn:** hai tệp quan trọng nhất là `final.json` (mọi con số công bố) và `predictions/final_*.csv` (điểm từng giờ để tính lại chúng).

**Kết quả công bố** (tạo bởi `05_analysis.py`)

| Tệp | Trả lời câu hỏi |
| --- | --- |
| [`final.json`](final.json) | Mọi con số công bố của bản phát hành, ở một chỗ |
| [`predictions/final_hive.csv`](predictions/final_hive.csv), `final_device.csv`, `final_cohort.csv` | Mỗi giờ, mô hình chưa nghe tổ, máy ghi hoặc đợt đó nói gì |
| `tables/final_models.csv` | Các mô hình chính, ba phép thử, hai câu hỏi |
| `tables/final_by_hive.csv`, `final_by_status.csv`, `final_replay.csv` | Từng tổ: bắt được bao nhiêu, nhầm bao nhiêu, nhắc sau mấy giờ |
| `tables/final_sweep.csv` | Mốc bao nhiêu giờ, gộp bao nhiêu giờ |
| `tables/final_sampling.csv` | Mỗi ngày ghi mấy bản |
| `tables/final_weather.csv` | Nhắc nhầm theo giờ, nhiệt độ, độ ẩm, gió |
| `tables/final_confusion.csv`, `final_calibration.csv` | Ba trạng thái nhầm với nhau ra sao; điểm đổi sang phần trăm thì đúng tới đâu ([câu 41](../docs/phan_bien.md#41-điểm-của-máy-có-phải-là-phần-trăm-chắc-chắn-không)) |

**Lý do của đèn** (tạo bởi `10_why.py`)

| Tệp | Trả lời câu hỏi |
| --- | --- |
| [`why.json`](why.json) | Nghe 5 giây, một phút, một giờ, cả ngày thì đúng bao nhiêu; đèn đỏ đúng mấy giờ trong 100; câu nói với người nuôi khớp số đo tới đâu |
| `tables/why_bands.csv` | Trả riêng từng dải tần về như lúc khỏe thì bao nhiêu giờ đỏ tắt |

**Chọn mô hình** (tạo bởi `03_ml.py`, `04_deep.py`)

| Tệp | Trả lời câu hỏi |
| --- | --- |
| `tables/ml_ladder.csv` | Cách chia dữ liệu làm điểm đổi bao nhiêu |
| `tables/ml_zoo_acoustic.csv`, `ml_zoo_motion.csv`, `ml_zoo_cnn14.csv` | Ba họ đặc trưng, năm mô hình, chấm từng bản ghi |
| `tables/season_check.csv` | Cùng các mô hình đó, chấm như sản phẩm, có câu kiểm mùa |
| `tables/ml_nested*.csv` | Chọn lồng nhau: điểm của cả quy trình chọn |
| `tables/ml_final.csv` | Công thức phát hành dưới bảy cách chia |
| `tables/ml_hives.csv` | Học từ một, hai, ba tổ |
| `tables/ml_recorder.csv`, `ml_window.csv` | Chỉ học tổ cùng máy ghi; trả lời từng đoạn 5 giây |
| `tables/ml_bee.csv` | Bước nhận ra có tiếng ong hay không |
| `tables/env_ablation.csv` | Cảm biến thêm được gì |
| `tables/published_auroc.csv` | AUROC của các bài đã công bố, kèm đường dẫn và chỗ đọc ra số |
| `tables/deep.csv`, `deep_history_cnn_fusion_hive.json` | Mạng sâu học từ đầu |

**Các vòng thử sau bản phát hành** (mỗi vòng một tệp cùng tên trong `scripts/experiments/`)

| Tệp trong `tables/` | Vòng, và câu trả lời ngắn |
| --- | --- |
| `more_hives_*.csv` | Thêm hai tổ NU-Hive vào phần học: làm hại |
| `round3_factors.csv`, `round4_models.csv`, `round5_combining.csv` | Vòng 3 đến 5, đổi đặc trưng, mô hình, cách gộp: không hơn |
| `round6_deviation.csv` | Vòng 6, học thẳng độ lệch khỏi mốc: chưa đạt ngưỡng |
| `round7_distill*.csv` | Vòng 7, chưng cất: thua |
| `round8_big_confirm*.csv` | Vòng 8, ghép năm mô hình: không xác nhận được |
| `round9_loudness.csv` | Vòng 9, tổ mất chúa có to hơn không: không |
| `round10_recorder_aug*.csv` | Vòng 10, máy ghi giả lập: gần nhất, qua 4 trong 5 điều kiện |
| `round11_noisy_student*.csv` | Vòng 11, học trò ồn: không đạt |
| `round12_referee_*.csv` | Vòng 12, bộ chấm phân biệt được chênh lệch cỡ nào: cỡ 0,15 |
| `round13*.csv` | Vòng 13, làm lại mốc 0,91 của bài báo: chỉ ra 0,69 |
| `round14_claims_*.csv` | Vòng 14, bốn tổ cho phép nói gì: rất ít |
| `round15_urban_*.csv` | Vòng 15, trại mới ở Montréal: 0,56, chưa kết luận được |
| `round16_noise_column.csv` | Vòng 16, cột nhiễu trong bộ đặc trưng: không đáng kể |
| `round17_shelf_candidate*.csv` | Vòng 17, ứng viên đẹp nhất trên bốn tổ ở trại mới: 0,47 |
| `round18_repeated_minutes*.csv` | Vòng 18, bỏ các phút lặp lại của dữ liệu gốc: 0,90 trên bốn tổ, vẫn 0,57 ở trại mới |
| `round19_compressed_files*.csv` | Vòng 19, tệp nén: từ 128 kbit/s thì đèn như không nén |
| `round20_minutes_per_hour*.csv` | Vòng 20, mỗi giờ nghe mấy phút: năm phút 0,78, một phút 0,74 |
| `round21_*.csv` | Vòng 21, bắt đầu ghi muộn vài giây: 18 trong 100 giờ đổi đèn nếu mỗi giờ một phút, ước tính 10 nếu năm phút; `round21_switch_on.csv` là tiếng bật máy |
| `round22_*.csv` | Vòng 22, mưa to và gió lớn dựng bằng máy: sáu giờ mưa đổi đèn ở 53 trong 100 giờ, gió ở 16; luật tự bỏ bản ghi mưa gió không đạt |
| `round23_*.csv` | Vòng 23, lấy tiếng lúc khỏe mới sau khi mở tổ: bỏ sót nhiều hơn, nên trang gỡ lời mời |
| `round24_*.csv` | Vòng 24, biết giờ mưa rồi bỏ những bản ghi đó: đạt ba trong bốn điều, chưa đưa vào sản phẩm |
| `round25_*.csv` | Vòng 25, máy ghi tự chỉnh âm lượng dựng bằng máy tính: 9 trong 100 giờ đổi đèn, trong mức cho phép; dấu hiệu tự nhận ra loại máy này không đạt |
| `round26_*.csv` | Vòng 26, giờ "đàn đã nhận chúa" sai một ngày: sớm hơn thì không đổi, muộn hơn thì 0,81 còn 0,76, học lại còn 0,63 |
| `round27_*.csv` | Vòng 27, một con số của dải 300–600 Hz thay cho cả mô hình: tổ lạ 0,77 (mô hình 0,81), máy ghi lạ 0,77 (0,69), Montréal 0,45 (0,56) |
| `round28_*.csv` | Vòng 28, con số đứng sau câu nói với người nuôi (mười hai đoạn của một phút chênh nhau bao nhiêu): 0,86 ở tổ lạ, máy ghi lạ và đợt lạ; Montréal 0,50 |
| `round29_*.csv` | Vòng 29, cũng một con số nhưng chọn mà không nhìn tổ đem chấm: tổ lạ 0,67, máy ghi lạ 0,69, đợt lạ 0,66. `round29_noise.csv`: chọn trong 24 cột nhiễu ngẫu nhiên thì trông đẹp tới đâu |
| `round30_*.csv` | Vòng 30, tổ im hẳn: ba bản liền nhỏ hơn lúc khỏe 10 dB, trên bảy đàn còn ong chưa lần nào báo nhầm. `round30_loudness.csv`: độ to của từng bản ghi, đủ để tính lại mà không cần tệp âm thanh |
| `round31_*.csv` | Vòng 31, tiếng cao như ong nội: đèn đổi màu ở 27 trong 100 giờ, không đạt, nên ong nội không có đèn. `round31_higher_hum_scores.csv`: điểm từng bản ghi ở ba độ cao |
| `round32_*.csv` | Vòng 32, một máy ghi đi vòng 1 đến 4 tổ: trung bình bao lâu mới biết tổ mất chúa, bao nhiêu lần không có tin, nhắc nhầm mấy lần. `round32_shared_recorder_hives.csv`: từng tổ |
| `round33_*.csv` | Vòng 33, ong trét keo bịt lưới micro: đèn đổi màu bao nhiêu khi lưới còn 97, 10, 1 lỗ; dấu hiệu "tiếng đục đi" bắt được bao nhiêu. `round33_clearness.csv`: tiếng cao so với tiếng rì ở mọi bản ghi của bảy đàn. `round33_sealed_microphone_scores.csv`: điểm từng bản ghi ở từng mức |
| `round34_*.csv` | Vòng 34, máy nổ, xe chạy, người nói và loa cạnh thùng: đèn đổi màu bao nhiêu khi ồn 1 tới 24 giờ, mỗi tối, suốt ngày đêm, hay chỉ lúc ghi tiếng khỏe. `round34_noise_of_people_scores.csv`: điểm từng bản ghi ở từng mức |
| `round35_*.csv` | Vòng 35, một tới sáu giờ ồn lẫn vào tiếng lúc khỏe, mốc lấy trung bình hay trung vị: đèn đổi màu bao nhiêu. `round35_by_hive.csv`: từng tổ, riêng ba tổ có đủ mười hai giờ mốc, và khi bỏ bớt giờ mà không có tiếng ồn |
| `round36_*.csv` | Vòng 36, mốc lấy vào lúc khác hay ngắn hơn: AUROC của mọi cách chọn 3, 6, 12, 24 bản khỏe liền nhau, và bao nhiêu giờ hai mốc của cùng một tổ cho đèn khác màu. `round36_by_hive.csv`: từng tổ, kèm điểm giờ khỏe lên xuống bao nhiêu |
| `round37_*.csv` | Vòng 37, đèn nào chắc: bao nhiêu giờ được gọi là chắc, mốc khác đổi màu bao nhiêu trong số đó, từng tổ và gộp lại. `round37_right.csv`: với mốc đã công bố, mỗi màu đèn chắc hay không chắc thì bao nhiêu giờ thật sự có vấn đề |
| `round38_*.csv` | Vòng 38, đổi micro: năm chiếc cùng loại và tám loại khác, thay giữa chừng hay dùng từ đầu thì đèn ra màu khác ở bao nhiêu giờ. `round38_another_microphone_scores.csv`: điểm của từng bản ghi qua từng loại micro |
| `healthy_sound_age.csv` | Tiếng lúc khỏe đã mấy ngày thì đèn còn đúng: chưa thấy hỏng tới ngày 30, sau đó không có dữ liệu |

## Đọc bảng số thế nào

> **Mục tiêu:** không hiểu nhầm tên cột.\
> **Điểm nhấn:** `all`, `loss`, `recovery` là ba câu hỏi khác nhau; luôn xem câu yếu nhất.

| Tên trong bảng | Nghĩa |
| --- | --- |
| `hive`, `device`, `cohort` | Giữ riêng từng tổ, từng máy ghi, từng đợt thay chúa |
| `all`, `loss`, `recovery` | Có vấn đề so với mọi lúc ổn, so với lúc còn chúa cũ, so với lúc đã nhận chúa mới |
| `alarm_auroc` | AUROC từng bản ghi, chưa có mốc |
| `monitor_*`, `own_mark_day` | Chấm như sản phẩm: trừ mốc, gộp 24 giờ |
| `*_within_hive` | Trung bình của từng tổ xếp hạng riêng |
| `*_ci_low`, `*_ci_high` | Hai đầu khoảng 95%, lấy mẫu lại theo ngày |
| `status` 0, 1, 2, 3 | Còn chúa cũ, mất chúa, chúa mới chưa được nhận, đã nhận chúa mới |
| `QL`, `QR`, `NQ` (UrBAN) | Mất chúa, có chúa, chúa mới thả |
