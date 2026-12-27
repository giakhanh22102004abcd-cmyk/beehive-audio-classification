# Mô hình 3D của thùng ong

> **Mục tiêu:** dựng lại được mọi tệp trong `web/static/hive/` từ mã nguồn, không cần tệp nào vẽ tay.\
> **Điểm nhấn:** thùng, khung cầu và ong được dựng bằng mã theo kích thước thật; không dùng ảnh chụp hay mô hình tải về.

| Tệp | Làm gì |
| --- | --- |
| `model/textures.py` | Vẽ vân gỗ thông, đầu gỗ và bánh tổ từ nhiễu và hình học |
| `model/hive.py` | Thùng Langstroth 10 cầu theo mét: 505 × 413 × 244 mm, khung 482 × 232 mm, cách nhau 35 mm; khung gỗ 100 × 100 × 20 mm bọc lưới thép mắt 3,2 mm có micro bên trong, hộp đèn, nắp, chân |
| `model/bee.py` | Ong thợ và ong chúa theo milimét: ba mức chi tiết, sáu chân, cánh có gân |
| `model/export.py` | Tính bóng khuất bằng Blender Cycles, xuất hai tệp glTF và danh sách ô của bánh tổ |
| `src/kit.js` | Vật liệu, ánh sáng, đàn ong nhiều bản; vân mịn của gỗ, vẽ ngay trong trình duyệt nên không phải tải thêm |
| `src/stage.js` | Máy quay, xoay bằng chuột hay ngón tay, tự nghỉ khi không ai nhìn. Máy còn sức thì tự tăng nét tới khoảng gấp đôi màn hình; máy chậm thì tự giảm nét, rồi bớt bóng đổ và lông ong. Máy không có card đồ họa, hay đường mạng tính tiền, thì trang để ảnh tĩnh, bấm *Xem mô hình 3D* mới vẽ |
| `src/comb.js` | Từng lỗ của bánh tổ khi nhìn gần: gờ sáp, đáy ba cánh, trứng, ấu trùng lớn dần, nắp nhộng có thớ, mũ chúa. Nắng chỉ rọi tới đáy lỗ khi cầu được nghiêng, tính cho từng điểm ảnh |
| `src/opening.js` | Tám động tác mở tổ: cái gì đi trước, theo đường nào, dao và bình khói làm gì lúc đó. Nhảy cóc động tác thì các phần vẫn mở và đóng đúng thứ tự |
| `src/tools.js` | Bình khói phì phò, dao mở thùng, chổi, mũ lưới; khói, mũi tên chỉ đường, vệt nắng |
| `src/print.js` | Tên tổ sơn trên thùng, chữ khắc trên khung của micro |
| `src/hive.js` | Một thùng: ghép các phần trên, ong chúa và đàn vây quanh, đèn, vòng sóng chạy theo tiếng đang phát. Cầu có năm dáng: khỏe, mất chúa, ấu trùng bệnh, có ve, ong chết trước cửa |
| `src/yard.js` | Cả trại chia khu, trên cỏ và đất thật mắt: cỏ mọc thành bụi, trong khu thì cắt ngắn, lối đi trơ đất, bóng lá chỉ rơi ngoài khu, gầm thùng tối. Biển tên từng khu, mỗi thùng một đèn, vòng đỏ quanh tổ cần mở, vạch chỉ lượt đi; tên tổ không đè lên nhau và không bị mép hình cắt; bay tới một khu hay một tổ |
| `src/bushes.js` | Bụi cây phía sau và hai bên trại: mỗi bụi là một khối tối phủ nhiều cành lá nhỏ. Chỗ gần vẽ trước, chỗ khuất không vẽ, nên khung hình không chậm đi; lá vẽ ngay trong trình duyệt, không phải tải thêm |
| `src/engine.js` | Máy nổ nhỏ dài 62 cm cạnh một thùng, chỗ quá gần và chỗ xa gấp ba. Chỉ để chụp ảnh `place.webp`, không nằm trong tệp mà trang phải tải |
| `pictures.py`, `stills.py`, `icons.py` | Thu nhỏ ảnh, chụp ảnh tĩnh, vẽ biểu tượng ứng dụng |

## Dựng lại

> **Mục tiêu:** một lệnh ra đủ mọi tệp.\
> **Điểm nhấn:** khoảng sáu phút trên máy hai nhân, không cần card đồ họa.

```bash
pip install -r web/scene/requirements.txt      # Python 3.13, có Blender 5.3 dạng thư viện
cd web/scene && npm install && cd ../..
python web/scene/build.py                      # hoặc chỉ một bước: python web/scene/build.py code
python web/build_page.py                       # ghi phiên bản mới của các tệp vào trang
```

Chạy lại từ một bản sao sạch cho ra mô hình và ảnh nền giống hệt từng byte trên cùng một máy. Sang máy có bộ xử lý khác, chỉ tấm bóng khuất `light.webp` lệch nhẹ: trung bình chưa tới 0,1 trên 255 mức sáng. Ảnh tĩnh thì khác nhau đôi chút, vì đàn ong đứng mỗi lần một chỗ. Ảnh tĩnh được vẽ to gấp đôi rồi thu lại cho nét; mỗi động tác có một ảnh `move-*.webp`, dùng khi máy không có 3D và trong [hướng dẫn cho người nuôi](../../docs/huong_dan_nguoi_nuoi.md#6-mở-tổ-tám-động-tác).

Ảnh `poster` chụp lúc đèn tắt; trang tự vẽ đèn theo màu của giờ đang xem, nên máy không có 3D vẫn thấy đèn đổi màu. Đổi mô hình hay góc nhìn thì chạy `python web/scene/stills.py lights` để lấy lại chỗ của đèn, ghi vào `.fd-hero__still` trong `web/static/css/field.css`.

## Phim giới thiệu

> **Mục tiêu:** kể cả dự án trong 95 giây bằng chính các hình 3D và số đo của trang.\
> **Điểm nhấn:** mọi con số trong phim đọc thẳng từ báo cáo. Báo cáo đổi mà phim chưa quay lại thì bộ kiểm báo lỗi.

```bash
python web/scene/film/film.py look open 12     # xem trước một hình, ở giây 12 của cảnh mở tổ
python web/scene/film/film.py                  # quay cả phim, chừng một giờ trên máy hai nhân; cần ffmpeg
```

Chín cảnh, mỗi cảnh một tệp trong `work/film/`: sửa cảnh nào thì chỉ quay lại cảnh đó (`film.py scene open`), rồi ghép. `film.py` giữ lời và số, `film.js` dựng cảnh, `film.html` là nền chữ. Tiếng trong phim là hai bản ghi thật của tổ S4. Phim nằm ở `web/static/film/`; trang chỉ tải khi có người bấm xem.

## Cái gì là thật, cái gì là minh họa

> **Mục tiêu:** không ai hiểu nhầm hình vẽ thành số đo.\
> **Điểm nhấn:** chỉ màu đèn, giờ, tiếng ong và tình trạng ong chúa là thật.

| Thật | Minh họa |
| --- | --- |
| Kích thước thùng và khung | Màu gỗ, chân thùng, cỏ, bụi cây, máy nổ trong ảnh thử chỗ ồn |
| Màu đèn theo điểm ngày của tổ S4 từng giờ | Hình dáng micro và hộp đèn: nhóm chưa có thiết bị riêng. Khung gỗ và lưới thép thì đúng cỡ [hướng dẫn](../../docs/huong_dan_nguoi_nuoi.md#1-đặt-máy-ghi) khuyên dùng |
| Lúc nào còn chúa, mất chúa, có chúa mới: theo sổ nuôi | Số ong, đường bay, đường đi trên bánh tổ |
| Chỗ đặt máy: giữa khung cầu ở giữa thùng, như [một nghiên cứu đã làm](https://arxiv.org/abs/2105.10536) | Mức xáo động của ong khi mất chúa: đổi theo điểm ngày để dễ thấy, không phải số đo chuyển động |
| Kích thước bình khói, dao, trứng (dài 1,55 mm), lỗ tổ (rộng 5,35 mm) | Tám động tác: dựng theo sách hướng dẫn, tay người được bỏ đi cho dễ thấy |
| Tiếng làm vòng sóng chạy: bản ghi thật đang phát | Các dáng của cầu ong: vẽ theo [mô tả trong tài liệu thú y](../../reports/chung_cat/tai_lieu.md#25-mở-tổ-nhìn-gì-tài-liệu-cho-người-nuôi-và-thú-y), chưa có cán bộ thú y nào xem lại |
| Màu đèn trong trại mẫu: 29 bản ghi thật, mỗi bản đứng thay một tổ | Trại mẫu có ba khu và chỗ đứng của từng thùng |
| Chấm vàng trên lưng chúa: màu quốc tế của chúa sinh năm 2022, năm ghi dữ liệu | |

Thư viện nằm trong `hive3d.js`: [three.js](https://threejs.org) để vẽ và bộ giải nén của [meshoptimizer](https://github.com/zeux/meshoptimizer), cả hai theo giấy phép MIT, văn bản ở [LICENSE-3d.txt](../static/hive/LICENSE-3d.txt). Blender chỉ là công cụ dựng, không nằm trong kho. Các tệp còn lại trong `web/static/hive/` do nhóm dựng, theo giấy phép MIT của kho này.
