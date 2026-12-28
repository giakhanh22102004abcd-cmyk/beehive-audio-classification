# Kiểm thử

> **Mục tiêu:** đổi một dòng mà làm sai con số, trang hay tin nhắn thì biết ngay, trước khi ai đó gặp phải.\
> **Điểm nhấn:** GitHub chạy đủ bộ ở mỗi lần đẩy lên, trên Linux và Windows, bằng cả nhân của Chrome, Safari và Firefox. Không phép thử nào cần âm thanh gốc.

```bash
pip install -r requirements.txt && python -m pytest      # khoảng một phút; thiếu trình duyệt thì phần đó tự bỏ qua
python -m pytest --noconftest tests/test_docs.py         # riêng tài liệu, vài giây, chỉ cần pytest

# trang trong một trình duyệt thật, dùng thử như người nuôi, khoảng một phút rưỡi
pip install -e ".[web,dev,browser]" && python -m playwright install --with-deps chromium
python -m pytest tests/test_in_browser.py
BAM_BUA=1000 python -m pytest tests/test_in_browser.py -k whatever   # bấm bừa một nghìn lần ở mỗi cỡ màn hình, tìm chỗ gãy; mỗi lần đi một đường khác
HOM_NAY=2027-01-01T00:20 python -m pytest tests/test_in_browser.py   # cả bộ, như thể hôm nay là ngày ấy
```

| Phần | Tệp | Giữ điều gì |
| --- | --- | --- |
| **Tài liệu và số** | `test_docs.py`, `test_misleads.py`, `test_why.py`, `test_report_summary.py`, `test_film.py` | Mọi liên kết mở được; mọi con số trong trang, tài liệu và phim khớp với bảng đã đo |
| **Nghe đúng** | `test_browser_engine.py`, `test_light.py`, `test_inference_web.py`, `test_hush.py`, `test_native.py`, `test_place.py` | Trình duyệt, trạm và Python ra cùng một điểm; tổ im tiếng; ong nội không thắp đèn |
| **Trang** | `test_page.py`, `test_farm.py`, `test_quiz.py`, `test_in_browser.py` | Trang dùng được như người nuôi dùng: bảy cỡ màn hình, mất mạng, sổ hỏng, thẻ nhớ trăm tệp |
| **Trạm** | `test_station.py`, `test_mo_tram.py`, `test_zalo.py`, `test_ntfy_that.py`, `test_door.py`, `test_shared_recorder.py`, `test_works.py`, `test_storm.py`, `test_served.py` | Lúc nào nhắn, lúc nào im, kể cả sau khi quay mật hay dời trại; không mất bản ghi hay tin nào, kể cả giữa một cơn bão lỗi; người lạ không vào được sổ |
| **Máy ghi** | `test_may_ghi.py`, `test_micro.py` | Bo giả lập chạy cả tuần; tiếng vào đúng thư mục của tổ |
| **Trên Windows** | `test_launcher.py` | Bấm đúp là mở trang, không đưa ra tệp nào ngoài trang |
| **Học và chấm** | `test_models.py`, `test_features_env.py`, `test_audio_store.py`, `test_download.py`, `test_protocols_eval.py`, `test_field_report.py` | Tổ đem chấm không lọt vào phần học; luật chấm trại thật |

`conftest.py` dựng dữ liệu giả để chạy nhanh, `broken.py` dựng tệp WAV hỏng đủ kiểu, `mau_nghe.json` giữ câu trả lời đúng cho các bản ghi mẫu.

**Bộ thử cũng được đem thử.** Ngày 28/12/2026, mã của trạm bị sửa sai ở 60 chỗ chọn ngẫu nhiên, mỗi lần một chỗ: đổi dấu so sánh, đổi *và* thành *hoặc*, lệch một con số. Các phép thử của trạm nhận ra 40 chỗ. Trong những chỗ lọt lưới, chín chỗ có thể làm hại người dùng, như sổ dự phòng rỗng hay điện thoại đổ chuông ban đêm; nay chỗ nào cũng có phép thử, và cả chín đều bị nhận ra. Những chỗ còn lại là con số tinh chỉnh, dòng in ra màn hình, hay ranh giới đúng một phút.
