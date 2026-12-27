# Góp sức cho Nghe Tổ

> **Mục tiêu:** ai cũng góp được, và góp xong thì mọi con số vẫn kiểm lại được.\
> **Điểm nhấn:** thứ dự án thiếu nhất không phải mã. Nó là một lần mất chúa có ghi ngày, ở một trại thật.

## 1. Người nuôi ong

> **Mục tiêu:** kể lại được trong năm phút.\
> **Điểm nhấn:** lần máy sai có ích không kém lần máy đúng.

| Bạn có | Làm gì |
| --- | --- |
| Vài tổ đã đặt máy | Điền mẫu [Kể lại kết quả ở trại](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/issues/new?template=2-ket-qua-o-trai.yml): đèn báo gì, mở ra thấy gì |
| Ý định thử cho ra con số | Đọc [luật chấm](docs/thu_o_trai.md), rồi điền mẫu [Chốt một phép thử](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/issues/new?template=1-chot-phep-thu.yml) **trước khi** mở tổ đầu tiên |
| Trang hay máy chạy sai | Điền mẫu [Báo lỗi](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/issues/new?template=3-loi.yml) |

Các mẫu này ai cũng xem được, nên đừng ghi địa chỉ nhà, số điện thoại hay tải tiếng ghi âm lên.

## 2. Người viết mã

> **Mục tiêu:** sửa xong là biết ngay có làm hỏng gì không.\
> **Điểm nhấn:** ba bộ phép thử, chừng năm phút, không cần âm thanh gốc.

```bash
pip install -r requirements.txt && python -m pytest       # số, tài liệu, trạm, máy ghi

pip install -e ".[web,dev,browser]" && python -m playwright install --with-deps chromium
python -m pytest tests/test_in_browser.py                 # mở trang thật, dùng như người nuôi

cd web && npm install && npm run lint                     # mã của trang
```

- Sửa gì trong `web/static`, `web/page` hay `src/beehive/keeper.py` thì chạy `python web/build_page.py`: trang và bản lưu khi mất mạng được dựng lại từ đó.
- Phần của người nuôi không có tần số, điểm số hay tên phép đo. Những thứ đó nằm ở phần *Kỹ thuật*; một phép thử giữ điều này.
- Mục nào trong tài liệu cũng mở đầu bằng mục tiêu và điểm nhấn. Chú thích trong mã viết bằng tiếng Anh, chữ người dùng đọc viết bằng tiếng Việt.
- Tệp nào làm việc gì: [gói `beehive`](src/README.md), [trang](web/README.md), [lệnh chạy](scripts/README.md), [kiểm thử](tests/README.md).

## 3. Muốn đổi con số, vạch đèn hay mô hình

> **Mục tiêu:** không ai chọn được con số đẹp sau khi đã nhìn kết quả, kể cả nhóm.\
> **Điểm nhấn:** luật lên kho trước, kết quả lên kho sau; không đạt cũng đăng.

1. Viết câu hỏi, cách đo và cách kết luận ở đầu một tệp trong [`scripts/experiments/`](scripts/experiments/), rồi đẩy lên. Giờ của GitHub làm chứng ([câu 17](docs/phan_bien.md#17-luật-ghi-trước-có-kiểm-chứng-được-không)).
2. Chạy. Bảng kết quả vào `reports/tables/`.
3. Ghi kết quả vào [nhật ký huấn luyện](reports/nhat_ky_huan_luyen.md) và vào câu phản biện liên quan, kèm chỗ tự kiểm.
4. Mô hình chỉ đổi khi có thêm ít nhất 5 lần mất chúa mới, có ghi ngày, ở những ngày và trại khác nhau ([câu 31](docs/phan_bien.md#31-điều-gì-sẽ-làm-nhóm-đổi-kết-luận)).

## 4. Điều kho này không nhận

> **Mục tiêu:** khỏi mất công của bạn.\
> **Điểm nhấn:** điều nào cũng có lý do.

| Không nhận | Vì |
| --- | --- |
| Con số không kèm chỗ tự kiểm | Người đọc không có cách nào biết nó đúng |
| Câu nói quá, như "phát hiện mọi bệnh" | Máy chỉ học chuyện mất chúa; bệnh thì phải mở tổ mới thấy |
| Thứ gửi tiếng hay sổ của trại sang nơi khác | Trang hứa là không gửi, và [trình duyệt giữ lời hứa đó](docs/phan_bien.md#35-ai-xem-được-sổ-và-nghe-được-tiếng-của-trại) |
| Bản ghi mà người ở trại chưa đồng ý cho dùng | Micro trong thùng nghe được cả người đứng cạnh |

Góp vào đây là đồng ý để phần góp mang cùng giấy phép với kho: MIT cho mã, và như [NOTICE.md](NOTICE.md) ghi cho từng phần khác. Lỗ hổng bảo mật thì báo theo [SECURITY.md](SECURITY.md), đừng ghi vào chỗ công khai.
