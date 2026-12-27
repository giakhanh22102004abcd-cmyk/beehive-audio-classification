# Giữ kín và báo lỗ hổng

> **Mục tiêu:** biết thứ gì của trại được giữ kín, kín tới đâu, và thấy lỗ hổng thì báo ở đâu.\
> **Điểm nhấn:** micro trong thùng nghe được cả người đứng cạnh, nên mặc định tiếng không rời khỏi máy của trại.

## Kín tới đâu

> **Mục tiêu:** nói đúng mức, không hứa quá.\
> **Điểm nhấn:** chỉ dùng trang thì không gì đi ra ngoài; có trạm thì khóa chặn được người tò mò, chưa chặn được người rành mạng.

| Phần | Giữ kín bằng gì | Chưa giữ được gì |
| --- | --- | --- |
| Trang | Phân tích ngay trong trình duyệt; một dòng dặn trình duyệt chặn mọi đường gửi sang nơi khác | Người cầm máy mở được sổ |
| Trạm ở trại | Mã sáu số, mỗi điện thoại nhập một lần; sai mười lần trong mười phút thì ngừng nhận máy mới | Trang của trạm chạy bằng `http`, không mã hóa: ai nghe lén được mạng Wi-Fi thì đọc được |
| Tin nhắn | Mặc định chỉ có chữ, không kèm tiếng | Tin đi qua máy chủ của ntfy, Zalo hoặc Telegram; ai biết tên kênh ntfy thì đọc được |
| Khóa bot Zalo, Telegram | Nằm ở máy trạm, không in ra màn hình, không vào nhật ký | Ai mở được máy trạm thì lấy được |

Chưa ai ngoài nhóm soi phần này. Từng cách vào đã thử: [câu 35](docs/phan_bien.md#35-ai-xem-được-sổ-và-nghe-được-tiếng-của-trại).

## Thấy lỗ hổng thì báo thế nào

> **Mục tiêu:** nhóm biết trước, người khác chưa biết cách làm.\
> **Điểm nhấn:** báo ở chỗ kín trước; chỉ nói có lỗi, chưa nói lỗi ở đâu.

1. Ở thẻ **Security** của kho, có nút **Report a vulnerability** thì bấm vào đó: chỉ nhóm đọc được.
2. Không thấy nút đó thì mở một [issue](https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification/issues/new) chỉ ghi "có lỗ hổng, xin chỗ liên lạc kín". Đừng ghi cách làm, đừng kèm tệp.
3. Đừng gửi mã sáu số, khóa bot hay tên kênh ntfy đang dùng thật, ở bất cứ đâu.

Chỉ bản mới nhất trên nhánh `main` được sửa. Thư viện có lỗ hổng đã biết thì soi bằng lệnh ở [trang vận hành](docs/quan_ly_van_hanh.md#6-chạy-lại-từ-đầu).
