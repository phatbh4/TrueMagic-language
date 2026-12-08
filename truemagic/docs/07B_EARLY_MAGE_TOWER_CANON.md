# Canon Thế Giới — Tháp Ma Pháp Giai Đoạn Sơ Khai (`Early-Era Mage Towers`)

> **Tài liệu kỹ thuật liên quan:** [07_V02_STACK_SYNC_ALCHEMY.md](./07_V02_STACK_SYNC_ALCHEMY.md) · [tower_levitation_bearing.json](../specs/tower_levitation_bearing.json) · [tower_levitation_bearing.svg](./tower_levitation_bearing.svg)

---

## 1. 6 Quy Luật Vận Hành Thực Tế (Thời Kỳ Sơ Khai)

Trước khi nhân loại phát minh **Máy Giả Kim Từ Trường (`Mag-Lev`)** và **Công nghệ Tinh Thể Cỡ Lớn**, việc xây dựng và vận hành một Tháp Vòng Ma Pháp đa tầng mang đậm tính cơ khí nặng, tốn kém và khắc nghiệt:

1. **Động lực xoay hai tầng riêng biệt:**
   - **Tầng đáy (tầng nền):** Nặng nhất và chịu toàn bộ tải kết cấu, xoay bằng **vòng bi + bánh răng cơ khí**, kéo bởi **sức người hoặc gia súc** (như kéo cối xay lớn) để tiết kiệm hàng trăm Mana.
   - **Các tầng trên (Tầng 2 trở lên):** Được nâng lơ lửng và quay đồng bộ bằng một ma pháp chuyên dụng khắc cố định bên dưới — **Vòng Đệm Nâng–Xoay Tầng Tháp** (`5 vòng`, hệ Khí, tốn `90 Mana/nhịp/tầng`, `U = 0.493` trên Tế Đàn Chuẩn).
   - **An toàn cơ khí bắt buộc:** Mỗi tầng trên đều có **Chốt Hãm Cơ Khí (Mechanical Drop-Stop)** bung ra đỡ khối vòng đá ngay khi tắt tháp hoặc đứt nguồn Mana đột ngột, tránh sập đè tầng đáy.
2. **Phép cứng từ "Mảnh Khắc Ký Tự" (Punch-Card Era):**
   - Do độ phức tạp, lưu lượng thông tin và áp suất năng lượng quá lớn, không một pháp sư hay nhóm pháp sư nào tự niệm trực tiếp bằng ý thức được.
   - Ký tự phải được **khắc sẵn lên các phiến vật liệu lấy từ sinh vật cực đoan** (chịu `Cp` cực cao), sau đó lắp thủ công vào đúng rãnh trên từng tầng vòng trước khi khởi động. Phép thuật là **cố định hoàn toàn** cho tới khi tắt tháp, chờ nguội và tháo lắp lại.
3. **Chưa có Vòng Con (Epicycle) trên Tháp Sơ Khai:**
   - Vòng Con quay vệ tinh quanh tầng trên không thể nối trục cơ khí, buộc phải gắn **Tinh Thể Tụ Năng cỡ lớn** cấp điện độc lập. Do đó, Tháp Ma Pháp giai đoạn sơ khai **chỉ gồm các tầng phẳng thuần túy** — Vòng Con chỉ xuất hiện ở kỷ nguyên sau khi công nghệ tinh thể thành công.
4. **Khóa thuộc tính theo vùng & Nhân công bơm Mana:**
   - Tháp hút nguồn năng lượng chính từ **vùng cực đoan tự nhiên** hoặc **mỏ tinh thạch tại chỗ** nên thuộc tính chính bị cố định theo địa lý.
   - Muốn tạo phép pha tỷ lệ `7/3` với nguyên tố khác hệ phải mở **Phòng Bơm Mana** huy động số lượng lớn pháp sư hoặc hàng trăm lao công `Cp` thấp cấp Mana phụ (rất dễ kiệt sức ngay sau ca bơm).
5. **Vũ khí Chiến lược — Khóa Mục Tiêu & Chiếu Vòng Trên Không:**
   - **Quy tắc thực nghiệm (đã được kiểm chứng qua vô số thế hệ pháp sư):** Việc bọc thêm vòng xả ở các tầng giữa gây **lãng phí năng lượng và tụt hiệu suất sử dụng ma pháp cực lớn**, nên các tầng giữa luôn được thiết kế **mạch hở truyền thẳng lên Tầng Đỉnh** *(ai muốn đào sâu chứng minh toán học chi tiết có thể xem phụ lục [07C_MATH_PROOF_STACK_PIPELINE.md](./07C_MATH_PROOF_STACK_PIPELINE.md))*.
   - Vì các tầng giữa không có vỏ xả bọc ngoài nên cực kỳ thiếu ổn định, nguy cơ nổ ngược làm bay cả hậu phương nếu kích nổ tại tháp.
   - Trong thực chiến: **Trinh sát / Mỏ neo tọa độ tiền phương** đánh dấu mục tiêu (`Pos`) trước → tháp ở hậu phương phát động và **chiếu toàn bộ vòng phép đa tầng hiện thẳng trên không phía trên mục tiêu**.
   - Do thời gian tích tụ kéo dài (`6.6s – 9.2s`) và phát sáng rực trời, lính cơ động có thể chạy tán loạn kịp → Tháp Ma Pháp trở thành **Vũ khí Chiến lược** chuyên đánh mục tiêu cố định hoặc tập trung dày đặc (đội hình lớn, kho tiếp tế, sở chỉ huy, tường thành).
6. **Chưa thể ứng dụng dân sinh:**
   - Chi phí năng lượng nuôi các Vòng Đệm Nâng–Xoay (`360–540 Mana`) cộng hao hụt truyền tầng khiến hiệu suất thực chỉ đạt `56% – 68%`, cộng chi phí vật liệu sinh vật cực đoan quá đắt đỏ → thời kỳ đầu **chỉ quân đội và hoàng gia** sử dụng làm vũ khí răn đe chiến lược.

---

## 2. Kết Quả Kiểm Định QA: Tháp 5 Tầng vs Tháp 7 Tầng vs 3 Pháp Sư Đồng Niệm

*(Mô phỏng ở trần ổn định `U ≤ 1.0`, chuẩn thực chiến 3 pháp sư Đồng Niệm = `180 Mana`, Uy lực = `396`)*

| Mô hình | Năng lượng ra (`E_eff`) | Uy lực (`E × Mật độ`) | Thời gian nạp | Vòng Nâng (Sơ khai) | Hiệu suất thực | Mạnh hơn 3 Pháp sư |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **3 Pháp sư Đồng Niệm** *(thực chiến)* | `180` | `396` | `1.67s` | `0` | `100%` | `1.0×` |
| **Tháp 5 Tầng** *(Tế Đàn Chuẩn, `Cp ≈ 94.5`)* | `950.1` | **`3,088`** | `6.64s` | `360 Mana` (4 tầng) | **`67.6%`** | **`×7.8`** |
| **Tháp 7 Tầng** *(Tế Đàn Chuẩn, `Cp ≈ 94.5`)* | `852.3` | `2,770` | `9.24s` | `540 Mana` (6 tầng) | `56.3%` | `×7.0` |
| **Tháp 5 Tầng** *(Phiến Cực Đoan, `Cp ≈ 220`)* | `2,400.1` | **`7,801`** | `6.64s` | `360 Mana` (4 tầng) | **`80.0%`** | **`×19.7`** |
| **Tháp 7 Tầng** *(Phiến Cực Đoan, `Cp ≈ 220`)* | `2,360.3` | `7,671` | `9.24s` | `540 Mana` (6 tầng) | `72.8%` | `×19.4` |

- **Tháp 5 Tầng** là **Pháo Chiến Lược Tiêu Chuẩn** (điểm ngọt hiệu suất, nạp nhanh hơn, uy lực thuần sát thương cao nhất).
- **Tháp 7 Tầng** là **Siêu Công Trình Đa Công Đoạn** (dùng khi cần ghép chuỗi phức tạp >5 bước như: khóa diện rộng + giam cầm + pha hệ 7/3 + rút chân không + nén cực áp + chuyển pha Aether).
