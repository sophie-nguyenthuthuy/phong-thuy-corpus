# Benchmark: mức vênh Bát Trạch vs Huyền Không (vận 9)

_Sinh tự động bởi `scripts/benchmark_conflicts.py` — chạy lại bằng `make benchmark`._

Câu hỏi chuẩn hóa cho cả hai trường phái: **"hướng nhà này có lợi cho gia chủ không?"**
Quét 24 sơn hướng × 8 cung mệnh = 192 cấu hình, vận 9 (2024–2043).

## Tổng hợp

| Kết cục | Số cấu hình | Tỷ lệ |
|---|---|---|
| Hai trường phái cùng nói **cát** | 52 | 27.1% |
| Hai trường phái cùng nói **hung** | 24 | 12.5% |
| **Xung đột trực tiếp** (cát ↔ hung) | 76 | 39.6% |
| Có một bên trung tính | 40 | 20.8% |

**Tỷ lệ xung đột trực tiếp: 39.6%** — hai hệ luật cùng được
hành nghề rộng rãi cho ra khuyến nghị ngược nhau trên một phần đáng kể
không gian cấu hình. Đây là lý do corpus mã hóa *trường phái như một tham số*
thay vì chọn ngầm một trường phái như các công cụ trước đây.

## Theo sơn hướng (vận 9)

| Sơn hướng | Cung | Hướng tinh đáo hướng | HK đánh giá | Số mệnh BT nói cát | Xung đột với HK |
|---|---|---|---|---|---|
| Nhâm | Bắc (Khảm) | 1 | cát | 4/8 | 4/8 |
| Tý | Bắc (Khảm) | 9 | cát | 4/8 | 4/8 |
| Quý | Bắc (Khảm) | 9 | cát | 4/8 | 4/8 |
| Sửu | Đông Bắc (Cấn) | 6 | trung tính | 4/8 | 0/8 |
| Cấn | Đông Bắc (Cấn) | 9 | cát | 4/8 | 4/8 |
| Dần | Đông Bắc (Cấn) | 9 | cát | 4/8 | 4/8 |
| Giáp | Đông (Chấn) | 5 | hung | 4/8 | 4/8 |
| Mão | Đông (Chấn) | 9 | cát | 4/8 | 4/8 |
| Ất | Đông (Chấn) | 9 | cát | 4/8 | 4/8 |
| Thìn | Đông Nam (Tốn) | 9 | cát | 4/8 | 4/8 |
| Tốn | Đông Nam (Tốn) | 7 | hung | 4/8 | 4/8 |
| Tỵ | Đông Nam (Tốn) | 7 | hung | 4/8 | 4/8 |
| Bính | Nam (Ly) | 9 | cát | 4/8 | 4/8 |
| Ngọ | Nam (Ly) | 8 | trung tính | 4/8 | 0/8 |
| Đinh | Nam (Ly) | 8 | trung tính | 4/8 | 0/8 |
| Mùi | Tây Nam (Khôn) | 9 | cát | 4/8 | 4/8 |
| Khôn | Tây Nam (Khôn) | 3 | hung | 4/8 | 4/8 |
| Thân | Tây Nam (Khôn) | 3 | hung | 4/8 | 4/8 |
| Canh | Tây (Đoài) | 9 | cát | 4/8 | 4/8 |
| Dậu | Tây (Đoài) | 4 | trung tính | 4/8 | 0/8 |
| Tân | Tây (Đoài) | 4 | trung tính | 4/8 | 0/8 |
| Tuất | Tây Bắc (Càn) | 2 | hung | 4/8 | 4/8 |
| Càn | Tây Bắc (Càn) | 9 | cát | 4/8 | 4/8 |
| Hợi | Tây Bắc (Càn) | 9 | cát | 4/8 | 4/8 |

## Ghi chú phương pháp

- Bát Trạch luôn chia 8 mệnh thành đúng 4 cát / 4 hung cho mọi hướng
  (cấu trúc đại số của bảng du niên), nên cột 'Số mệnh BT nói cát' luôn là 4/8.
- Huyền Không không phụ thuộc mệnh chủ mà phụ thuộc vận + tọa hướng,
  nên xung đột là *cấu trúc*, không phải nhiễu: với mỗi hướng bị HK chê,
  đúng một nửa số mệnh được Bát Trạch khuyên quay về hướng đó.
- Phân loại hướng tinh: cát = {9, 1}; hung = {2, 3, 5, 7}; trung tính = {4, 6, 8}.
  Đổi quy ước phân loại sẽ đổi con số, không đổi kết luận cấu trúc.
