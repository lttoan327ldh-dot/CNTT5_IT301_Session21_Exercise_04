"""Tính cước taxi Vinasun theo bậc quãng đường: tra bậc bằng bisect, cước lũy tiến theo từng bậc."""
from bisect import bisect_left

LIMITS = [10, 100, 300]  # ngưỡng bậc theo đơn vị 0,1 km: đến 1 km, đến 10 km, đến 30 km, trên 30 km
RATES = {"4": [12000, 15800, 13600, 11000], "7": [13000, 17600, 15000, 12400]}  # đồng/km mỗi bậc
NAMES = {"4": "xe 4 chỗ", "7": "xe 7 chỗ"}


def money(value):
    """Có sẵn. 188200 -> "188.200đ"."""
    return "{:,}".format(value).replace(",", ".") + "đ"


def show_km(tenths):
    """Có sẵn. 125 -> "12.5 km"."""
    return "%d.%d km" % (tenths // 10, tenths % 10)


def check_car(text):
    """Loại xe "4" hoặc "7"; trả chuỗi đã bỏ khoảng trắng."""
    car = text.strip()
    if car not in RATES:  # RATES chỉ có hai khóa "4" và "7"
        raise ValueError("Loại xe phải là 4 hoặc 7")
    return car


def parse_km(text):
    """Đọc quãng đường "12.5" (tối đa một chữ số thập phân, 0.1 đến 999.9); trả số nguyên theo đơn vị 0,1 km."""
    message = "Quãng đường phải từ 0.1 đến 999.9 km, tối đa một chữ số thập phân"
    parts = text.strip().split(".")
    whole = parts[0]
    fraction = parts[1] if len(parts) == 2 else "0"  # không có dấu chấm thì phần thập phân là 0
    # Hợp lệ: phần nguyên toàn chữ số ASCII; có dấu chấm thì sau đó đúng MỘT chữ số ("5." và ".5" bị loại); chỉ một dấu chấm.
    if (len(parts) > 2 or not (whole.isascii() and whole.isdigit())
            or not (fraction.isascii() and fraction.isdigit() and len(fraction) == 1)):
        raise ValueError(message)
    tenths = int(whole) * 10 + int(fraction)  # số nguyên theo đơn vị 0,1 km: không có sai số số thực
    if not 1 <= tenths <= 9999:
        raise ValueError(message)
    return tenths


def tier_of(tenths):
    """Bậc (0 đến 3) của quãng đường; ngưỡng thuộc bậc dưới ("đến 10 km" gồm 10 km). Dùng bisect, không if."""
    # bisect_left trả số ngưỡng NHỎ HƠN tenths: đúng bằng ngưỡng thì vẫn ở bậc dưới ("đến 10 km" gồm 10 km).
    return bisect_left(LIMITS, tenths)


def fare(car, tenths):
    """Cước lũy tiến (đồng): mỗi bậc tính phần quãng đường nằm trong bậc đó nhân đơn giá của bậc."""
    rates = RATES[car]
    bounds = [0] + LIMITS  # cận dưới của từng bậc
    total = 0
    for tier in range(tier_of(tenths) + 1):  # chỉ các bậc mà chuyến đi chạm tới
        # phần quãng đường nằm trong bậc: từ cận dưới đến min(cận trên của bậc, tenths); bậc cuối không có cận trên
        upper = min(tenths, LIMITS[tier]) if tier < len(LIMITS) else tenths
        total += (upper - bounds[tier]) * rates[tier] // 10  # quãng đường tính theo 0,1 km nên chia 10
    return total


def many_trips(car, text):
    """Đọc "12.5; 0.8; 31" (bỏ phần rỗng); trả list (quãng đường, bậc, cước). Sai một chuyến thì báo "Chuyến thứ <k>: <lỗi>"."""
    rows = []
    for part in text.split(";"):
        part = part.strip()
        if part == "":  # bỏ phần rỗng ("12.5;; 31")
            continue
        try:
            tenths = parse_km(part)
        except ValueError as error:
            raise ValueError("Chuyến thứ %d: %s" % (len(rows) + 1, error))  # đánh số theo chuyến đã nhập, bỏ phần rỗng
        rows.append((tenths, tier_of(tenths), fare(car, tenths)))
    if not rows:
        raise ValueError("Chưa nhập chuyến nào")
    return rows
