# TrueMagic — Tài Liệu Tổng Về Ngôn Ngữ Vòng Ma Pháp (`v0.1`)

> **Trạng thái:** Tài liệu gốc tổng hợp toàn bộ định hướng và bảng dữ liệu nguyên tử đã được Game Director duyệt (2026-12-03).  
> **Phạm vi:** Độc lập hoàn toàn tại `truemagic/`, không phát triển chung và không chỉnh sửa `Arcane Pipe 3.2.0-partB`.

---

## 1. Triết Lý & Định Hướng Cốt Lõi
- **Tên ngôn ngữ:** **TrueMagic**
- **Bản chất:** Ngôn ngữ lập trình luồng dữ liệu trực quan (**Visual Dataflow + Điều kiện & Vòng con**), vẽ và niệm theo **vòng tròn đồng tâm** (lấy cảm hứng từ vòng tổ hợp *Ars Magna* của Ramon Llull và ký hiệu tính toán *Characteristica Universalis* của Leibniz).
- **Hệ triết học đồng bộ phương Tây:** **Tứ Đại & Tứ Tính Aristotle** (*Hỏa – Khí – Thủy – Thổ* sinh ra từ 2 trục tính chất *Nóng/Lạnh × Khô/Ẩm*), kết hợp *Prima Materia* (nguồn năng lượng nguyên thủy) và *Sympatheia* (cộng hưởng không gian).
- **2 Định luật giữ nguyên tinh thần:**
  1. **Bảo toàn năng lượng:** Mọi nhánh tách, vòng lặp hay vòng con đều dùng chung ngân sách năng lượng từ nguồn, không tự sinh thêm năng lượng miễn phí.
  2. **Độ cụ thể có giá:** Vòng càng nhiều nhánh, điều kiện, cảm biến hoặc lồng nhiều tầng vòng con thì **Tải** và **Thời gian niệm** càng tăng; vượt ngưỡng tải sẽ gây bất ổn / vỡ vòng.

---

## 2. Bảng 1: 4 Loại Dữ Liệu Chảy Trong Vòng Phép

| Tên tiếng Việt | Mã kỹ thuật | Vai trò | Ví dụ dễ hiểu |
| :--- | :--- | :--- | :--- |
| **Năng Lượng** | `Energy` | Dòng mana (mang kèm trạng thái Tứ Tính / Nguyên tố) | 40 mana chảy từ tâm vòng |
| **Tọa Độ** | `Pos` | Một vị trí cụ thể trong không gian | Chỗ pháp sư đứng, chỗ đạn vừa chạm |
| **Hướng** | `Dir` | Mũi tên chỉ phương hướng | Hướng tay chỉ, hướng đạn đang bay |
| **Thực Thể** | `Entity` | Một đối tượng sống hoặc vật thể cụ thể | Bản thân, kẻ địch vừa trúng đòn |

---

## 3. Bảng 2: Lớp Nguyên Tố & Đại Số Tứ Tính (Aristotle)

### 3.1. 2 Trục Tính Chất Gốc → 4 Nguyên Tố (Tứ Đại)
Mỗi nguyên tố được xác định bởi đúng **1 cặp tính chất** trên 2 trục: **Nhiệt (Nóng ↔ Lạnh)** và **Kết Cấu (Khô ↔ Ẩm)**.

| Nguyên tố | Mã kỹ thuật | Trục Nhiệt | Trục Kết Cấu | Bản chất & Hiệu ứng đặc trưng |
| :--- | :--- | :--- | :--- | :--- |
| **Hỏa** *(Lửa)* | `elem_fire` | **Nóng** | **Khô** | Bùng nổ, thiêu đốt, tiêu hao nhanh, sát thương cao |
| **Khí** *(Gió)* | `elem_air` | **Nóng** | **Ẩm** | Tốc độ cao, lan truyền rộng, đẩy/cuốn, dẫn truyền xa |
| **Thủy** *(Nước)* | `elem_water` | **Lạnh** | **Ẩm** | Dẻo dai, làm chậm, thấm ướt, duy trì và dẫn trạng thái |
| **Thổ** *(Đất)* | `elem_earth` | **Lạnh** | **Khô** | Cứng chắc, nặng, hấp thụ/chắn đòn, xuyên phá và đè nén |

### 3.2. Quy Luật Tương Sinh & Xung Khắc (Tính bằng phép toán đổi trục)

| Quan hệ | Số trục đổi | Các cặp nguyên tố | Ý nghĩa trong biên dịch & vận hành |
| :--- | :---: | :--- | :--- |
| **Đồng hệ** | `0` | Hỏa–Hỏa, Khí–Khí, Thủy–Thủy, Thổ–Thổ | Cộng hưởng tuyệt đối, không hao hụt chuyển hóa |
| **Kề nhau** *(Tương sinh / Chuyển hóa)* | `1` *(chung 1 tính chất)* | **Hỏa ↔ Khí** *(Nóng)*<br>**Khí ↔ Thủy** *(Ẩm)*<br>**Thủy ↔ Thổ** *(Lạnh)*<br>**Thổ ↔ Hỏa** *(Khô)* | Dễ chuyển hóa, dễ hòa trộn, hao hụt thấp |
| **Đối đỉnh** *(Xung khắc)* | `2` *(trái ngược hoàn toàn)* | **Hỏa ↔ Thủy**<br>**Khí ↔ Thổ** | Phản ứng mạnh, hao hụt & tải cao; nếu kiểm soát ổn định sẽ tạo hiệu ứng phản ứng đặc biệt |

### 3.3. 3 Nguyên Tử Thao Tác Nguyên Tố (Gắn trực tiếp vào luồng lập trình)

| Tên tiếng Việt | Mã kỹ thuật | Vai trò ngắn gọn | Ví dụ dễ hiểu |
| :--- | :--- | :--- | :--- |
| **Nhuộm Hệ** | `Infuse` | Gán 1 trong 4 nguyên tố (*Hỏa / Khí / Thủy / Thổ*) cho dòng `Năng Lượng` | Biến mana thô thành dòng **Hỏa** |
| **Đảo Tính Chất** | `InvertQuality` | Đảo 1 trục tính chất (*Nóng↔Lạnh* hoặc *Khô↔Ẩm*) ngay trên đường chảy | Đang chảy **Thủy** *(Lạnh+Ẩm)* → qua nút *Đảo Nhiệt* → đổi ngay thành **Khí** *(Nóng+Ẩm)* |
| **Hòa Trộn** | `Blend` | Hợp nhất 2 nhánh `Năng Lượng` khác hệ thành 1 luồng chung | Nhánh **Hỏa** + Nhánh **Khí** → luồng lửa gió tốc độ cao |

### 3.4. Trạng Thái Chuyển Pha Siêu Cực Đoan: **Tinh Chất (`Aether`)**
- **Không thể chọn trực tiếp** bằng `Nhuộm Hệ`.
- Chỉ sinh ra khi hội tụ đủ **cả 4 nguyên tố cân bằng** (*Hỏa + Khí + Thủy + Thổ*) + **`Nén` cực áp** + **`Ổn Định` đủ cao** (thường ở đại ma pháp 6–7 vòng, Đồng niệm hoặc Tế đàn) mà không bị vỡ vòng.
- **Đặc tính:** Vượt lên trên 2 trục Tứ Tính → bỏ qua kháng nguyên tố & giáp thường, tạo **Vụ Nổ Sụp Đổ (Hút–Xé vật chất)** hoặc **Tia Phân Rã**, đổi lại gây kiệt sức/rạn vòng.

---

## 4. Bảng 3: 18 Nguyên Tử Nguồn, Vật Lý & Tác Động

| Nhóm | Tên tiếng Việt | Mã kỹ thuật | Ô | Vai trò ngắn gọn | Ví dụ / Tương ứng |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **Nguồn** | **Nguồn Mana Chính** | `src_main` | `1` | Khóa cứng tại **Vòng 1 (Tâm)**, cấp ngân sách năng lượng gốc | Điểm khởi phát bắt buộc |
| **Nguồn** | **Bơm Mana Phụ** | `src_boost` | `2` | Bơm thêm mana ở Vòng 2–7 (mạnh nhưng tăng vọt rủi ro quá tải / xung đột) | Ép xung phép dài 5–7 vòng |
| **Hình thái** | **Điểm** | `Point` | `1` | Tạo 1 hạt năng lượng tại 1 `Tọa Độ` | Lõi của Đạn, Tia, Ấn |
| **Hình thái** | **Vùng** | `Field` | `1` | Tạo 1 vùng không gian có bán kính | Lõi của Vùng nổ, Vùng quét |
| **Hình thái** | **Vỏ** | `Shell` | `1` | Tạo lớp màng bọc quanh người / dựng tường | Lõi của Khiên, Tường chắn |
| **Động học** | **Phóng** | `Propel` | `1` | Đẩy vật mang bay theo một `Hướng` | Biến Điểm thành Đạn / Tia |
| **Động học** | **Neo** | `Anchor` | `1` | Gắn cố định vào `Tọa Độ` hoặc dính lên `Thực Thể` | Tạo Bẫy (neo đất) hoặc Bám (neo người) |
| **Biến đổi** | **Tách** | `Fork` | `1` | Chia 1 dòng năng lượng thành nhiều nhánh song song | Phân nhánh không gian (chia mana) |
| **Biến đổi** | **Nhịp** | `Pulse` | `1` | Phát năng lượng lặp nhiều lần theo thời gian | Vòng lặp nhịp / Đốt theo giây (DoT) |
| **Biến đổi** | **Nén** | `Focus` | `1` | Thu nhỏ tiết diện để tăng mật độ / xuyên giáp (xếp chồng nhiều vòng tạo Tia Cực Hạn) | Nén uy lực / Xuyên giáp |
| **Biến đổi** | **Ổn Định** | `Stabilize` | `1` | Gia cố khung vòng để chịu tải cao hơn | Chống quá tải / chống vỡ vòng |
| **Tác động** | **Xả** | `Discharge` | `1` | Bung năng lượng thành sát thương / hiệu ứng trực tiếp | Nổ, Gây sát thương |
| **Tác động** | **Chắn** | `Absorb` | `1` | Biến năng lượng thành lớp hấp thụ đòn đánh | Giáp ảo / Tường chắn |
| **Tác động** | **Xung Lực** | `Impulse` | `1` | Tạo lực cơ học **Đẩy lùi** hoặc **Kéo hút** thực thể | Hất văng, Kéo gom địch |
| **Tác động** | **Trói** | `Bind` | `1` | Giữ chân, làm chậm hoặc khóa cử động `Thực Thể` | Đóng băng, Hóa đá, Xiềng |
| **Tác động** | **Biến Đổi Địa Hình** | `Transmute` | `1` | Thay đổi trạng thái bề mặt trong `Vùng` | Đất cháy, Mặt băng, Tường đá |
| **Tác động** | **Truyền Dẫn** | `Conduct` | `1` | Chuyền dòng năng lượng/trạng thái sang `Thực Thể` khác | Phép chuỗi (Chain) / Tiếp mana |
| **Tác động** | **Rút / Triệt Tiêu** | `Extract` | `1` | Rút cạn hoặc đẩy sạch nguyên tố/tính chất khỏi `Vùng` / `Thực Thể` | Tạo **Chân Không** *(rút Khí)*, Đóng Băng Tuyệt Đối *(rút Nhiệt)* |

---

## 5. Bảng 4: 9 Nguyên Tử Lập Trình & Vòng Con

| Nhóm | Tên tiếng Việt | Mã kỹ thuật | Vai trò ngắn gọn | Ví dụ dùng trong phép |
| :--- | :--- | :--- | :--- | :--- |
| **Cảm biến** | **Bản Thân** | `Self` | Lấy thông tin người niệm (`Thực Thể`, `Tọa Độ`, `Hướng`) | Neo Khiên lên chính mình |
| **Cảm biến** | **Quét** | `Scan` | Dò tìm `Thực Thể` trong một `Vùng` theo tiêu chí | Tìm kẻ địch gần nhất / yếu máu nhất |
| **Cảm biến** | **Đọc Trạng Thái** | `SenseState` | Kiểm tra đặc tính của `Thực Thể` (*Nóng/Lạnh/Ẩm/Khô*, đứng yên...) | Xem địch có đang bị *Ẩm* không |
| **Cảm biến** | **Sự Kiện** | `SenseEvent` | Bắt khoảnh khắc xảy ra va chạm / tác động | *Khi chạm*, *Khi bước vào*, *Khi bị đánh*, *Khi hết giờ* |
| **Điều khiển** | **Chờ Đến Khi** | `When` | Giữ phép chờ `Sự Kiện` rồi truyền tiếp `Tọa Độ / Thực Thể` vừa chạm | Đạn bay tới nơi → chạm → mới kích nổ |
| **Điều khiển** | **Nếu – Thì** | `BranchIf` | Rẽ làm 2 nhánh Đúng / Sai dựa trên `Đọc Trạng Thái` | Địch đang *Ẩm* → Đảo sang *Lạnh*; không thì → giữ *Nóng* |
| **Điều khiển** | **Lặp Có Hạn** | `RepeatWhile` | Lặp khi điều kiện còn đúng (có trần số lần để không treo vòng) | Lặp tối đa 3 lần chừng nào còn năng lượng |
| **Vòng Con** | **Đóng Gói Vòng** | `DefCircle` | Lưu 1 vòng nhỏ thành 1 ký hiệu riêng có cổng nhận dữ liệu | Tạo sẵn vòng con tên *"Vòng Nổ Hỏa"* |
| **Vòng Con** | **Gọi Vòng Con** | `Invoke` | Đặt & kích hoạt vòng con trên vành vòng lớn (dùng chung mana vòng lớn) | Chạm mục tiêu → bung *"Vòng Nổ Hỏa"* tại chỗ chạm |

---

## 6. Bảng 5: Ví Dụ Ghép Phép Hoàn Chỉnh Bằng Tiếng Việt

| Phép muốn tạo | Công thức ghép từ nguyên tử **TrueMagic** |
| :--- | :--- |
| **Đạn Hỏa Nổ** | `Nhuộm Hệ(Hỏa)` → `Điểm` + `Phóng(Hướng)` → `Chờ Đến Khi(Chạm)` → `Gọi Vòng Con(Vùng + Xả)` tại `Tọa Độ chạm` |
| **Khiên Thổ Phản Đòn** | `Nhuộm Hệ(Thổ)` → `Vỏ` + `Neo(Bản Thân)` → `Tách(70% Chắn / 30% Chờ Đến Khi Bị Đánh → Xả)` |
| **Bẫy Thủy – Băng Thông Minh** | `Nhuộm Hệ(Thủy)` → `Điểm` + `Neo(Tọa Độ đất)` + `Vùng` → `Chờ Đến Khi(Địch bước vào)` → `Đọc Trạng Thái` → `Nếu – Thì(Địch đang Nóng ? Xả Thủy làm chậm : Đảo Kết Cấu sang Thổ + Nén → Xả)` |
| **Tia Khí Tìm Địch** | `Quét(Địch gần nhất)` → `Nhuộm Hệ(Khí)` → `Điểm` + `Phóng(Hướng tới địch, tốc độ cực đại)` + `Nén` → `Xả` |

---

## 7. Tổng Kết Quy Mô Từ Vựng Lõi `TrueMagic v0.1`
- **4 Loại dữ liệu ngữ cảnh:** `Năng Lượng`, `Tọa Độ`, `Hướng`, `Thực Thể`.
- **4 Nguyên tố (Tứ Đại) + Trạng thái chuyển pha `Tinh Chất (Aether)`.**
- **30 Nguyên tử `v0.1`:** `3` Nguyên tố + `2` Nguồn + `3` Hình thái + `2` Động học + `4` Biến đổi + `7` Tác động + `4` Cảm biến + `3` Điều khiển + `2` Vòng Con.
- **3 Cổng mở rộng chuẩn bị sẵn cho `v0.2`:** `Cổng Đỉnh`, `Cổng Đáy`, `Cổng Đồng Niệm` (**tổng 33 nút trong `truemagic_v0.1.json`**).

---

## 8. Các Bước Tiếp Theo (Chờ Game Director Duyệt)
1. **Cách ánh xạ lên Vòng Tròn Đồng Tâm:** Quy định tâm vòng, các vành tròn, đường nối nhánh và cách vẽ Vòng Con lồng trên vành vòng cha.
2. **Công thức Tải & Cân Bằng:** Định nghĩa phí tải `G`, thời gian niệm, hao hụt theo số trục đổi (`0 / 1 / 2`) và độ sâu Vòng Con.
3. **Trình Biên Dịch & Bản Web Thử Nghiệm:** Hiện thực hóa bộ mô phỏng Python và giao diện Web tương tác trong `truemagic/` để bấm ghép và chạy thử phép bằng tiếng Việt.
