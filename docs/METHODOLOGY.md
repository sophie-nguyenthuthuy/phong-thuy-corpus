# Phương pháp luận

## Corpus là gì (và không là gì)

Corpus này **hình thức hóa** các hệ luật phong thủy dương trạch đang được
hành nghề tại Việt Nam thành vị từ kiểm tra được bằng máy trên đồ thị mặt
bằng — cùng cách tiếp cận với hình thức hóa văn bản pháp quy (legal norm
formalization, LN2FR/JURIX). Corpus **không** khẳng định giá trị thực nghiệm
của các luật; nó khẳng định rằng *tri thức chuẩn tắc này tồn tại, được áp
dụng rộng rãi trong thiết kế nhà ở Việt Nam, và đủ cấu trúc để mã hóa,
kiểm tra và đo lường*.

Ba lớp ràng buộc được đặt cạnh nhau có chủ đích:

1. **Phong thủy** (Bát Trạch, Huyền Không, hình thế) — tri thức chuẩn tắc truyền thống
2. **Quy chuẩn / tiêu chuẩn xây dựng** (QCVN, TCVN) — ràng buộc pháp quy
3. **Công năng** (qua hình học mặt bằng) — ràng buộc thiết kế

Một bộ sinh mặt bằng (generative floor plan) cho thị trường Việt Nam phải
thỏa đồng thời cả ba — đó là bài toán tối ưu đa mục tiêu mà corpus này
cung cấp phần đặc tả ràng buộc.

## Trường phái là tham số bậc nhất

Bát Trạch và Huyền Không cho kết quả **mâu thuẫn có cấu trúc** trên cùng
một mặt bằng (xem [BENCHMARK.md](BENCHMARK.md) — 39.6% cấu hình xung đột
trực tiếp ở vận 9). Các công cụ trước đây chọn ngầm một trường phái; corpus
này mã hóa trường phái như trường `school` của từng luật và đo mức vênh
thay vì che nó đi. Đây vừa là đóng góp đo lường, vừa là lập trường văn hóa:
*hình thức hóa một truyền thống tri thức* khác với *xác nhận tính đúng của nó*.

## Phân cấp nguồn

Mỗi luật bắt buộc có `sources[]`, mỗi nguồn có `type`:

| type | nghĩa | ví dụ |
|---|---|---|
| `classical` | nguyên điển chữ Hán có bản dịch lưu hành | Bát Trạch Minh Kính, Dương Trạch Tam Yếu, Thẩm Thị Huyền Không Học |
| `folk` | khẩu quyết / tập quán hành nghề VN, không truy được về nguyên điển | vị trí bàn thờ tầng thượng |
| `regulation` | quy chuẩn kỹ thuật quốc gia bắt buộc | QCVN 04:2021/BXD |
| `standard` | tiêu chuẩn quốc gia khuyến khích áp dụng | TCVN 9411:2012 |
| `academic` | tài liệu nghiên cứu | — |

`status: needs_review` đánh dấu luật mà nguồn gốc kinh điển chưa truy xuất
được — phân cấp độ tin cậy nguồn là **tính năng** của corpus, không phải
thiếu sót. `locator_note` ghi rõ con số pháp quy nào mới đối chiếu qua
nguồn thứ cấp và cần pin điều khoản khi có bản gốc.

## Các quy ước tính toán (và giới hạn của chúng)

- **Cung mệnh**: công thức căn số phổ thông, năm sinh coi là năm âm lịch;
  người sinh trước Lập xuân phải tự lùi 1 năm. Engine phát cảnh báo này
  trong mọi báo cáo.
- **Phân cung**: tâm hình bao (bounding box) của từng tầng; trung cung là
  ô giữa lưới cửu cung (1/3 mỗi chiều); 8 cung còn lại là múi 45°. Nghề
  thực hành có nhiều quy ước khác (tâm trọng lực, lưới cửu cung đầy đủ,
  loại trừ sân/ban công); quy ước được chọn vì tính tái lập. Đổi quy ước
  phân cung là đổi một hàm duy nhất (`geometry.sector_of_point`).
- **Tinh bàn huyền không**: phương pháp Thẩm thị, chưa xử lý kiêm hướng
  (thế quái) — mặt bằng có hướng lệch >3° khỏi chính sơn nên được coi là
  ngoài phạm vi v0.1.
- **"Nhìn thẳng" / "thẳng hàng"**: ngưỡng mặc định 30° / 0.6 m — đây là
  các tham số khắc trong luật YAML, chỉnh được mà không sửa code.

## Kiểm thử

Mọi luật **bắt buộc** có ≥1 test case trỏ vào bản vẽ mẫu trong `examples/`
với verdict kỳ vọng (`pass` / `fail` / `not_applicable`); CI chạy toàn bộ.
Engine huyền không được đối chiếu với các cách cục đã công bố (vận 8 Tý/Ngọ
song tinh đáo hướng; vận 8 Thìn/Tuất thượng sơn hạ thủy; đặc tính song tinh
toàn phần của vận 9).

## Lộ trình nghiên cứu

1. **Lớp chú thích đồ đạc cho dataset mặt bằng công khai** — RPLAN chú
   thích phòng nhưng phong thủy vận hành trên *đồ đạc* (bếp, giường,
   bàn thờ, trục cửa). Lớp chú thích này tự nó là một đóng góp dataset.
2. **FengShuiBench** — chấm toàn bộ RPLAN bằng engine, công bố phân phối điểm.
3. **Đối chiếu chuyên gia** — 3-5 thầy phong thủy chấm cùng 30 mặt bằng,
   đo inter-annotator agreement giữa người với người và người với máy.
4. **Backend ASP (clingo)** — chuyển vị từ sang answer set programming để
   đảo chiều từ *kiểm tra* sang *sinh* mặt bằng thỏa ràng buộc.
5. **Kiêm hướng / thế quái**, la bàn từ thiên (từ lệch), và các trường phái
   bổ sung (Huyền Không đại quái, Tam hợp).
