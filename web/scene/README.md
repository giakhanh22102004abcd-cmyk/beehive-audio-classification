# Mô hình 3D của thùng ong

> **Mục tiêu:** dựng lại được mọi tệp trong `web/static/hive/` từ mã nguồn, không cần tệp nào vẽ tay.\
> **Điểm nhấn:** thùng, khung cầu và ong được dựng bằng mã theo kích thước thật; không dùng ảnh chụp hay mô hình tải về.

| Tệp | Làm gì |
| --- | --- |
| `model/textures.py` | Vẽ vân gỗ thông, đầu gỗ và bánh tổ từ nhiễu và hình học |
| `model/hive.py` | Thùng Langstroth 10 cầu theo mét: 505 × 413 × 244 mm, khung 482 × 232 mm, cách nhau 35 mm; máy ghi, hộp đèn, nắp, chân |
| `model/bee.py` | Ong thợ và ong chúa theo milimét: ba mức chi tiết, sáu chân, cánh có gân |
| `model/export.py` | Tính bóng khuất bằng Blender Cycles, xuất hai tệp glTF và danh sách ô của bánh tổ |
| `src/kit.js` | Vật liệu, ánh sáng, đàn ong nhiều bản |
| `src/stage.js` | Máy quay, xoay bằng chuột hay ngón tay, tự nghỉ khi không ai nhìn. Trên máy chậm tự giảm nét, rồi bớt bóng đổ và lông ong |
| `src/hive.js` | Một thùng: mở nắp, nhấc khung giữa, ong chúa và đàn vây quanh, đèn, vòng sóng chạy theo tiếng đang phát. Cầu có bốn dáng: khỏe, mất chúa, ấu trùng bệnh, có ve |
| `src/yard.js` | Cả trại chia khu: biển tên từng khu, mỗi thùng một đèn, vòng đỏ quanh tổ cần mở, bay tới một khu hay một tổ |
| `pictures.py`, `stills.py`, `icons.py` | Thu nhỏ ảnh, chụp ảnh tĩnh, vẽ biểu tượng ứng dụng |

## Dựng lại

> **Mục tiêu:** một lệnh ra đủ mọi tệp.\
> **Điểm nhấn:** khoảng bốn phút trên máy hai nhân, không cần card đồ họa.

```bash
pip install -r web/scene/requirements.txt      # Python 3.13, có Blender 5.3 dạng thư viện
cd web/scene && npm install && cd ../..
python web/scene/build.py                      # hoặc chỉ một bước: python web/scene/build.py code
python web/build_page.py                       # ghi phiên bản mới của các tệp vào trang
```

Chạy lại từ một bản sao sạch cho ra mô hình và ảnh nền giống hệt từng byte trên cùng một máy. Ảnh tĩnh thì khác nhau đôi chút, vì đàn ong đứng mỗi lần một chỗ.

Ảnh `poster` chụp lúc hai đèn tắt; trang tự vẽ đèn theo màu của giờ đang xem, nên máy không có 3D vẫn thấy đèn đổi màu. Đổi mô hình hay góc nhìn thì chạy `python web/scene/stills.py lights` để lấy lại chỗ của hai đèn, ghi vào `.fd-hero__still` trong `web/static/field.css`.

## Cái gì là thật, cái gì là minh họa

> **Mục tiêu:** không ai hiểu nhầm hình vẽ thành số đo.\
> **Điểm nhấn:** chỉ màu đèn, giờ, tiếng ong và tình trạng ong chúa là thật.

| Thật | Minh họa |
| --- | --- |
| Kích thước thùng và khung | Màu gỗ, chân thùng, cỏ |
| Màu đèn theo điểm ngày của tổ S4 từng giờ | Hình dáng máy ghi và hộp đèn: nhóm chưa có thiết bị riêng |
| Lúc nào còn chúa, mất chúa, có chúa mới: theo sổ nuôi | Số ong, đường bay, đường đi trên bánh tổ |
| Chỗ đặt máy: giữa khung cầu ở giữa thùng, như [một nghiên cứu đã làm](https://arxiv.org/abs/2105.10536) | Mức xáo động của ong khi mất chúa: đổi theo điểm ngày để dễ thấy, không phải số đo chuyển động |
| Tiếng làm vòng sóng chạy: bản ghi thật đang phát | Bốn dáng của cầu ong: vẽ theo [mô tả trong tài liệu thú y](../../reports/chung_cat/tai_lieu.md#25-mở-tổ-nhìn-gì-tài-liệu-cho-người-nuôi-và-thú-y), chưa có cán bộ thú y nào xem lại |
| Màu đèn trong trại mẫu: 29 bản ghi thật, mỗi bản đứng thay một tổ | Trại mẫu có ba khu và chỗ đứng của từng thùng |
| Chấm vàng trên lưng chúa: màu quốc tế của chúa sinh năm 2022, năm ghi dữ liệu | |

Thư viện nằm trong `hive3d.js`: [three.js](https://threejs.org) để vẽ và bộ giải nén của [meshoptimizer](https://github.com/zeux/meshoptimizer), cả hai theo giấy phép MIT, văn bản ở [LICENSE-3d.txt](../static/hive/LICENSE-3d.txt). Blender chỉ là công cụ dựng, không nằm trong kho. Các tệp còn lại trong `web/static/hive/` do nhóm dựng, theo giấy phép MIT của kho này.
