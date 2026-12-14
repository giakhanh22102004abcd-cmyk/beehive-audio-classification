# Quản lý và vận hành Nghe Tổ

Tài liệu này chia công việc của dự án thành các quy trình, nói rõ ai được làm gì bằng công cụ nào, lấy gì làm bằng chứng, và làm sao tìm lại một câu trả lời mà sản phẩm đã đưa ra. Viết ngày 14/12/2026, cho mô hình 2.0.0.

## 1. Sáu quy trình

| # | Quy trình | Đầu vào | Việc làm | Cửa phải qua | Dấu vết để lại |
| --- | --- | --- | --- | --- | --- |
| 1 | Dữ liệu | Bộ dữ liệu ngoài | Kiểm giấy phép, mã tổ, ngày ghi; tải; dựng kho âm thanh | Quy tắc 7, 8, 9, 30 | `NOTICE.md`, `data/*.log` |
| 2 | Thí nghiệm | Một ý tưởng, có nguồn | Viết script, ghi luật nhận hay bỏ ở đầu tệp, rồi mới chạy | Luật ghi trước (quy tắc 5); có đối chứng chạy lại ra đúng số cũ | `scripts/experiments/roundN_*.py`, `reports/tables/roundN_*.csv`, `data/tmp/roundN.log` |
| 3 | Đánh giá và duyệt | Bảng số của vòng | So với luật đã ghi; ghi kết quả kể cả khi thua | Mục 3 dưới đây | Một dòng trong `reports/nhat_ky_huan_luyen.md`; quy tắc mới trong `reports/chung_cat/quy_tac.md` |
| 4 | Phát hành mô hình | Phương án đã qua duyệt | `scripts/06_export.py` ghi `models/nghe_to/` | Chủ dự án đồng ý bằng lời; kiểm thử qua | `card.json` (phiên bản, luật), mã băm tệp mô hình, commit |
| 5 | Suy luận | Bản ghi của người nuôi ong | Máy chủ web phân tích, trả kết quả kèm mã truy vết | Tệp hợp lệ, có tiếng ong | Một dòng truy vết mỗi lần (mục 4) |
| 6 | Sự cố và gỡ lỗi | Mã truy vết hoặc lời báo lỗi | Tìm dòng truy vết, dựng lại, sửa, thêm kiểm thử | Kiểm thử mới bắt được lỗi cũ | Commit sửa lỗi; quy tắc mới nếu là lỗi cách làm |

Quy trình 1 đến 4 làm ra mô hình; 5 và 6 là lúc mô hình phục vụ người dùng. Không quy trình nào được nhảy cóc: một ý tưởng không đi thẳng từ 2 sang 4.

## 2. Giới hạn công cụ của agent

Agent là phiên Claude làm việc trong kho này. Ba mức:

| Mức | Việc | Lý do |
| --- | --- | --- |
| Tự làm | Đọc mã và dữ liệu; viết script thí nghiệm; chạy thí nghiệm trong giới hạn máy; chạy kiểm thử; ghi nhật ký, quy tắc, tài liệu; tìm bài báo trên mạng; **commit và push lên GitHub khi thay đổi làm kho tốt hơn** (kiểm thử qua, README đã cập nhật) | Không đổi sản phẩm, làm lại được |
| Phải hỏi trước | Đổi tệp trong `models/nghe_to/`; đổi luật trong `card.json`; tải bộ dữ liệu mới; cài thư viện mới; sửa README hay trang web; xoá tệp không phải do phiên đó tạo | Đổi thứ người khác nhìn thấy hoặc khó quay lại |
| Không bao giờ | Huấn luyện trên Bulić (quy tắc 8); đổi luật sau khi thấy số (quy tắc 5); dừng tiến trình của phiên khác; đưa mật khẩu hay khoá vào tệp; ghi âm thanh hay tên tệp của người dùng vào log | Phá bằng chứng hoặc dữ liệu của người khác |

Giới hạn máy (máy dùng chung, RAM là thứ hết trước): tối đa 3 việc CPU và 1 việc GPU cùng lúc; tệp tạm để ở `D:` qua biến `TMP`, `TEMP`, `JOBLIB_TEMP_FOLDER`; số luồng đặt bằng `BEEHIVE_JOBS`. Việc dài hơn 2 phút chạy nền, ghi log vào `data/tmp/`.

## 3. Đánh giá: khi nào một thay đổi được nhận

Mọi thay đổi mô hình phải qua đủ các điều sau, ghi trong đầu script trước khi chạy:

1. Đối chứng là công thức đang xuất, chạy lại trong cùng script và ra đúng số cũ (tổ lạ 0,781; máy ghi lạ 0,605).
2. Chấm như sản phẩm: mốc 12 giờ đầu của chính tổ, trung bình 24 giờ, số yếu hơn của hai câu hỏi (mất chúa, hồi phục), ở cả hai tình huống (tổ lạ, máy ghi lạ).
3. Hơn đối chứng ít nhất 0,03 (dưới mức đó là nhiễu, quy tắc 4), trung bình 3 hạt giống.
4. Không tình huống nào tụt quá 0,01.
5. Trại ngoài Bulić không tụt quá 0,01 (quy tắc 27).
6. Mức tăng không dồn vào một tổ; lấy mẫu lại theo ngày hơn trong ít nhất 90 % số lần (quy tắc 28).
7. Chỉ phương án chính đã khai báo mới được nhận (quy tắc 18).

Qua hết thì kết luận là "đáng đề xuất", chủ dự án quyết định có phát hành không. Thua thì ghi một dòng vào nhật ký và một quy tắc "không làm thế nữa".

## 4. Quan sát: mỗi lần suy luận để lại gì

Mỗi lần gọi `/api/analyze` hay `/api/monitor`, máy chủ ghi một dòng JSON và trả mã truy vết cho người gọi (trường `trace_id` và đầu trang `X-Trace-Id`). Mã nguồn: `src/beehive/trace.py`.

| Nhóm | Ghi gì | Để làm gì |
| --- | --- | --- |
| Ai trả lời | Tên, phiên bản, mã băm tệp mô hình, mã băm bộ luật | Biết câu trả lời đến từ mô hình nào |
| Nhận gì | Mã băm âm thanh, số byte, định dạng, độ dài, tần số mẫu, số đoạn 5 giây | Tìm lại đúng tệp nếu người dùng còn giữ; phát hiện gửi trùng |
| Từng bước | Thời gian giải mã, nạp mô hình, phân tích (mili giây) | Biết chậm ở đâu |
| Trả gì | Kết luận, xác suất, điểm thô, mốc, ngưỡng, lý do chưa chắc, số đoạn theo nhãn | Giải thích vì sao ra kết luận đó |
| Lỗi | Bước hỏng, loại lỗi, lời báo, mã HTTP | Gỡ lỗi |

Không ghi: âm thanh, tên tệp, giá trị cảm biến. Tệp nằm ở `data/traces/suy_luan-NGÀY.jsonl`, mỗi ngày một tệp, giữ 90 ngày, không vào git. Đổi thư mục bằng `BEEHIVE_TRACE_DIR`; tắt bằng `BEEHIVE_TRACE=0`. Ghi truy vết hỏng thì chỉ đếm, không làm hỏng lần phân tích.

Xem số:

```powershell
python scripts/trace_report.py --days 7
```

```powershell
python scripts/trace_report.py --failed
```

Hoặc gọi `/api/stats?days=7` khi máy chủ đang chạy.

Các số nên nhìn mỗi tuần. Mức báo động dưới đây là điểm bắt đầu, chưa đo trên người dùng thật; chỉnh lại sau một tháng có số.

| Số | Ý nghĩa | Nên xem lại khi |
| --- | --- | --- |
| `failed` / `requests` | Tỉ lệ yêu cầu hỏng | Trên 10 %, hoặc có lỗi ở bước `analyze` hay `load_model` (lỗi của mình, không phải của tệp) |
| `ms_p95` | 5 % lần chậm nhất | Gấp đôi tuần trước |
| `share_no_mark` | Người dùng chưa đặt mốc cho tổ | Trên một nửa: giao diện chưa dẫn người dùng đặt mốc |
| `share_not_confident` | Kết luận sát ngưỡng | Tăng dần qua các tuần |
| `share_nobee` | Bản ghi không có tiếng ong | Trên 20 %: cách ghi âm của người dùng có vấn đề |
| `score_raw_mean` | Điểm thô trung bình | Lệch hẳn so với tuần trước: đổi máy ghi hoặc đổi mùa, không phải đàn ong đổi |
| `models` | Mô hình nào đã trả lời | Có hai mã băm trong một ngày mà không có lần phát hành nào |

## 5. Gỡ lỗi: từ một lời báo đến chỗ sửa

1. Lấy mã truy vết (trang web trả về cùng kết quả).
2. `python scripts/trace_report.py --id <mã>`.
3. `ok` là sai: xem `error.stage`. `validate` và `decode` là lỗi của tệp gửi lên; `load_model`, `analyze`, `monitor` là lỗi của mình.
4. `ok` là đúng nhưng người dùng nói kết luận sai: xem `output.close_call`. Có `no_mark` thì kết luận chưa dùng mốc của tổ; có `alarm_threshold` thì điểm sát ngưỡng; `counts.nobee` lớn thì bản ghi ít tiếng ong.
5. So `model` trong truy vết với `models/nghe_to/card.json` hiện tại để biết mô hình đã đổi chưa.
6. Dựng lại: xin người dùng tệp (mã băm trong truy vết xác nhận đúng tệp), chạy lại qua `/api/analyze`, so `output`.
7. Sửa, rồi thêm một kiểm thử trong `tests/` bắt đúng trường hợp đó.

## 6. Quản lý log

| Log | Ở đâu | Ai ghi | Giữ bao lâu | Vào git |
| --- | --- | --- | --- | --- |
| Truy vết suy luận | `data/traces/` | Máy chủ web | 90 ngày, tự xoá | Không |
| Log chạy thí nghiệm | `data/tmp/roundN.log` | Script thí nghiệm | Đến khi dọn tay | Không |
| Log tải và dựng dữ liệu | `data/*.log` | Script 01 đến 08 | Đến khi dọn tay | Không |
| Bảng kết quả | `reports/tables/` | Script thí nghiệm | Mãi | Có |
| Nhật ký huấn luyện | `reports/nhat_ky_huan_luyen.md` | Agent, sau mỗi vòng | Mãi | Có |
| Quy tắc không được làm | `reports/chung_cat/quy_tac.md` | Agent, sau mỗi lần thua | Mãi | Có |
| Tiến độ | `TIEN_DO.md` | Agent, sau mỗi mốc | Mãi | Không |
| Lịch sử thay đổi | git | Commit | Mãi | Có |

## 7. Giám sát agent

Một phiên agent được coi là làm đúng khi người đọc sau trả lời được bốn câu chỉ bằng tệp trong kho:

| Câu hỏi | Tìm ở đâu |
| --- | --- |
| Phiên đó đã thử gì? | Dòng mới trong `reports/nhat_ky_huan_luyen.md`, script `roundN_*.py` |
| Luật nhận hay bỏ có ghi trước không? | Đầu tệp script, có ngày |
| Số có chạy lại được không? | `reports/tables/roundN_*.csv` và lệnh chạy trong nhật ký |
| Sản phẩm có bị đổi không? | `git log -- models/nghe_to web src`; mã băm mô hình trong truy vết |

Nguyên tắc: **có thay đổi thì README phải được cập nhật trong cùng lần đó.** Thay đổi ở đây là kết quả mới, lần thử mới (kể cả thua), tính năng mới của sản phẩm, số kiểm thử, nguồn dữ liệu. Cụ thể là sửa con số hay đoạn liên quan trong `README.md`, thêm mục của ngày vào `NHAT_KY_CAI_TIEN.md`, và sửa bảng "Cải tiến mỗi ngày". Một commit đổi mã hay kết quả mà README còn số cũ là chưa xong.

Việc cuối mỗi phiên: ghi nhật ký, thêm quy tắc nếu có bài học, cập nhật README theo nguyên tắc trên, cập nhật `TIEN_DO.md`, nói rõ cái gì chưa commit. Agent tự commit và push những thay đổi làm kho tốt hơn (nguyên tắc của chủ dự án, 14/12/2026), nhưng không tự phát hành mô hình: đổi `models/nghe_to/` vẫn cần qua mục 3 và chủ dự án đồng ý.

## 8. Chưa có

- Chưa có cảnh báo tự động: các số ở mục 4 phải có người mở ra xem.
- Máy chủ chạy trên một máy, không có đăng nhập; `/api/stats` và `/api/trace/<mã>` mở cho bất kỳ ai truy cập được máy chủ. Trước khi đưa ra mạng công cộng phải chặn hai đường này.
- Truy vết không gắn với tổ nào (sản phẩm không có tài khoản hay mã tổ), nên chưa theo dõi được một tổ qua nhiều ngày ở phía máy chủ.
- Hành động của agent được ghi qua tệp và git, chưa có log từng lệnh.
