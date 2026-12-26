# Trạm ở trại: máy tự nghe, tự nhắn

> **Mục tiêu:** đặt máy ghi ở mọi tổ, rồi không ai phải bấm gì nữa; điện thoại tự nhận lời nhắc.\
> **Điểm nhấn:** một máy tính nhỏ và một thư mục là đủ. Tin nhắn nói tổ nào ở khu nào, nghi chuyện gì, vì sao, phải làm gì; bấm vào tin là mở đúng tổ đó.

```mermaid
flowchart LR
  A["Máy ghi ở tổ 1"] --> F["Thư mục của trại<br/>mỗi khu, mỗi tổ một thư mục"]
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
| Máy ghi ở mỗi tổ | Mỗi giờ ghi 5 phút; lưu WAV hoặc FLAC, không có thì MP3 từ 128 kbps; tên tệp có ngày giờ | Ví dụ `20261226_060000.wav`. Tên không có ngày giờ thì trạm lấy giờ của tệp. AudioMoth: *Sample rate* 16 kHz, *Sleep duration* 3300, *Recording duration* 300. Micro trong tổ, máy ngoài vách: [hướng dẫn, mục 1](huong_dan_nguoi_nuoi.md#1-đặt-máy-ghi) |
| Đường đưa tệp về | Thẻ nhớ, Wi-Fi, hay thư mục chia sẻ | Trạm chỉ cần thấy tệp nằm đúng thư mục |
| Một máy tính | Python 3.11 và `requirements.txt` | Đã chạy trên Linux hai nhân: 29 bản ghi hết 7 giây. Chưa thử trên Raspberry Pi |
| Điện thoại | Ứng dụng ntfy hoặc Telegram | Cả hai đều miễn phí |

## 2. Xếp thư mục

> **Mục tiêu:** trạm biết bản ghi nào của tổ nào, ở khu nào.\
> **Điểm nhấn:** thư mục con `khoe` chứa tiếng lúc tổ khỏe; thiếu nó thì đèn không sáng.

```text
trai/
  Khu A/                          mỗi khu một thư mục
    To 1/                         trong đó mỗi tổ một thư mục
      khoe/                       mở tổ thấy chúa và trứng mới, chờ ong yên lại rồi ghi (ít nhất 3 bản, tốt nhất 12 giờ)
        20261216_090000.wav
      20261226_060000.wav         mọi bản ghi sau đó
    To 2/
      khoe/
      ...
  Khu B/
    ...
  so-tram.json                    sổ của trạm, tự tạo
```

- Tin nhắn gọi tổ theo tên thư mục: thư mục `To 1` thì tin viết *Tổ 1, khu A*; tên riêng như `thùng vàng` giữ nguyên. Trang cũng đọc tên theo đúng cách đó.
- Trại nhỏ không chia khu thì bỏ bớt một tầng: để thẳng `trai/To 1/`.
- Dời tổ sang khu khác thì kéo cả thư mục của tổ sang khu mới. Sổ của tổ đi theo, không phải nghe lại từ đầu.
- Máy ghi một mạch nhiều giờ vào một tệp: tệp dài hơn 30 phút thì trạm nghe năm phút đầu của mỗi giờ, cỡ bằng dữ liệu nhóm đã đo.
- Máy AudioMoth thường ghi giờ quốc tế (UTC) và để lại ghi chú trong tệp WAV. Trạm đọc ghi chú đó rồi đổi sang giờ của máy tính; tên tệp giữ nguyên. Phần này mới thử trên tệp dựng theo đúng kiểu ghi chú ấy, chưa có máy thật để thử.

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
| Nơi khác | `NGHE_TO_WEBHOOK` | Nhận một gói JSON: tiêu đề, nội dung, tổ, khu, màu đèn, giờ, đường dẫn mở tổ |

Khóa và tên kênh chỉ nằm trong biến môi trường, không ghi vào sổ, không hiện trên màn hình. Zalo chỉ cho tài khoản doanh nghiệp đã được duyệt gửi tin tự động; ai có tài khoản đó thì nối qua `NGHE_TO_WEBHOOK`, còn không thì dùng nút **Gửi danh sách** trên trang.

## 4. Trạm nhắn gì, khi nào

> **Mục tiêu:** đọc tin là đi được ngay, không phải mở máy tính.\
> **Điểm nhấn:** đèn phải giữ một màu ba bản ghi liền thì trạm mới nhắn, nên số tin ít hơn hẳn số lần đèn đổi màu.

Một tin thật, trạm vừa nghe xong mười hai bản ghi của một tổ mất chúa:

```text
Tổ 1, khu A: ong chúa có vấn đề
Vì sao: 4 giờ nay đàn kêu khác nhiều so với lúc khỏe.
Làm gì: mở tổ hôm nay hoặc ngày mai. Tìm ong chúa, trứng mới, mũ chúa.
Nghe thử: tệp 20261225_235429.ogg, giây 5 đến 10.
Máy có thể nhầm. Mở tổ mới biết chắc.
```

Chạy kèm `--web` thì bấm vào tin là trang mở đúng tổ đó: hình 3D của thùng, tiếng lúc khỏe và lúc máy báo, bốn chỗ cần nhìn. Điện thoại phải đang dùng Wi-Fi của trại.

| Tin | Khi nào |
| --- | --- |
| **Tổ 4, khu A: ong chúa có vấn đề** | Đèn đỏ ba bản ghi liền |
| **Tổ 7, khu B: tiếng hơi lạ** | Đèn vàng ba bản ghi liền, trước đó đang xanh |
| **Tổ 4, khu A: đèn đã xanh lại** | Đèn xanh ba bản ghi liền sau khi đã nhắc |
| **Tổ 5, khu B: không có bản ghi** | Quá 36 giờ không có tệp mới. Hết pin không được trông giống tổ yên ổn |
| **Trại hôm nay, 26/12: 2 tổ cần mở (khu A)** | Mỗi sáng một lần, 6 giờ. Mỗi tổ cần mở một dòng, kèm khu và lý do. Tổ nào ghi bằng tệp nén mạnh quá thì có thêm dòng nhắc chỉnh lại máy ghi |

Trạm chỉ nhắn chuyện ong chúa. Nó chưa nghe ra bệnh ấu trùng hay ve, nên không có tin nào nói tổ bị bệnh.

Mất mạng thì tin nằm lại trong sổ và gửi ở lần xem sau, riêng cho từng nơi nhận. Tệp hỏng được ghi vào sổ kèm lý do, không làm dừng trạm.

Đem luật này chạy lại trên sổ của bốn tổ thật (điểm lấy từ bản chưa từng nghe tổ đang chấm):

| Tổ | Theo dõi | Lần đèn đổi màu | Tin gửi ra | Trong đó là lời nhắc | Nhắc nhầm | Tin đầu tiên sau khi mất chúa |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| S1 | 30 ngày | 17 | 9 | 5 | 3 | 45 giờ, tiếng hơi lạ |
| S3 | 7 ngày | 26 | 7 | 5 | 1 | 20 giờ, tiếng hơi lạ |
| S4 | 21 ngày | 17 | 6 | 4 | 2 | 5 giờ, tiếng hơi lạ |
| S5 | 6 ngày | 6 | 3 | 2 | 0 | 39 giờ, tiếng hơi lạ |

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
- Trang mở bằng `--web` không có mật khẩu: ai cùng mạng Wi-Fi đều xem được sổ và nghe được bản ghi của các tổ. Đừng mở cổng này ra Internet.
- Trạm chưa được chạy dài ngày ở một trại thật. Phần đã thử: tệp âm thanh thật của ba tổ ở hai khu đi qua mô hình thật, bấm tin rồi mở đúng tổ trên trang cỡ điện thoại, tin gửi tới một máy chủ giả đứng thay ntfy, và [bộ kiểm thử](../tests/test_station.py) cho từng luật ở trên.
