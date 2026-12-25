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
| `src/stage.js` | Máy quay, xoay bằng chuột hay ngón tay, tự nghỉ khi không ai nhìn, tự giảm nét trên máy chậm |
| `src/hive.js` | Một thùng: mở nắp, nhấc khung giữa, ong chúa và đàn vây quanh, đèn |
| `src/yard.js` | Cả trại: mỗi thùng một đèn, cỏ, tên tổ |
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

## Cái gì là thật, cái gì là minh họa

> **Mục tiêu:** không ai hiểu nhầm hình vẽ thành số đo.\
> **Điểm nhấn:** chỉ màu đèn, giờ và tình trạng ong chúa là số liệu thật.

| Thật | Minh họa |
| --- | --- |
| Kích thước thùng và khung | Màu gỗ, chân thùng, cỏ |
| Màu đèn theo điểm ngày của tổ S4 từng giờ | Hình dáng máy ghi và hộp đèn: nhóm chưa có thiết bị riêng |
| Lúc nào còn chúa, mất chúa, có chúa mới: theo sổ nuôi | Số ong, đường bay, đường đi trên bánh tổ |
| Chỗ đặt máy: giữa khung cầu ở giữa thùng, như [một nghiên cứu đã làm](https://arxiv.org/abs/2105.10536) | Mức xáo động của ong khi mất chúa: đổi theo điểm ngày để dễ thấy, không phải số đo chuyển động |
| Chấm vàng trên lưng chúa: màu quốc tế của chúa sinh năm 2022, năm ghi dữ liệu | |

Thư viện: [three.js](https://threejs.org) (giấy phép MIT) để vẽ, Blender để dựng và tính bóng. Tệp trong `web/static/hive/` theo giấy phép MIT của kho này.
