# TrueMagic — Phần 1A: Cấu Trúc 7 Vòng, Khóa Vòng 1 Mana & Mở Rộng Tác Động

> **Thuộc kế hoạch:** [TRUEMAGIC_PLAN.md](./TRUEMAGIC_PLAN.md) — Mốc `v0.1`  
> **Quy ước:** Tiếng Việt là tên chính thức; mã kỹ thuật tiếng Anh chỉ dùng cho trình biên dịch.

---

## 1. Cấu Trúc 7 Vòng Đồng Tâm & Quy Tắc Dòng Chảy

- **Số vòng tối đa:** **7 vòng** (từ **Vòng 1** ở tâm ra tới **Vòng 7** ở ngoài cùng).
  - Đây là **trần tối đa**, không bắt buộc lúc nào cũng vẽ đủ 7 vòng:
    - Phép cơ bản: `2 – 3 vòng`
    - Phép chiến thuật / có điều kiện: `4 – 5 vòng`
    - Đại ma pháp: `6 – 7 vòng`
- **Chiều chảy giữa các vòng:** Luôn chảy **từ trong ra ngoài** (`Vòng 1 → Vòng 2 → ... → Vòng 7`).
- **Chiều chạy trên CÙNG MỘT vành:** Các ký hiệu đặt trên cùng 1 vành chạy **song song / đồng thời**. Muốn thao tác A chạy *trước* thao tác B thì đặt A ở vành trong, B ở vành ngoài hơn.

---

## 2. Bảng Sức Chứa Ô Theo Chu Vi & Chi Phí Chiếm Ô (`A + C`)

### 2.1. Số ô tối đa trên từng vành
Vành càng ra ngoài chu vi càng rộng nên chứa được nhiều ô hơn:

| Vành | Vai trò đặc biệt | Số ô tối đa | Ghi chú |
| :---: | :--- | :---: | :--- |
| **Vòng 1** | **Khóa cứng: Nguồn Mana Chính** | `1 ô` | Bắt buộc có ở mọi vòng phép (điểm khởi phát `main()`) |
| **Vòng 2** | Tự do sắp xếp | `2 ô` | Thường dùng để `Nhuộm Hệ` hoặc `Cảm Biến` đầu vào |
| **Vòng 3** | Tự do sắp xếp | `3 ô` | Đủ đặt 1–3 nguyên tử hoặc 1 nút nặng (`2 ô`) + 1 nguyên tử (`1 ô`) |
| **Vòng 4** | Tự do sắp xếp | `4 ô` | Đủ rẽ nhánh hoặc gắn 1 `Vòng Con` + 2 nguyên tử phụ |
| **Vòng 5** | Tự do sắp xếp | `5 ô` | Vành trung–cao cho phép phức tạp |
| **Vòng 6** | Tự do sắp xếp | `6 ô` | Vành đại ma pháp |
| **Vòng 7** | Tự do sắp xếp *(Vành ngoài cùng)* | `8 ô` | Vành giải phóng đại ma pháp hoặc gọi nhiều nhánh song song |

### 2.2. Chi phí chiếm ô của ký hiệu
- **Chiếm `1 ô` (Nguyên tử đơn):** `Nhuộm Hệ`, `Đảo Tính Chất`, `Điểm`, `Vùng`, `Vỏ`, `Phóng`, `Neo`, `Tách`, `Nhịp`, `Nén`, `Ổn Định`, 7 ký hiệu `Tác Động`, và 4 `Cảm Biến` (`Bản Thân`, `Quét`, `Đọc Trạng Thái`, `Sự Kiện`).
- **Chiếm `2 ô` (Cấu trúc nặng):** `Bơm Mana Phụ`, `Gọi Vòng Con`, `Nếu – Thì`, `Lặp Có Hạn`, `Chờ Đến Khi`, `Hòa Trộn`.

### 2.3. Giới hạn chống trùng lặp trên 1 vành
1. **Không đặt 2 ký hiệu giống hệt nhau trên cùng 1 vành** (muốn nhân đôi nhánh thì dùng `Tách`, muốn lặp theo thời gian thì dùng `Nhịp` hoặc xếp sang vành kế tiếp).
2. **Tối đa `1` nút `Bơm Mana Phụ` trên cùng 1 vành** và tối đa **`2` nút `Bơm Mana Phụ`** trên toàn bộ vòng 7 tầng.

---

## 3. Quy Tắc Khóa Vòng 1 Mana & Bơm Mana Phụ (Vòng 2–7)

- **Vòng 1 (Khóa cứng):** Luôn là **Nguồn Mana Chính** (`src_main`), cấp ngân sách năng lượng gốc cho toàn bộ vòng phép. Nếu thiếu Vòng 1 → trình biên dịch báo lỗi cú pháp ngay lập tức.
- **Vòng 2 → Vòng 7 (Sắp xếp tự do):** Cho phép đặt mọi loại ký hiệu theo đúng kiểu dữ liệu đầu vào–đầu ra, kể cả **Bơm Mana Phụ** (`src_boost`, chiếm `2 ô`).
- **Cơ chế rủi ro khi dùng `Bơm Mana Phụ` ở vòng ngoài:**
  - **Lợi ích:** Tiếp thêm năng lượng ở giữa đường chảy để nuôi các phép dài 5–7 vòng, nuôi nhánh `Tách` hoặc `Vòng Con` nặng.
  - **Rủi ro 1 — Quá tải áp suất:** Tổng năng lượng vượt sức chịu tải định mức làm chỉ số quá tải `U` tăng vọt.
  - **Rủi ro 2 — Xung đột dòng chảy:** Nếu `Bơm Mana Phụ` bơm dòng năng lượng **khác nguyên tố** vào dòng đang chảy:
    - Đổi `1` trục *(kề nhau)*: tăng nhẹ bất ổn & hao hụt.
    - Đổi `2` trục *(xung khắc, VD: dòng đang **Hỏa** mà bơm thêm **Thủy**)*: gây **Xung Đột Nặng**, tăng vọt nguy cơ phản chấn / vỡ vòng (chỉ kiểm soát được khi có `Ổn Định` hoặc `Tế Đàn` ở `v0.2`).

---

## 4. Mở Rộng Nhóm Ký Hiệu Tác Động (7 Nguyên Tử Trực Giao)

Mở rộng từ 2 ký hiệu ban đầu (`Xả`, `Chắn`) lên **7 nguyên tử Tác Động** bao phủ toàn bộ nhóm tấn công, phòng thủ, khống chế, môi trường, hỗ trợ và triệt tiêu:

| # | Tên tiếng Việt | Mã kỹ thuật | Ô | Vai trò cốt lõi | Hành vi theo Tứ Tính (ví dụ) |
| :---: | :--- | :--- | :---: | :--- | :--- |
| 1 | **Xả** | `Discharge` | `1` | Bung năng lượng gây sát thương / hiệu ứng trực tiếp | *Hỏa:* đốt nổ · *Khí:* cắt/xé · *Thủy:* áp lực/lạnh · *Thổ:* nghiền/xuyên |
| 2 | **Chắn** | `Absorb` | `1` | Chuyển năng lượng thành lớp giáp / tường hấp thụ đòn | *Thổ:* giáp cứng · *Khí:* làm chệch hướng · *Thủy:* giảm lực mềm |
| 3 | **Xung Lực** | `Impulse` | `1` | Tạo lực cơ học **Đẩy lùi** hoặc **Kéo hút** thực thể | *Khí:* hất văng xa · *Thổ:* kéo sập / đè nặng |
| 4 | **Trói** | `Bind` | `1` | Giữ chân, làm chậm hoặc khóa cử động `Thực Thể` | *Thủy:* đóng băng/chậm · *Thổ:* hóa đá/khóa chân |
| 5 | **Biến Đổi Địa Hình** | `Transmute` | `1` | Thay đổi trạng thái bề mặt trong `Vùng` | *Hỏa:* đất cháy · *Thủy:* mặt băng/vũng nước · *Thổ:* dựng tường đá |
| 6 | **Truyền Dẫn** | `Conduct` | `1` | Chuyền dòng năng lượng/trạng thái sang `Thực Thể` khác | Chuyền phép sang địch kế bên *(Chain)* hoặc tiếp năng lượng cho đồng minh |
| 7 | **Rút / Triệt Tiêu** | `Extract` | `1` | Rút cạn hoặc đẩy sạch nguyên tố/tính chất có sẵn khỏi `Vùng` / `Thực Thể` | Rút *Khí* → **Chân Không** · Rút *Nhiệt* → **Đóng Băng Tuyệt Đối** · Rút *Ẩm* → **Khô Hạn** |

---

## 5. Các Trường Hợp Siêu Cực Đoan (Overdrive & Môi Trường)

1. **Nén Cực Áp Nhiều Tầng (`Nén` nối tiếp qua nhiều vành → `Phóng Tia`):**
   - Mỗi lần `Nén` thu nhỏ tiết diện và **tăng mạnh mật độ sát thương đơn mục tiêu + xuyên giáp** (tạo *Tia Xuyên Phá Cực Hạn*).
   - Đánh đổi: diện tích trúng cực hẹp và **áp lực tải `U` tăng theo cấp số nhân** — quá tải sẽ nổ ngược ngay trên tay nếu thiếu `Ổn Định` / `Tế Đàn`.
2. **Nén Cực Áp Cả 4 Nguyên Tố → Chuyển Pha `Tinh Chất (Aether)`:**
   - Hội tụ đủ 4 nguyên tố cân bằng (*Hỏa + Khí + Thủy + Thổ*) + `Nén` cực áp + `Ổn Định` đủ cao sẽ vượt qua xung khắc Tứ Tính để tạo **Tinh Chất (`Aether`)** — bỏ qua kháng nguyên tố & giáp thường (Vụ nổ Sụp đổ / Tia Phân rã), đổi lại tiêu hao cực lớn và gây kiệt sức/rạn vòng.
3. **Cực Đoan Môi Trường (dùng `Rút / Triệt Tiêu` + `Vùng`):**
   - **Vùng Chân Không** (`Vùng` + `Rút(Khí)` + `Xung Lực(Đẩy ra biên)` + `Vỏ(Giữ biên)`): Tắt lửa tức thì, mất âm thanh/ngạt thở, và khi thả `Vỏ` sẽ tạo **Sập Áp Suất (Implosion)** hút nổ vào tâm mà không cần thêm nút `Xả`.
   - **Đóng Băng Tuyệt Đối** (`Rút Nhiệt`), **Khô Hạn Tuyệt Đối** (`Rút Ẩm`), **Sụp Lún** (`Rút Thổ`).

---

## 6. Quy Tắc Tổ Hợp Hiệu Ứng (Không Cần Bảng Tra Cứng Khổng Lồ)

**TrueMagic** sinh ra hiệu ứng tổ hợp theo **3 quy luật rõ ràng**:

### Quy luật 1: Tổ hợp Đồng Thời (2 Tác Động chạy song song trên CÙNG 1 vành)
Khi `Tách` chia năng lượng vào **2 ký hiệu Tác Động khác nhau trên cùng 1 vành**, chúng tạo thành **Hiệu Ứng Ghép** (vẫn tuân thủ ĐL1 chia ngân sách năng lượng):

| Cặp Tác Động cùng vành | Hiệu ứng ghép tạo ra | Ý nghĩa chiến thuật |
| :--- | :--- | :--- |
| **Xả + Xung Lực** | **Sóng Xung Kích** | Vừa gây sát thương vừa hất văng hoặc kéo gom mục tiêu |
| **Xả + Trói** | **Xiềng Nguyên Tố** | Vừa gây sát thương vừa khóa chân tại chỗ |
| **Xả + Truyền Dẫn** | **Phép Chuỗi (Chain)** | Trúng mục tiêu A rồi chuyền phần năng lượng dư sang mục tiêu B gần nhất |
| **Chắn + Xung Lực** | **Khiên Phản Chấn** | Hấp thụ đòn đánh và đẩy bật kẻ tấn công ra xa |
| **Chắn + Truyền Dẫn** | **Liên Kết Hộ Mệnh** | Chia sẻ lớp chắn cho đồng minh trong phạm vi |
| **Trói + Biến Đổi Địa Hình** | **Vùng Giam Cầm** | Biến cả khu vực thành đầm lầy / bẫy băng giữ chân liên tục |
| **Xung Lực + Biến Đổi Địa Hình** | **Sóng Địa Chấn / Bão Cuốn** | Xé mặt đất hoặc cuốn vật thể trong vùng theo 1 hướng |

### Quy luật 2: Tổ hợp theo Tứ Tính (Tác Động × Trục *Nóng/Lạnh × Khô/Ẩm*)
Mọi tổ hợp ở Quy luật 1 tự động nhận màu sắc và hiệu ứng phụ từ nguyên tố đang chảy vào nó (không cần tạo ký hiệu riêng cho từng nguyên tố).

### Quy luật 3: Tổ hợp Nối Tiếp qua Nhiều Vành (Vành `k` → Vành `k+1`)
Vì dòng chảy đi từ trong ra ngoài, tác động ở vành trong có thể **tạo tiền đề** cho vành ngoài:
- *Ví dụ:* Vành 4 dùng **`Xung Lực (Kéo)`** gom địch về tâm → Vành 5 dùng **`Vùng + Xả (Hỏa)`** thiêu gọn toàn bộ mục tiêu vừa gom.

---

## 7. Ví Dụ Minh Họa 1 Phép 5 Vòng Hoàn Chỉnh

**Tên phép:** *Lốc Xoáy Gom Địch & Nổ Chuỗi* (dùng 5/7 vòng)

| Vành | Ký hiệu đặt trên vành | Số ô dùng / Tối đa | Diễn giải dòng chảy |
| :---: | :--- | :---: | :--- |
| **Vòng 1** | `Nguồn Mana Chính (60)` | `1 / 1` | Cấp 60 năng lượng gốc từ tâm |
| **Vòng 2** | `Nhuộm Hệ (Khí)` + `Quét (Vùng rộng)` | `2 / 2` | Biến năng lượng thành **Khí** và dò tâm nhóm địch |
| **Vòng 3** | `Vùng` + `Xung Lực (Kéo về tâm)` | `2 / 3` | Tạo lốc khí hút các mục tiêu tụ lại 1 điểm |
| **Vòng 4** | `Đảo Kết Cấu (Ẩm→Khô)` + `Tách (2 nhánh)` | `2 / 4` | Đổi **Khí** *(Nóng+Ẩm)* thành **Hỏa** *(Nóng+Khô)* ngay giữa vòng rồi tách làm 2 nhánh! |
| **Vòng 5** | `Xả` + `Truyền Dẫn` *(song song)* | `2 / 5` | Tạo hiệu ứng ghép **Phép Chuỗi Hỏa** nổ lan qua toàn bộ địch vừa bị gom |

> **Điểm sáng của thiết kế mới:** Nhờ khóa Vòng 1 + tự do Vòng 2–7 + `Đảo Tính Chất` + tổ hợp 2 Tác Động trên Vòng 5, phép trên chỉ tốn 5 vòng gọn gàng mà thể hiện rõ bản chất **lập trình thuật toán ma pháp**.

---

## 8. Quy Ước Thị Giác & Vị Trí Hình Chiếu 3D *(Chuẩn Cho Video, Game & Họa Sĩ)*

Vì vòng ma pháp TrueMagic là **hình chiếu hình học 3D có tương tác vật lý thực** (không phải hiệu ứng trang trí ngẫu hứng), vị trí hiển thị của vòng phép và dấu khóa mục tiêu tuân theo 2 quy ước chuẩn sau:

### A. Vị Trí Vòng Phép Theo Quy Mô & Công Năng

| Vị trí hình chiếu | Quy mô phép | Lý do vật lý & Ý nghĩa thị giác |
| :--- | :--- | :--- |
| **Trước bàn tay / Cổ tay** *(Ø 20–60 cm)* | **Phép cơ bản (1–3 vòng)** — Bắn nhanh, khiên nhỏ, `Quét` cục bộ | Xoay linh hoạt theo **hướng phóng (`Vector`)** như nòng nhắm hoặc tấm khiên tay; thao tác tốc độ cao. |
| **Dựng đứng sau lưng** *(Ø 1,5–2,5 m)* | **Phép chiến thuật (4–5 vòng)** — Cường hóa, bay, lồng *Vòng Con (Epicycle)* | Giữ tầm nhìn phía trước hoàn toàn thoáng; nằm sát trục cột sống (hệ thần kinh trung ương — mỏ neo ý thức). |
| **Trải ngang dưới chân** *(Ø 4–20 m+)* | **Đại Ma Pháp (6–7 vòng)** — Diện rộng, *Tế Đàn*, đội hình *Đồng Niệm* | Tận dụng **mặt đất làm điểm tựa xả phản lực Newton**, đồng thời cho phép nhiều pháp sư nối cổng `SyncPort` trên cùng mặt phẳng. |

### B. Quy Ước Hiển Thị Khóa Mục Tiêu (*"Bám Đuổi Thì Lộ Neo — Đánh Lén Thì Ngắm Tọa Độ"*)
1. **Khóa Bám Đuổi *(Móc điểm neo `Thực Thể`)*:** Khi nút `Quét / Neo` bám thành công vào một thực thể, **1 vòng neo mảnh mờ** sẽ hiện lên **bám quanh thân hoặc dưới chân đối thủ** (không đặt kiểu mũi tên UI trên đỉnh đầu).
   - *Tương tác vật lý:* Nếu đối thủ mặc **Vật Liệu Cách Nhiễu** (*Áo Choàng Sáp Cách Nhiễu*), vòng neo bị trượt ra không móc được.
   - *Cân bằng chiến đấu:* Dấu neo hiện rõ trước `0,5–1 giây` giúp đối thủ có cơ hội né tránh, dựng khiên hoặc ném *Lựu Đạn Nhiễu Pha* cắt khóa.
2. **Ngắm Tọa Độ *(Khóa `Tọa Độ` không móc neo)*:** **Không hiện bất kỳ dấu hiệu nào** trên người mục tiêu (phù hợp ám sát / phục kích bí mật), nhưng phép chỉ đánh vào **tọa độ cố định** chứ không tự bám đuổi nếu mục tiêu di chuyển.
