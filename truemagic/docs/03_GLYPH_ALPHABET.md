# TrueMagic — Phần 3: Bảng Ký Hiệu Thị Giác (`Visual Glyph Alphabet v0.1`)

> **Tệp dữ liệu đồng bộ cho Web Studio (Phần 5):** [truemagic_visuals_v0.1.json](../specs/truemagic_visuals_v0.1.json)  
> **Đối chiếu đặc tả lõi:** [truemagic_v0.1.json](../specs/truemagic_v0.1.json)  
> **Mỹ học chủ đạo:** Giả Kim Thuật & Thiên Văn Phương Tây (*Aristotle Tứ Đại, Đĩa Tinh Bàn Astrolabe, Quỹ Đạo Hành Tinh Epicycle, Hình Học Thiêng*).  
> **Nguyên tắc thiết kế độc lập:** Hoàn toàn tách biệt, không sao chép hay chỉnh sửa bất kỳ hoa văn nào trong bộ 18 ký hiệu khóa cứng của *Arcane Pipe*. Toàn bộ ký hiệu đều được mô tả bằng hình học thủ tục (Canvas 2D / SVG) — **không cần file ảnh rời**.

---

## 1. Bảng Màu Nền & Ngôn Ngữ Đĩa Tinh Bàn (*Astrolabe Canvas*)

| Thành phần | Mã màu Hex | Vai trò thị giác |
| :--- | :---: | :--- |
| **Nền Thiên Văn (*Midnight Astrolabe*)** | `#0B0F1A` | Tạo độ tương phản cao cho tia năng lượng và màu Tứ Đại |
| **Vành Đồng Tâm (*Brass Ring*)** | `#C8A86B` *(alpha `0.35`)* | Phân tách rõ 7 vành tròn từ tâm ra ngoài (`Vòng 1 → 7`) |
| **Vạch Chia Độ & Chốt Ô (*Tick Marks*)** | `#E6CFA0` | Đánh dấu vị trí các ô (`1, 2, 3, 4, 5, 6, 8`) trên từng chu vi vành |
| **Chữ Chính / Nhãn Tiếng Việt** | `#F1F5F9` | Dùng font hỗ trợ đầy đủ dấu tiếng Việt (`Be Vietnam Pro`, `Inter`) |
| **Chữ Phụ / Thông Số Kỹ Thuật** | `#94A3B8` | Dùng font đơn cách (`JetBrains Mono`) cho số ô, tải `G`, chỉ số `U` |

---

## 2. Hệ Màu & Hình Học 2 Trục Tứ Tính → 4 Nguyên Tố Tứ Đại + Tinh Chất (`Aether`)

### 2.1. Quy Tắc Ghép 2 Trục Trực Giao (Tam Giác Giả Kim Phương Tây)
Thay vì ghi nhớ 4 hình vẽ rời rạc, người nhìn chỉ cần nhớ **2 quy tắc hình học**:
- **Trục Nhiệt (`heat`):** **Đỉnh hướng LÊN (`▲`) = Nóng (`+1`)** · **Đỉnh hướng XUỐNG (`▼`) = Lạnh (`-1`)**.
- **Trục Kết Cấu (`texture`):** **Không gạch ngang & góc sắc = Khô (`+1`)** · **Có gạch ngang cắt 1/3 phía đỉnh = Ẩm (`-1`)**.

> *Lưu ý ký hiệu học:* TrueMagic chuẩn hóa thanh ngang đại diện thống nhất cho trục **Khô / Ẩm** của Aristotle để phép toán **`Đảo Tính Chất` (`InvertQuality`)** trở nên trực quan tuyệt đối: **lật dọc tam giác = Đảo Nhiệt**, **bật/tắt gạch ngang = Đảo Kết Cấu**.

### 2.2. Bảng 4 Nguyên Tố Tứ Đại & Trạng Thái Siêu Vượt `Tinh Chất (Aether)`

| Tên tiếng Việt | Mã ID | Trục Tứ Tính | Màu Chính | Màu Sáng / Nền | Cấu Tạo Hình Học Thủ Tục (Canvas/SVG) |
| :--- | :---: | :--- | :---: | :---: | :--- |
| **Hỏa** | `elem_fire` | Nóng (`+1`) · Khô (`+1`) | `#FF5A26` *(Đỏ Cam Lửa)* | `#FFB36B` / `#2D1108` | Tam giác đều **đỉnh lên**, **không gạch ngang**, có **chấm tròn sáng** tại lõi |
| **Khí** | `elem_air` | Nóng (`+1`) · Ẩm (`-1`) | `#5CE1E6` *(Lam Thiên Thanh)* | `#CCF9FF` / `#0B2830` | Tam giác đều **đỉnh lên**, **có 1 gạch ngang** cắt ngang ở 1/3 phía đỉnh |
| **Thủy** | `elem_water` | Lạnh (`-1`) · Ẩm (`-1`) | `#2E7CF6` *(Lam Thẳm)* | `#93C5FD` / `#0A1D3D` | Tam giác đều **đỉnh xuống**, **có 1 gạch ngang** cắt ngang ở 1/3 phía đỉnh đáy |
| **Thổ** | `elem_earth` | Lạnh (`-1`) · Khô (`+1`) | `#C99A49` *(Vàng Đồng Đất)* | `#F3D58D` / `#2B200D` | Tam giác đều **đỉnh xuống**, **không gạch ngang**, có **khối vuông đặc** tại lõi |
| **Tinh Chất** *(Chuyển pha)* | `aether` | Siêu vượt (`0, 0`) | `#E8D5FF` *(Bạch Kim)*<br>Hào quang `#B266FF` | `#FFFFFF` / `#1A0E2E` | **Ngôi sao bát giác (*Octagram*)** 4 cực sắc nhọn lồng khung vuông nét đứt và **lõi tròn bạch kim sáng rực** |

---

## 3. Quy Ước 4 Loại Dây Dẫn Dữ Liệu (Phân Biệt Trong 1 Giây)

Mỗi loại dây dẫn khác biệt đồng thời về **Màu sắc + Độ dày + Kiểu nét + Đầu nối**, giúp nhận diện tức thì ngay cả khi nhiều nhánh đan xen hoặc in đen trắng:

| Tên tiếng Việt | Mã ID | Màu Sắc | Độ Dày | Kiểu Nét (`dash`) | Đầu Nối / Hiệu Ứng | Cách Nhận Diện Nhanh |
| :--- | :---: | :--- | :---: | :--- | :--- | :--- |
| **Năng Lượng** | `Energy` | Động theo nguyên tố *(mặc định Mana thô `#F5D061`)* | **`3.5px`** *(dày nhất)* | **Nét liền** (`[]`) + hào quang nhẹ | Mũi tên tam giác đặc (`filled_chevron`) + hạt sáng chảy ra ngoài | Dòng sáng dày nhất, mang màu Hỏa/Khí/Thủy/Thổ/Aether |
| **Tọa Độ** | `Pos` | `#34D399` *(Xanh Ngọc)* | `1.75px` *(mảnh)* | **Nét chấm tròn** (`[2, 5]`) | Tâm ngắm chữ thập nhỏ (`crosshair_dot`) | Chuỗi chấm xanh mảnh chỉ đích đến không gian |
| **Hướng** | `Dir` | `#F472B6` *(Hồng Thiên Văn)* | `2.0px` | **Nét gạch đứt** (`[8, 5]`) | Mũi tên vector rỗng sắc nét (`open_vector_arrow`) | Nét đứt hồng có mũi tên chỉ phương phóng |
| **Thực Thể** | `Entity` | `#A78BFA` *(Tím Oải Hương)* | `2.25px` | **Nét gạch–chấm** (`[10, 4, 2, 4]`) | Hình thoi nhỏ có chấm tâm (`diamond_node`) | Nét gạch–chấm tím khóa vào mục tiêu sống/vật thể |

---

## 4. Quy Ước Phân Biệt Kích Cỡ Chiếm Ô (`0 ô` vs `1 ô` vs `2 ô`)

Để người thiết kế vòng phép nhìn thoáng qua là biết ngay nút nào là nguyên tử gọn (`1 ô`) và nút nào là cấu trúc nặng (`2 ô`):

| Số Ô (`slots`) | Kiểu Khung (`layout_type`) | Hình Dáng Nhận Diện Trên Vành | Áp Dụng Cho Các Nút |
| :---: | :--- | :--- | :--- |
| **`0 ô`** | `blueprint_medallion` | **Huy hiệu con dấu tròn** đặt ngoài vòng (trong khay thư viện Hàm / tiêu đề soạn thảo Vòng Con). | `DefCircle` *(1 nút)* |
| **`1 ô`** | `single_node` | **Khung đơn nhỏ gọn đối xứng tâm** (`r = 20px`), nằm trọn trong 1 ô trên vành. | **24 nguyên tử đơn** (`src_main`, `Infuse`, `InvertQuality`, 3 Hình thái, 2 Động học, 4 Biến đổi, 7 Tác động, 4 Cảm biến, `BottomPort`) |
| **`2 ô`** | `double_arc_capsule` | **Viên nang cong đồng tâm (*Curved Astrolabe Cartouche*)** dày `34px`, uốn bám dọc cung tròn chiếm trọn **2 ô liền kề**, có **2 chốt đồng (`rivets`)** ở 2 đầu cung. | **8 cấu trúc nặng** (`src_boost`, `Blend`, `When`, `BranchIf`, `RepeatWhile`, `Invoke`, `TopPort`, `SyncPort`) |

> *Kiểm đếm khớp với `truemagic_v0.1.json`:* `0 ô`: **1 nút** (`DefCircle`) · `1 ô`: **24 nút** · `2 ô`: **8 nút** → Tổng đúng **33 nút**.

---

## 5. Khung Phân Loại Hình Học Cho 9 Nhóm Lõi (`v0.1`) + Nhóm Cổng (`v0.2`) — Đủ 33 Nút

Mỗi nhóm sở hữu một **khung viền hình học** và **màu viền nhấn** riêng biệt. Mọi hình lõi bên dưới đều có tọa độ chuẩn hóa trong `truemagic_visuals_v0.1.json` để vẽ thủ tục trực tiếp.

### 5.1. Bảng Khung Viền Theo Nhóm (10 Nhóm = 9 Nhóm Lõi `v0.1` + 1 Nhóm Cổng `v0.2`)

| # | Nhóm (`category`) | Tên Tiếng Việt | Số Nút | Hình Dáng Khung (`frame_shape`) | Màu Viền | Màu Nền Khung |
| :---: | :--- | :--- | :---: | :--- | :---: | :---: |
| 1 | `source` | **Nguồn** | 2 | Vòng Tròn Đôi Mặt Trời (`double_circle`) | `#F5D061` | `#261E0A` |
| 2 | `elemental` | **Nguyên tố** | 3 | Lục Giác Đều (`hexagon`) | `#EAB308` | `#241D09` |
| 3 | `form` | **Hình thái** | 3 | Vuông Bo Góc (`rounded_square`) | `#94A3B8` | `#131C2B` |
| 4 | `kinematics` | **Động học** | 2 | Hình Thoi Sắc (`diamond`) | `#2DD4BF` | `#0B2423` |
| 5 | `transform` | **Biến đổi** | 4 | Bát Giác Đều (`octagon`) | `#818CF8` | `#141630` |
| 6 | `impact` | **Tác động** | 7 | Khiên Sao 4 Đỉnh (`starburst_shield`) | `#FB7185` | `#290F17` |
| 7 | `sensor` | **Cảm biến** | 4 | Con Mắt Thiên Văn (`vesica_eye`) | `#34D399` | `#09241B` |
| 8 | `control` | **Điều khiển** | 3 | Viên Nang Cong Vát Đôi (`beveled_capsule`) | `#F59E0B` | `#261807` |
| 9 | `subcircle` | **Vòng Con** | 2 | Quỹ Đạo Hành Tinh (`epicycle_orbit`) | `#C084FC` | `#1D102E` |
| 10 | `port` | **Cổng Kết Nối (`v0.2`)** | 3 | Cổng Hình Học Thiêng (`sacred_portal`) | `#38BDF8` | `#0B2033` |

### 5.2. Bảng Chi Tiết Ký Hiệu Hình Học Của Toàn Bộ 33 Nút

| # | Nhóm | Mã ID | Tên Tiếng Việt | Ô | Mã Gọn | Mô Tả Cấu Tạo Hình Học Thủ Tục (Vẽ bằng Canvas/SVG) |
| :---: | :--- | :--- | :--- | :---: | :---: | :--- |
| 1 | Nguồn | `src_main` | **Nguồn Mana Chính** | `1` | `SUN` | Vòng tròn tâm + hạt nhân đặc + 8 tia ngắn tỏa đều quanh đĩa (Mặt Trời *Prima Materia*) |
| 2 | Nguồn | `src_boost` | **Bơm Mana Phụ** | `2` | `BST` | Viên nang 2 ô: 2 khoang tròn nhỏ hai bên dồn vào lõi tròn giữa có 2 mũi tên chữ V hướng lên (`>>`) |
| 3 | Nguyên tố | `Infuse` | **Nhuộm Hệ** | `1` | `INF` | Tam giác nguyên tố đặt trong khung lục giác, tự đổi hình & màu theo hệ đang chọn (`Hỏa/Khí/Thủy/Thổ`) |
| 4 | Nguyên tố | `InvertQuality` | **Đảo Tính Chất** | `1` | `INV` | Hai cung mũi tên xoay đối xứng bao quanh trục cắt ngang/dọc chia đôi sáng–tối |
| 5 | Nguyên tố | `Blend` | **Hòa Trộn** | `2` | `BLD` | Viên nang 2 ô: 2 vòng tròn nguyên tố hai bên giao nhau theo kiểu biểu đồ Venn tạo điểm hội tụ ở tâm |
| 6 | Hình thái | `Point` | **Điểm** | `1` | `PNT` | Chấm tròn đặc ở tâm kèm 4 vạch chữ thập hướng tâm từ 4 phía |
| 7 | Hình thái | `Field` | **Vùng** | `1` | `FLD` | Hai vòng tròn đồng tâm nét đứt mở rộng từ chấm tâm |
| 8 | Hình thái | `Shell` | **Vỏ** | `1` | `SHL` | Hai vòng cung đồng tâm dày ôm 250° tạo lớp màng chắn cong |
| 9 | Động học | `Propel` | **Phóng** | `1` | `PRP` | Hai mũi tên chữ V xếp chồng (`^^`) chỉ hướng phóng ra ngoài vành |
| 10 | Động học | `Anchor` | **Neo** | `1` | `ANC` | Trục đứng có vòng tròn đỉnh, thanh ngang và cung lưỡi liềm mỏ neo ở đáy |
| 11 | Biến đổi | `Fork` | **Tách** | `1` | `FRK` | Đường nhánh chữ Y đối xứng tách từ 1 thân thành 2 đầu tròn song song |
| 12 | Biến đổi | `Pulse` | **Nhịp** | `1` | `PLS` | Đường gấp khúc sóng xung nhịp 1 chu kỳ sắc nét (kiểu nhịp tim/xung điện) |
| 13 | Biến đổi | `Focus` | **Nén** | `1` | `FCS` | Bốn mũi tên từ 4 góc ép chặt vào 1 điểm lõi tròn đặc ở trung tâm |
| 14 | Biến đổi | `Stabilize` | **Ổn Định** | `1` | `STB` | Hai hình elip xoay chéo `+45° / -45°` (con quay hồi chuyển) khóa chặt tâm tròn |
| 15 | Tác động | `Discharge` | **Xả** | `1` | `DSC` | Lõi tròn đặc phát 6 tia bùng nổ sắc nhọn đều nhau ra 6 hướng |
| 16 | Tác động | `Absorb` | **Chắn** | `1` | `ABS` | Khiên lục giác thuôn đáy cổ điển có trục gia cố dọc ở giữa |
| 17 | Tác động | `Impulse` | **Xung Lực** | `1` | `IMP` | Hai cung sóng đồng tâm lệch pha kèm mũi tên lực xuyên ngang ở giữa |
| 18 | Tác động | `Bind` | **Trói** | `1` | `BND` | Hai mắt xích elip nghiêng `-35°` lồng khóa chặt vào nhau ở tâm |
| 19 | Tác động | `Transmute` | **Biến Đổi Địa Hình** | `1` | `TRM` | Khối lục giác địa tầng chia ngang thành nửa trên (mặt thoáng) và nửa dưới (địa tầng vạch ngang) |
| 20 | Tác động | `Conduct` | **Truyền Dẫn** | `1` | `CND` | Hai điểm tròn trái–phải nối bằng tia dẫn truyền zíc-zắc ở giữa |
| 21 | Tác động | `Extract` | **Rút / Triệt Tiêu** | `1` | `EXT` | Vòng tròn rỗng (chân không) ở tâm với 3 cung mũi tên xoáy hút ngược vào trong |
| 22 | Cảm biến | `Self` | **Bản Thân** | `1` | `SLF` | Hình tròn nhỏ phía trên kết hợp cung tròn vai phía dưới biểu trưng người niệm |
| 23 | Cảm biến | `Scan` | **Quét** | `1` | `SCN` | Hai cung tròn radar góc 90° tỏa từ góc dưới-trái, có đường quét chéo và chấm mục tiêu |
| 24 | Cảm biến | `SenseState` | **Đọc Trạng Thái** | `1` | `STA` | Hệ trục tọa độ chữ thập (`+`) Tứ Tính kèm 1 điểm đo nổi bật ở góc phần tư |
| 25 | Cảm biến | `SenseEvent` | **Sự Kiện** | `1` | `EVT` | Tia sét kích hoạt đánh chạm vào vòng tròn cảm biến nét đứt bên dưới |
| 26 | Điều khiển | `When` | **Chờ Đến Khi** | `2` | `WHN` | Viên nang 2 ô: vòng chờ nét đứt bên trái → đồng hồ cát ở tâm → mũi tên mở cổng bên phải |
| 27 | Điều khiển | `BranchIf` | **Nếu – Thì** | `2` | `IFB` | Viên nang 2 ô: đường vào bên trái → hình thoi quyết định ở tâm → rẽ nhánh trên (nét liền: Đúng) & dưới (nét đứt: Sai) |
| 28 | Điều khiển | `RepeatWhile` | **Lặp Có Hạn** | `2` | `RPT` | Viên nang 2 ô: vòng tròn mũi tên xoay 300° khép kín bao quanh 3 vạch đếm giới hạn lặp bên trong |
| 29 | Vòng Con | `DefCircle` | **Đóng Gói Vòng** | `0` | `DEF` | Huy hiệu thư viện (ngoài vành): 3 vòng tròn đồng tâm thu nhỏ (liền – đứt – lõi đặc) |
| 30 | Vòng Con | `Invoke` | **Gọi Vòng Con** | `2` | `INVk` | Viên nang quỹ đạo 2 ô mang đĩa Vòng Con 3 vành xoay quanh tâm (*Epicycle*) + 2 chốt nối vành |
| 31 | Cổng `v0.2` | `TopPort` | **Cổng Đỉnh** | `2` | `TOP` | Viên nang 2 ô: vòng elip cửa mở phía dưới chiếu cột mũi tên kép hướng thẳng lên tầng trên |
| 32 | Cổng `v0.2` | `BottomPort` | **Cổng Đáy** | `1` | `BTM` | Đặt tại Vòng 1 (thay `src_main`): vòng đứt ngoài ôm hình phễu thu hướng lên lõi tâm |
| 33 | Cổng `v0.2` | `SyncPort` | **Cổng Đồng Niệm** | `2` | `SNC` | Viên nang 2 ô: 2 vòng tròn khóa giao pha chồng nhau kèm đường sóng đồng bộ nhịp niệm xuyên ngang |

---

## 6. Quy Ước Hiển Thị Động: Vòng Con (*Epicycle*), 5 Mức Bất Ổn `U` & 3 Cổng `v0.2`

### 6.1. Hai Trạng Thái Hiển Thị Của Vòng Con Xoay Quanh Tâm (*Epicycle*)
Khi nút `Invoke` (chiếm `2 ô`) nằm trên Vành `k` của Vòng Cha, nó hiển thị như một **hành tinh nhỏ 3 vành** tự xoay quanh tâm riêng dọc theo quỹ đạo của Vành `k`:

| Trạng Thái | Tỉ Lệ (`scale`) | Độ Mờ (`opacity`) | Tốc Độ Xoay | Đường Quỹ Đạo | Hào Quang | Ý Nghĩa Khi Chạy |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Chờ (`idle`)** | `0.85x` | `0.65` | `-12°/giây` *(chậm, ngược chiều)* | Nét đứt mảnh | Thấp (`0.2`) | Vòng Con đã nạp sẵn trên quỹ đạo, đang chờ sự kiện (`When`) hoặc dòng `Energy` chảy tới |
| **Kích hoạt (`active`)** | `1.15x` | `1.00` | `+90°/giây` *(nhanh, bừng sáng)* | Nét liền rực sáng | Tối đa (`1.0`) | Dòng `Energy` đang chạy vào Cổng Nhận của Vòng Con và giải phóng hiệu ứng tại đích |

### 6.2. Ngôn Ngữ Thị Giác Cho 5 Trạng Thái Bất Ổn (`U = G / Cp`)
Màu viền khung vòng chính, độ rung và vết nứt thay đổi trực tiếp theo `U` (khớp 100% với `instability_scale.tiers` trong `truemagic_v0.1.json`):

| Cấp Bất Ổn | Mã ID | Ngưỡng `U` | Màu Trạng Thái | Biên Độ Rung | Mức Nứt (`crack`) | Tần Số Nháy | Phản Hồi Thị Giác Trên Vòng |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **Ổn định** | `stable` | `U < 0.75` | `#34D399` *(Xanh Lục)* | `0.0px` | `0` | `0 Hz` | Vòng quay êm, nét đồng thau sắc gọn, ánh sáng đều |
| **Căng tải** | `strained` | `0.75 ≤ U ≤ 1.0` | `#FBBF24` *(Vàng Hổ Phách)* | `0.5px` | `0` | `1.0 Hz` | Rung cực nhẹ, tia sáng rực hơn — **vùng chiến thuật tối ưu** |
| **Quá tải** | `overloaded` | `1.0 < U ≤ 1.25` | `#FB923C` *(Cam Cháy)* | `1.5px` | `1` *(rạn li ti)* | `2.2 Hz` | Rung rõ, bắn tia lửa rạn dọc vành; vẫn giữ được pha **Tinh Chất (`Aether`)** |
| **Nguy kịch** | `critical` | `1.25 < U ≤ 1.5` | `#EF4444` *(Đỏ Cảnh Báo)* | `3.0px` | `2` *(nứt sâu)* | `4.0 Hz` | Rung giật mạnh, vết nứt đỏ cắt ngang vành, chớp cảnh báo nhanh |
| **Vỡ vòng** | `shattered` | `U > 1.5` | `#DC2626` *(Đỏ Đổ Vỡ)* | `6.0px` | `3` *(gãy rời)* | `8.0 Hz` | Khung vòng gãy thành các cung rời tản ra ngoài, lõi tắt sáng và nổ ngược vào tâm |

### 6.3. Quy Ước Nhận Diện Nhanh 3 Cổng Mở Rộng `v0.2`
Cả 3 cổng dùng chung khung màu **Xanh Băng – Bạch Kim (`#38BDF8`)** kèm nhãn phụ nhỏ `v0.2` để phân biệt ngay với các nguyên tử `v0.1`:
1. **`Cổng Đỉnh` (`TopPort`, `2 ô`, vành `2–7`):** Vòng mở phát tia mũi tên kép chiếu thẳng đứng hướng **LÊN** — báo hiệu dòng phép không xả ra ngoài mà đẩy thẳng lên vòng tầng trên trong *Tháp Vòng Dọc*.
2. **`Cổng Đáy` (`BottomPort`, `1 ô`, khóa tại Vòng `1`):** Thay thế đĩa Mặt Trời `src_main` bằng **phễu thu hình thang** hướng từ dưới lên lõi tâm — báo hiệu đây là vòng tầng trên nhận năng lượng từ tầng dưới.
3. **`Cổng Đồng Niệm` (`SyncPort`, `2 ô`, vành `2–7`):** Hai vòng khóa giao pha kèm đường sóng nhịp pha (`~`) kéo ra mép ngoài vòng — báo hiệu vị trí cắm nhánh hỗ trợ từ Pháp Sư Phụ trong chế độ *Đồng Niệm 2–3 người*.

---

## 7. Quy Chuẩn Thẩm Mỹ Lai Cổ Thư – Tinh Bàn (*Hybrid B + A: Grimoire Idle → Luminous Channeling*)

> **Phê duyệt bởi Game Director (2026-12-06):** Kết hợp **Phương án B (`9.4/10` — Witch Hat Grimoire)** cho trạng thái soạn/nghỉ và **Phương án A (`9.1/10` — Frieren Light-Carved)** cho trạng thái thi triển niệm phép, bảo đảm ký hiệu **hòa tan làm một thể thống nhất với vòng tròn ma pháp** (tuyệt đối không có cảm giác "hộp/sticker dán đè").

### 7.1. Hai Chế Độ Chuyển Pha Thị Giác Theo `rGlow` (`0.0 → 1.0`)
| Thành phần | Chế độ Soạn / Nghỉ (`idle`, `rGlow = 0` — Chuẩn **B**) | Chế độ Niệm Liên Tục (`channeling`, `rGlow → 1` — Chuẩn **A**) |
| :--- | :--- | :--- |
| **Bảng màu tổng thể** | Thống nhất **Mực Vàng Kim Cổ Thư (`#E8CE96` / `#FBF0D4`)**, chỉ nhuộm ánh sắc nguyên tố dịu (`10–18%`) theo vùng | Đánh thức dần **sắc nguyên tố Pastel rực sáng** theo từng tầng khi sóng niệm quét từ `V1 → Vn` |
| **Khung nút `1 ô`** | **Khớp Dệt Vành Mở (*Open Crescent Junctions*)**: lòng nút **trong suốt hoàn toàn** (không hộp nền tối đục), vành đồng tâm tự tách khe tại nút kèm 2 cung lưỡi liềm mảnh mở 2 đầu + đầu chấm bút sắt | Cung mở sáng bừng theo màu nguyên tố kèm **Ngoặc Khắc Ánh Sáng (*Open Light-Carved Brackets*)** gợi đúng hình học nhóm, giữ nguyên tâm ký hiệu đứng thẳng trục dọc |
| **Khung nút `2 ô`** | **Viên Nang Dệt Mở (*Open Braided Capsule*)**: lòng trong suốt, 2 cung đồng tâm mở thanh mảnh + **2 chốt đồng (`#E6CFA0`)** ở hai đầu cung | Viền viên nang phát sáng theo sắc nguyên tố + lõi trắng dịu |
| **Dây dẫn dữ liệu (Mạch Bám Vành Tinh Bàn)** | Định tuyến **bám cung đồng tâm + rẽ tia hướng tâm** (*Orbital-Guided*, tách rãnh phụ tránh đè nhau), dừng tại biên khớp mở. Nét mảnh cổ thư: `Energy` `1.35px` (`alpha 0.52`, không ống glow dày), `Pos/Dir/Entity` `1.0–1.15px` (`alpha 0.42`) kèm 4 đầu nối bút sắt/tinh bàn | Khi **Hover nút** hoặc **Niệm**: mạch `Energy` bừng sáng lên `2.35px` + hào quang `lighter` + lõi trắng `0.85px` + hạt sáng tăng tốc; `Pos/Dir/Entity` sáng rõ `alpha 0.85` |
| **Vành phong ấn ngoại vi & Lưới hình học** | Vành kép đồng thau cổ thư + **48 cổ ngữ Giả Kim TrueMagic** (ngắt 4 cung bằng dấu thoi `◆`) + 72 vạch chia độ + **4 cực Trăng Khuyết – Kim Thiên Văn** + **4 Mũi Giáo Tinh Bàn 45°** + 24 vòm cung Gothic + lưới phác thảo hình học thiêng ở `alpha 0.16–0.22` | Lưới hình học & vành cổ ngữ sáng bừng theo màu nguyên tố chủ đạo; bắn **Ring Lock-In Flash (`240ms lighter`)** mỗi khi sóng niệm khóa từng tầng và **tia bùng chuyển pha** tại `InvertQuality` |
| **Hoa văn Tổ Hợp (`7` cặp song song + `4` cực đoan)** | Hiển thị tinh tế bằng mực vàng kim – hổ phách (cầu tia sét 2 lớp cho *Phép Chuỗi*, sóng xung kích đồng tâm cho *Sóng Xung Kích*, xích khóa cho *Xiềng Nguyên Tố*…) | Tăng cường độ sáng, tàn lửa và nhịp sóng cộng hưởng đồng bộ với chu kỳ niệm liên tục |
| **Cổng `v0.2` (`TopPort`, `BottomPort`, `SyncPort`)** | Luôn giữ màu nhấn đặc trưng `#38BDF8` + nhãn phụ `v0.2` trong khung mở trong suốt | Phát sáng xanh băng `#38BDF8` khi kích hoạt |

