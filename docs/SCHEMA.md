# Schema mặt bằng (plan graph)

Đặc tả máy đọc: [schema/plan.schema.json](../schema/plan.schema.json).
Bốn bản vẽ mẫu trong [examples/](../examples/) là tài liệu sống.

## Hệ tọa độ

- Đơn vị **mét**, gốc tùy chọn, phòng là hình chữ nhật `(x, y, w, h)`.
- `meta.north_deg`: phương vị la bàn của trục **+y** bản vẽ (mặc định 0,
  tức +y = chính Bắc). Mọi `facing_deg` là phương vị la bàn tuyệt đối
  (0 = Bắc, 90 = Đông, theo chiều kim đồng hồ).
- `meta.facing_deg`: hướng nhà — dùng để định tọa/hướng (24 sơn) cho
  Huyền Không và trạch quái cho Bát Trạch. Với căn hộ, hướng căn hộ
  (logia/ban công) có thể khác hướng cửa chính — đây là điều bình thường.

## Ba lớp đối tượng

| Lớp | Vai trò phong thủy | Ví dụ type |
|---|---|---|
| `rooms` | cung vị theo tâm phòng, diện tích/chiều cao cho quy chuẩn | `phong_ngu`, `wc`, `bep`, `phong_tho` |
| `doors` | trục khí: xuyên tâm sát, khai môn kiến táo, môn xung sàng | `cua_chinh`, `cua_hau`, `cua_wc`, `cua_phong` |
| `fixtures` | **đơn vị vận hành thật của phong thủy** — bếp, giường, bàn thờ | `bep_nau`, `giuong`, `ban_tho`, `guong`, `cau_thang` |

Điểm thiết kế quan trọng nhất: phong thủy vận hành trên **đồ đạc và trục
cửa**, không phải trên phòng. Các dataset mặt bằng công khai (RPLAN, ...)
chỉ chú thích phòng — đó là khoảng trống mà schema này lấp.

## Thuộc tính ngữ nghĩa (attrs)

Một số quan hệ không gian khó suy từ hình học 2D được khai báo tường minh:

- `giuong.attrs.under_beam` — giường dưới dầm/xà ngang
- `ban_tho.attrs.under_stairs` — bàn thờ dưới gầm thang
- `ban_tho.attrs.wc_above` — khu vệ sinh tầng trên đè lên bàn thờ
- `cau_thang.attrs.width_m` — bề rộng vế thang (quy chuẩn thoát nạn)
- `phong_ngu.attrs.window` — có chiếu sáng tự nhiên

Đây là quyết định có chủ đích: thà yêu cầu người chú thích khai báo còn
hơn suy luận sai từ hình học thiếu thông tin (3D, kết cấu).

## Verdict của luật

- `pass` — mọi đối tượng liên quan đạt
- `fail` — ít nhất một đối tượng vi phạm
- `not_applicable` — sai loại công trình, thiếu dữ liệu gia chủ, hoặc bản
  vẽ không có đối tượng mà luật nhắm tới (thiếu bếp thì luật về bếp NA)

Điểm mỗi trường phái = `100 × (1 − Σtrọng_số_fail / Σtrọng_số_áp_dụng)`
với trọng số theo severity: critical 1.0, major 0.6, minor 0.3, info 0.1.
