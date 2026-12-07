# Thiết kế ứng dụng web Nghe Tổ

## 1. Ai dùng và để làm gì

**Người dùng:** người nuôi ong có vài chục thùng, không có thời gian mở từng thùng mỗi tuần để tìm ong chúa.
Họ có điện thoại hoặc máy ghi âm, đặt được micro sát thùng, nhưng không đọc phổ âm thanh.

**Việc họ cần làm xong:** từ một bản ghi vài phút ở một tổ, biết ngay tổ đó **bình thường**, **nghi mất ong
chúa** hay **không nghe thấy ong**, và nên làm gì tiếp. Ứng dụng không thay việc mở tổ; nó giúp chọn tổ nào mở
trước.

**Trang web chỉ dành cho người dùng.** Nó nói cách dùng và cách đọc kết quả bằng lời thường; không có số đo độ
chính xác, nhãn tay hay so sánh mô hình. Phần đánh giá kỹ thuật nằm trong `README.md`,
[01_bao_cao_du_an.md](01_bao_cao_du_an.md) và `reports/results.md`.

## 2. Nguyên tắc

1. **Kết luận trước, chi tiết sau.** Khối đầu tiên của mỗi kết quả là một câu kết luận và một việc cần làm;
   dải màu theo thời gian và phổ âm nằm bên dưới.
2. **Không giấu sự không chắc chắn.** Đoạn 2 giây có xác suất dưới ngưỡng được tô nhạt; câu kết luận nói rõ
   bao nhiêu đoạn đã dùng. Ngưỡng chọn trên tập validation (đoạn trên ngưỡng đúng ít nhất 90 %).
3. **Số trên trang là số kho mã đo được.** `web/build_page.py` điền số đếm và thời gian phân tích từ
   `reports/results.json` và `web/static/data/index.json`; không có số gõ tay.
4. **Kết quả mẫu kiểm chứng được.** 38 kết quả có sẵn (35 bản ghi 10 phút và 3 đoạn mẫu 1 phút) do mô hình được
   huấn luyện lại **không có bản ghi đó** chấm (năm phần chia theo bản ghi, `scripts/09_recording_folds.py`). Cạnh
   mỗi kết luận, trang hiện "Thực tế đã ghi" và "Khớp / Chưa khớp"; tiêu đề phần `#phan-tich` nêu số bản ghi khớp.
   Mô hình đã nghe bản ghi khác của cùng tổ, cùng ngày; kết quả trên tổ và ngày chưa nghe nằm ở
   [04_bang_chung_ung_dung.md](04_bang_chung_ung_dung.md), không nằm trên trang.
7. **Trang chỉ dành cho người dùng.** Không có mã lệnh, sơ đồ mô hình hay đánh giá kỹ thuật trên trang; câu chữ
   nói việc cần làm. Đánh giá kỹ thuật nằm ở README, `docs/` và trang Notion.
8. **Nói "Chưa chắc" khi chưa chắc.** Kết luận sát ngưỡng, bản ghi quá ngắn hoặc quá nửa số đoạn mô hình không
   chắc được gắn chip "Chưa chắc" và lời khuyên ghi lại (`beehive.inference.verdict`).
9. **Tự kiểm chứng trên tổ của mình.** Với tệp tải lên, ô "Bạn mở tổ thấy gì?" ghi lại điều người nuôi thấy khi
   mở tổ và đếm "Đã xác nhận n bản ghi, Nghe Tổ khớp m"; số đếm lưu trong trình duyệt của máy đó.
5. **Chạy được ở hai chế độ.** Mở `web/static` như trang tĩnh (GitHub Pages): xem 38 kết quả. Chạy
   `python web/server.py`: tải tệp của mình lên và phân tích bằng mô hình thật.
6. **Tệp của người dùng không rời máy.** Máy chủ chạy ở `127.0.0.1`, đọc tệp trong bộ nhớ, không lưu.

## 3. Bố cục trang

Mỗi phần chiếm một màn hình (1440 x 900), thứ tự theo câu hỏi người dùng đặt ra:

| Phần | Câu hỏi được trả lời | Nội dung |
| :--- | :--- | :--- |
| Đầu trang | Đây là gì, cho ai? | Tiêu đề nêu loại sản phẩm và người dùng; một con số thật (thời gian phân tích bản ghi 10 phút); nút "Phân tích bản ghi"; khung cửa sổ ứng dụng với kết luận thật của sáu bản ghi và thẻ kết quả một tổ |
| `#phan-tich` | Nó làm được gì với bản ghi thật? | Ứng dụng chạy thật: danh sách 38 bản ghi bên trái, kết quả bản ghi đang mở bên phải kèm đối chiếu với thực tế, nút thu âm và nút tải tệp lên; tiêu đề nêu số bản ghi khớp thực tế |
| `#cach-dung` | Tôi dùng thế nào? | Ba bước: ghi âm ở tổ, Nghe Tổ chấm từng đoạn 2 giây (thẻ ô màu lấy từ hai phút đầu của một bản ghi thật), mở tổ khi có cảnh báo |
| `#tuyen-bo` | Vì sao nghe được? | Một câu lớn: tổ mất chúa kêu khác hẳn |
| `#doc-ket-qua` | Kết quả nói gì, tôi làm gì? | Ba kết luận và việc cần làm với mỗi kết luận; đoạn tô nhạt, rê chuột, tải CSV |
| `#cau-hoi` | Còn băn khoăn gì? | Không thay việc mở tổ; ghi âm thế nào cho đúng; khi nào báo chưa chắc; tệp có bị gửi đi không; có cần máy mạnh không |
| Cuối trang | Làm gì tiếp? | Nhắc lại nút "Phân tích bản ghi" |

## 4. Màn hình phân tích

```
┌──────────────────────── Nghe Tổ / Bản ghi  [Thu âm] [Tải tệp lên] ┐
│ Tất cả 38      │ T1  Mẫu 1 phút: tổ có ong chúa     Bình thường   │
│ ● Mất chúa?    │ T3  Mẫu 1 phút: tổ mất ong chúa    Mất chúa?     │
│ ● Bình thường  │ T1  Tổ 1 · 12/06/2018              Bình thường   │
│ ● Không có ong │ ...                                               │
├─────────────────────────────────────────────────────────────────────┤
│ Tổ 3 · 15/07/2017                                    [Tải CSV]    │
│ ▶ ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━ 1:00 (mẫu có âm thanh)│
│ ┃ Kết luận: Nghi mất ong chúa                                      │
│ ┃ 22 / 28 đoạn có tiếng ong nghe như tổ mất chúa.                 │
│ ┃ Việc cần làm: mở tổ trong 1-2 ngày, tìm ong chúa, trứng, mũ chúa │
│ ■ Bình thường 4  ■ Mất chúa 22  ■ Không có ong 2                   │
│ Từng đoạn ▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮▮                           │
│ Phổ       ░░░░░░░░░░░░░░░░░░░░░░░░░░░░░                           │
│          0:00        0:15        0:30        0:45        1:00      │
│ Rê chuột lên dải màu để xem từng đoạn 2 giây.                      │
└─────────────────────────────────────────────────────────────────────┘
```

(Con số trong hình minh họa chỉ để chỉ chỗ; số thật nằm ở trang.)

- **Kết luận cả bản ghi** (`beehive.inference.verdict`): nếu từ một nửa số đoạn trở lên là "không có ong" thì
  kết luận không có ong; nếu không, trong các đoạn có tiếng ong mà từ một nửa trở lên là "mất chúa" thì kết luận
  nghi mất ong chúa; còn lại là bình thường. Đoạn gần như im lặng được tính là không có ong mà không qua mô hình.
- **Dải màu**: mỗi ô là một đoạn 2 giây; ô nhạt là đoạn máy chưa chắc (dưới ngưỡng). Rê chuột (hoặc chạm) hiện
  thời điểm và kết luận của đoạn đó.
- **Tải CSV**: mỗi dòng một đoạn: `start_s,end_s,label,p_bee,p_noqueen,p_nobee,sure`.
- **Thu âm** (cần máy chủ và quyền dùng micro): bấm để thu, bấm lần nữa để dừng; nút hiện thời gian đang thu. Bản thu dài ít nhất 4 giây, tối đa 10 phút, được đưa thẳng vào phân tích như một tệp tải lên. Trình duyệt được yêu cầu tắt khử ồn, khử vọng và tự chỉnh âm lượng để tiếng ong không bị lọc mất.
- **Tải tệp lên** (cần máy chủ): nhận WAV, FLAC, OGG, MP3, tối đa 200 MB và 30 phút; lỗi được nói bằng tiếng
  Việt (sai định dạng, tệp hỏng, quá ngắn, quá dài, mất kết nối máy chủ).

## 5. Màu, chữ và chuyển động

- **Ba màu lớp** (dùng ở mọi chip, dải màu, chú giải): bình thường `#257de0`, mất chúa `#f47230`, không có ong
  `#00b894`. Đã kiểm tra bằng bộ kiểm tra bảng màu của skill dataviz cho cả ba cặp (khoảng cách màu với người mù
  màu đạt); độ tương phản với nền ở mức cảnh báo nên mọi màu luôn đi kèm chữ, không bao giờ chỉ có màu.
- **Nền và chữ**: bảng màu xanh xám nhạt với một màu nhấn xanh lục đậm, để ba màu lớp là những điểm sáng duy nhất
  trên trang. Phông Geist và Geist Mono (có đủ dấu tiếng Việt).
- **Chuyển động**: đầu trang hiện dần một lần khi tải; thẻ kết quả ở đầu trang hiện từng dòng; nền đầu trang là
  hiệu ứng lụa gợn chậm, trên đó hai con ong 3D bay và bám theo con trỏ (`web/static/bee/bee.js`: mô hình dựng
  bằng hàm khoảng cách trong shader WebGL, không dùng thư viện 3D; khi không có WebGL thì hiện ảnh tĩnh
  `bee/bee-still.png`); câu lớn ở `#tuyen-bo` gợn theo con trỏ. Tất cả tắt khi hệ điều hành bật "giảm chuyển
  động".

## 6. Khả năng tiếp cận

- Danh sách bản ghi là các nút thật (`<button>`), dùng được bằng bàn phím; bộ lọc có `aria-pressed`.
- Màn hình hẹp (dưới 640 px): danh sách thay bằng ô chọn (`<select>`); dải màu ẩn nhãn hàng.
- Mọi hình minh họa có `role="img"` và nhãn mô tả; dòng chi tiết đoạn có `aria-live="polite"`.
- Thông báo lỗi và hướng dẫn khi chưa chạy máy chủ hiện trong một hộp `role="status"`.

## 7. Cách trang được dựng

- Bộ giao diện: skill tasteskill 2.5.1 (giấy phép MIT, chép vào `web/static/assets/`). Bố cục, bảng màu, phông,
  kiểu nút, kiểu đầu trang, hiệu ứng và "khoảnh khắc" được **chia ngẫu nhiên** bằng công cụ của skill (không chọn
  theo ý thích), ghi ở dòng 2 của `web/static/.taste-skill/plan.md` và trong chú thích đầu thẻ `<body>`.
- Khung trang: `web/page/index.template.html`; `python web/build_page.py` điền số liệu và ghi
  `web/static/index.html`.
- Logic ứng dụng: `web/static/app.js` (không dùng thư viện), máy chủ: `web/server.py` (FastAPI).
- Kiểm tra: các script kiểm tra của skill (chữ, bố cục ở 1440 / 1024 / 768 / 390 px, tốc độ, cổng kiểm tra cuối)
  và `tests/test_web.py`.
