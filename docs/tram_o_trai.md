# Trạm ở trại: máy tự nghe, tự nhắn

> **Mục tiêu:** đặt máy ghi ở mọi tổ, rồi không ai phải bấm gì nữa; điện thoại tự nhận lời nhắc.\
> **Điểm nhấn:** một máy tính nhỏ và một thư mục là đủ. Trạm chấm bằng đúng mô hình và đúng hai vạch của sổ tổ.

```mermaid
flowchart LR
  A["Máy ghi ở tổ 1"] --> F["Thư mục của trại<br/>mỗi tổ một thư mục"]
  B["Máy ghi ở tổ 2"] --> F
  C["Máy ghi ở tổ n"] --> F
  F --> S["Trạm<br/>scripts/tram.py"]
  S --> P["Điện thoại<br/>ntfy hoặc Telegram"]
  S --> W["Trang Nghe Tổ<br/>trong mạng Wi-Fi của trại"]
```

## 1. Cần những gì

> **Mục tiêu:** chuẩn bị đủ trước khi ra trại.\
> **Điểm nhấn:** không cần máy ghi riêng của Nghe Tổ; máy nào lưu được tệp âm thanh có ngày giờ trong tên đều dùng được.

| Thứ | Yêu cầu | Ghi chú |
| --- | --- | --- |
| Máy ghi ở mỗi tổ | Lưu WAV, FLAC, OGG hoặc MP3; tên tệp có ngày giờ | Ví dụ `20261226_060000.wav`. Tên không có ngày giờ thì trạm lấy giờ của tệp |
| Đường đưa tệp về | Thẻ nhớ, Wi-Fi, hay thư mục chia sẻ | Trạm chỉ cần thấy tệp nằm đúng thư mục |
| Một máy tính | Python 3.11 và `requirements.txt` | Đã chạy trên Linux hai nhân: 29 bản ghi hết 7 giây. Chưa thử trên Raspberry Pi |
| Điện thoại | Ứng dụng ntfy hoặc Telegram | Cả hai đều miễn phí |

## 2. Xếp thư mục

> **Mục tiêu:** trạm biết bản ghi nào của tổ nào.\
> **Điểm nhấn:** thư mục con `khoe` chứa tiếng lúc tổ khỏe; thiếu nó thì đèn không sáng.

```text
trai/
  To 1/
    khoe/                       mở tổ thấy chúa và trứng mới, chờ ong yên lại rồi ghi (ít nhất 3 bản, tốt nhất 12 giờ)
      20261216_090000.wav
    20261226_060000.wav         mọi bản ghi sau đó
  To 2/
    khoe/
    ...
  so-tram.json                  sổ của trạm, tự tạo
```

Tên thư mục là tên tổ sẽ hiện trong tin nhắn, đặt sao cho người ở trại nhận ra ngay.

## 3. Chạy

> **Mục tiêu:** có tin đầu tiên trên điện thoại trong mười phút.\
> **Điểm nhấn:** thử một lần với `--mot-lan` trước, thấy đúng rồi mới để chạy liên tục.

1. Trên điện thoại, cài ứng dụng **ntfy**, bấm dấu cộng, đặt tên kênh khó đoán, ví dụ `trai-ong-7f3kq2`. Ai biết tên kênh đều đọc được tin, nên đừng đặt tên dễ như `trai-ong`.
2. Trên máy tính:

```bash
# Windows PowerShell:  $env:NGHE_TO_NTFY = "https://ntfy.sh/trai-ong-7f3kq2"
export NGHE_TO_NTFY=https://ntfy.sh/trai-ong-7f3kq2
python scripts/tram.py D:/trai --mot-lan      # xem một lần rồi thôi
python scripts/tram.py D:/trai                # cứ 5 phút xem một lần
python scripts/tram.py D:/trai --web 8000     # mở thêm trang cho điện thoại cùng Wi-Fi
```

| Muốn gửi tới | Đặt biến | Ghi chú |
| --- | --- | --- |
| ntfy | `NGHE_TO_NTFY` | Địa chỉ đầy đủ của kênh. Có thể tự dựng máy chủ ntfy |
| Telegram | `NGHE_TO_TELEGRAM_TOKEN`, `NGHE_TO_TELEGRAM_CHAT` | Tạo bot bằng BotFather |
| Nơi khác | `NGHE_TO_WEBHOOK` | Nhận một gói JSON: tiêu đề, nội dung, tổ, màu đèn, giờ |

Khóa và tên kênh chỉ nằm trong biến môi trường, không ghi vào sổ, không hiện trên màn hình. Zalo chỉ cho tài khoản doanh nghiệp đã được duyệt gửi tin tự động; ai có tài khoản đó thì nối qua `NGHE_TO_WEBHOOK`, còn không thì dùng nút **Gửi danh sách** trên trang.

## 4. Trạm nhắn khi nào

> **Mục tiêu:** nhắn đúng lúc, không làm phiền.\
> **Điểm nhấn:** đèn phải giữ một màu ba bản ghi liền thì trạm mới nhắn, nên số tin ít hơn hẳn số lần đèn đổi màu.

| Tin | Khi nào |
| --- | --- |
| **Tổ 4: mở ra xem** | Đèn đỏ ba bản ghi liền |
| **Tổ 7: ghi âm thêm** | Đèn vàng ba bản ghi liền, trước đó đang xanh |
| **Tổ 4: đèn đã xanh lại** | Đèn xanh ba bản ghi liền sau khi đã nhắc |
| **Tổ 5: không có bản ghi** | Quá 36 giờ không có tệp mới. Hết pin không được trông giống tổ yên ổn |
| **Việc hôm nay ở trại** | Mỗi sáng một lần, 6 giờ. Tổ cần mở đứng đầu |

Mất mạng thì tin nằm lại trong sổ và gửi ở lần xem sau, riêng cho từng nơi nhận. Tệp hỏng được ghi vào sổ kèm lý do, không làm dừng trạm.

Đem luật này chạy lại trên sổ của bốn tổ thật (điểm lấy từ bản chưa từng nghe tổ đang chấm):

| Tổ | Theo dõi | Lần đèn đổi màu | Tin gửi ra | Trong đó là lời nhắc | Nhắc nhầm | Tin đầu tiên sau khi mất chúa |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| S1 | 30 ngày | 17 | 9 | 5 | 3 | 45 giờ, ghi âm thêm |
| S3 | 7 ngày | 26 | 7 | 5 | 1 | 20 giờ, ghi âm thêm |
| S4 | 21 ngày | 17 | 6 | 4 | 2 | 5 giờ, ghi âm thêm |
| S5 | 6 ngày | 6 | 3 | 2 | 0 | 39 giờ, ghi âm thêm |

Cả bốn tổ mất chúa đều được nhắn, chậm nhất sau 45 giờ. Đổi lại, 6 trong 16 lời nhắc là nhầm. Tổ S1 và S3 mỗi tổ có một lần báo đỏ khi chúa vẫn còn; những lần nhầm còn lại rơi vào lúc đàn đã nhận chúa mới.

Con số ba bản ghi được chọn vì dễ giải thích, không phải vì thử nhiều số rồi lấy số đẹp nhất. Nó chỉ quyết định lúc nhắn, không đổi mô hình hay hai vạch.

## 5. Để trạm tự chạy

> **Mục tiêu:** mất điện, có điện lại là trạm tự nghe tiếp.\
> **Điểm nhấn:** sổ được ghi theo kiểu thay cả tệp, nên cúp điện giữa chừng không làm hỏng sổ cũ.

- **Windows:** mở Task Scheduler, tạo việc chạy khi đăng nhập, chương trình là `python`, tham số là `scripts\tram.py D:\trai`, thư mục bắt đầu là thư mục của kho này.
- **Linux:** tạo một dịch vụ systemd chạy cùng lệnh, đặt `Restart=always` và khai báo biến môi trường trong tệp dịch vụ.

## 6. Giới hạn

> **Mục tiêu:** biết trước chỗ nào trạm có thể sai.\
> **Điểm nhấn:** trạm làm cho việc nhắc tự động, không làm cho mô hình chính xác hơn.

- Độ đúng của đèn là độ đúng của mô hình: 81 trên 100 lần so ở tổ chưa từng nghe, 56 ở một trại lạ. Xem [câu hỏi phản biện](phan_bien.md).
- Trang mở bằng `--web` không có mật khẩu: ai cùng mạng Wi-Fi đều xem được. Đừng mở cổng này ra Internet.
- Trạm chưa được chạy dài ngày ở một trại thật. Phần đã thử: tệp âm thanh thật đi qua mô hình thật, tin gửi tới một máy chủ giả đứng thay ntfy, và [bộ kiểm thử](../tests/test_station.py) cho từng luật ở trên.
