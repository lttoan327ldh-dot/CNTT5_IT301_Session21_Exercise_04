# Phân tích và thiết kế: cước taxi Vinasun

Quãng đường lưu theo **đơn vị 0,1 km** dưới dạng số nguyên (12.5 km là 125). `LIMITS = [10, 100, 300]` là ba ngưỡng (đến 1 km, đến 10 km, đến 30 km), nên có 4 bậc (chỉ số 0 đến 3). `RATES["4"]` và `RATES["7"]` là đơn giá bốn bậc (đồng/km) của xe 4 và 7 chỗ.

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| Menu chính | Lựa chọn: `str` | Chạy chức năng 1 đến 5 (tiêu đề menu hiện loại xe đang chọn) | Khác 1-5: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |
| 1. Xem bảng cước | không có | `Bậc 1 (đến 1.0 km): 12.000đ/km` ... `Bậc 4 (trên 30.0 km): 11.000đ/km` của loại xe đang chọn | không có lỗi |
| 2. Chọn loại xe | `4` hoặc `7`: `str` | `Đang tính cho xe 7 chỗ`; chương trình bắt đầu với xe 4 chỗ | `Lỗi: Loại xe phải là 4 hoặc 7` (loại xe không đổi) |
| 3. Tính cước một chuyến | Quãng đường (km): `str` | `12.5 km \| bậc 3 \| 188.200đ` | Bẫy 2: `0`, `0.0`, `1000`, `12.55`, `1,5`, `5.`, `.5`, chữ, rỗng, âm → `Lỗi: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân`, không tính. Bẫy 1: đúng ngưỡng `1`, `10`, `30` km thuộc bậc dưới; `10.1` km sang bậc 3 |
| 4. Tính cước nhiều chuyến | Chuỗi `12.5; 0.8; 31` (cách nhau dấu `;`, bỏ phần rỗng) | Mỗi chuyến một dòng như trên, rồi `Tổng 3 chuyến: 703.100đ` (xe 7 chỗ) | Bẫy 4: một chuyến sai → `Lỗi: Chuyến thứ 2: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân`, **không in chuyến nào, không in tổng**; không có chuyến nào → `Lỗi: Chưa nhập chuyến nào` |
| 5. Thoát | không có | `Tạm biệt!` | Hết dữ liệu nhập (EOF) cũng thoát gọn |

Các hàm: `check_car(text)` trả `"4"`/`"7"`; `parse_km(text)` trả số nguyên theo 0,1 km (1 đến 9999); `tier_of(tenths)` trả bậc 0 đến 3; `fare(car, tenths)` trả cước (đồng); `many_trips(car, text)` trả list `(quãng đường, bậc, cước)`. Hàm nghiệp vụ không `input()`/`print()`; lỗi là `ValueError`, `main` bắt lại và in `Lỗi: <thông báo>`.

## 2. Luồng chương trình và menu phụ

```
car = "4"                                    # bắt đầu với xe 4 chỗ
lặp mãi:
    in menu (kèm loại xe); đọc lựa chọn
    thử:
        "1": in bảng cước của car
        "2": đọc loại xe ("4" hoặc "7") -> check_car -> car = kết quả; in "Đang tính cho xe <car> chỗ"
        "3": đọc quãng đường -> parse_km -> in "<km> | bậc <tier_of + 1> | <fare>"
        "4": đọc chuỗi các chuyến -> many_trips (đủ hay không in gì) -> in từng chuyến, rồi "Tổng <n> chuyến: <tổng>"
        "5": in "Tạm biệt!"; dừng
        khác: in "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
    bắt ValueError: in "Lỗi: " + thông báo
    bắt EOFError: thoát gọn
```

## 3. `bisect_left` hay `bisect_right` cho quy tắc "đến"

Quy tắc "đến 10 km" **gồm** 10 km, tức ngưỡng thuộc **bậc dưới**. `bisect_left(LIMITS, x)` trả số ngưỡng **nhỏ hơn hẳn** `x`, nên `x` bằng một ngưỡng thì không tính ngưỡng đó và `x` ở lại bậc dưới: đúng quy tắc. `bisect_right(LIMITS, x)` đếm cả ngưỡng **bằng** `x`, đẩy đúng quãng đường ngưỡng sang bậc trên: sai. Vậy dùng **`bisect_left`**.

Bảng bậc (chỉ số 0 đến 3; kiểm chứng bằng chạy thật; đơn vị 0,1 km là 10, 11, 100, 101, 300, 301):

| Quãng đường | 0,1 km | `bisect_left` | `bisect_right` | Bậc đúng theo đề |
|---|---|---|---|---|
| 1 km | 10 | **0** (bậc 1) | 1 (sai, thành bậc 2) | bậc 1 |
| 1.1 km | 11 | **1** | 1 | bậc 2 |
| 10 km | 100 | **1** (bậc 2) | 2 (sai, thành bậc 3) | bậc 2 |
| 10.1 km | 101 | **2** | 2 | bậc 3 |
| 30 km | 300 | **2** (bậc 3) | 3 (sai, thành bậc 4) | bậc 3 |
| 30.1 km | 301 | **3** | 3 | bậc 4 |

Hai hàm chỉ khác nhau ở đúng ba điểm bằng ngưỡng. Với xe 4 chỗ, cước 10 km là 154.200đ và 10.1 km là 155.560đ (đúng bẫy 1). `tier_of` chỉ là `return bisect_left(LIMITS, tenths)`: không `if`, không vòng lặp.

## 4. Cước lũy tiến: giải thuật và chạy tay 12.5 km

Giải thuật `fare(car, tenths)`:

1. **B1:** `bounds = [0] + LIMITS` là cận dưới của từng bậc; `total = 0`.
2. **B2:** `tier_of(tenths)` cho biết chuyến chạm tới bậc nào; chỉ xét các bậc từ 0 đến bậc đó.
3. **B3:** với mỗi bậc: phần quãng đường nằm trong bậc là `min(tenths, ngưỡng của bậc) - cận dưới` (bậc cuối không có ngưỡng nên lấy `tenths`).
4. **B4:** cước bậc = phần quãng đường × đơn giá bậc ÷ 10 (vì quãng đường tính theo 0,1 km); cộng vào `total`.
5. **B5:** trả `total`.

Chạy tay 12.5 km, xe 4 chỗ (`tenths = 125`): `tier_of(125) = 2` nên xét bậc 0, 1, 2.

| Bậc | Cận dưới | Cận trên dùng | Phần quãng đường (0,1 km) | Đơn giá | Cước bậc |
|---|---|---|---|---|---|
| 1 | 0 | min(125, 10) = 10 | 10 (1 km) | 12.000 | 10 × 12.000 ÷ 10 = 12.000 |
| 2 | 10 | min(125, 100) = 100 | 90 (9 km) | 15.800 | 90 × 15.800 ÷ 10 = 142.200 |
| 3 | 100 | 125 | 25 (2,5 km) | 13.600 | 25 × 13.600 ÷ 10 = 34.000 |

Tổng: 12.000 + 142.200 + 34.000 = **188.200đ**, đúng đề. (Bẫy 3: mỗi bậc chỉ tính phần nằm trong bậc, không nhân cả 12,5 km với đơn giá bậc cuối.) Kiểm chứng thêm: 10 km là 154.200đ, 10.1 km là 155.560đ, xe 7 chỗ 12.5 km là 208.900đ.

**Vì sao lưu theo 0,1 km thay vì số thực:** số thực nhị phân không biểu diễn chính xác nhiều giá trị thập phân, nên so sánh với ngưỡng dễ sai đúng ở chỗ bậc đổi. Ví dụ `0.1 + 0.2` ra `0.30000000000000004` (lớn hơn `0.3`), và cộng `0.1` một trăm lần ra `9.99999999999998` thay vì `10.0`, nên một chuyến "đúng 10 km" cộng dồn từ các đoạn 0,1 km có thể bị xếp sai bậc. Số nguyên theo 0,1 km luôn chính xác và so sánh với ngưỡng nguyên `10`, `100`, `300` cho kết quả tuyệt đối đúng; phép chia 10 cuối cùng cũng chia hết vì mọi đơn giá đều là bội của 10.

## 5. Thêm bậc mới; Big-O

**Khi thêm một bậc mới** (ví dụ thêm ngưỡng 500 là 50 km): chỉ sửa **dữ liệu**: thêm một ngưỡng vào `LIMITS` (`[10, 100, 300, 500]`) và thêm một đơn giá vào **mỗi** list trong `RATES` (cả xe 4 và 7 chỗ, để số đơn giá luôn bằng số ngưỡng + 1). `tier_of` (một lần `bisect_left`), `fare` (vòng qua các bậc) và `show_table` tự thích nghi, không phải sửa mã. Với chuỗi `if … elif` cũ thì phải thêm nhánh mới, sửa cả điều kiện của nhánh kề nó, và sửa cả công thức cộng cước, dễ sót hoặc sai dấu `<`/`<=`.

**Big-O:** với b là số bậc (ở đây 4): `tier_of` **O(log b)** (tìm nhị phân trên b − 1 ngưỡng, gần như hằng số); `fare` **O(b)**; `parse_km` O(độ dài chuỗi nhập); `many_trips` với m chuyến **O(m · b)** thời gian và O(m) bộ nhớ cho list kết quả. Đo thật: 100.000 chuyến xe 7 chỗ xong trong khoảng 0,14 giây (giới hạn 2 giây).

## 6. Bộ dữ liệu thử (chạy thật)

| Dữ liệu | Kết quả |
|---|---|
| `parse_km` với `12.5`, `10`, `0.1`, `999.9`, `3.0` (có khoảng trắng hai đầu cũng được) | 125, 100, 1, 9999, 30 |
| `parse_km` với `0`, `0.0`, `1000`, `12.55`, `1,5`, `5.`, `.5`, `x`, rỗng, `-3`, `1.2.3` | đều `Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân` |
| Xe 4 chỗ: 1 km, 1.1 km, 10 km, 10.1 km, 30 km, 30.1 km | bậc 1, 2, 2, 3, 3, 4; cước 12.000đ, 13.580đ, 154.200đ, 155.560đ, 426.200đ, 427.300đ |
| Xe 4 chỗ: 0.8 km; 12.5 km; 31 km | 9.600đ (bậc 1); 188.200đ (bậc 3); 437.200đ (bậc 4) |
| Xe 7 chỗ: 12.5 km | 208.900đ |
| `many_trips("4", " 12.5; 0.8 ;; 31 ")` | 3 chuyến: (125, 2, 188200), (8, 0, 9600), (310, 3, 437200) |
| `many_trips("4", "3; 0; 5")` | `Chuyến thứ 2: Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân` |
| `many_trips("4", ";")` hoặc chỉ dấu cách | `Chưa nhập chuyến nào` |
| CLI: chọn xe 5; chọn xe 7 | `Loại xe phải là 4 hoặc 7`; `Đang tính cho xe 7 chỗ` |
| CLI xe 7 chỗ: `12.5; 0.8; 31` | 208.900đ, 10.400đ, 483.800đ; `Tổng 3 chuyến: 703.100đ` |
| 100.000 chuyến ngẫu nhiên | khoảng 0,14 giây, kết quả khớp cách tính từng bậc |

`python kiem_tra.py` đạt cả 4 mục.
