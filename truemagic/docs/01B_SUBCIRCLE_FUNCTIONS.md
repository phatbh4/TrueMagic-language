# TrueMagic — Phần 1B: Hàm Ma Pháp (Vòng Con Xoay Quanh Tâm)

> **Thuộc kế hoạch:** [TRUEMAGIC_PLAN.md](./TRUEMAGIC_PLAN.md) — Mốc `v0.1`  
> **Tiền đề:** Kế thừa cấu trúc 7 vòng & bảng sức chứa ô ở [01A_7RINGS_AND_IMPACTS.md](./01A_7RINGS_AND_IMPACTS.md).

---

## 1. Bản Chất & Hình Ảnh Hiển Thị (Quỹ Đạo Vệ Tinh)

- **Về lập trình:** **Vòng Con (`Sub-circle`)** chính là **Hàm (`Function`)** — cho phép pháp sư đóng gói một chuỗi thao tác hay dùng thành một mô-đun độc lập, có **cổng vào** và **cổng ra** rõ ràng, để gọi lại ở bất kỳ đâu trong vòng phép lớn.
- **Về thị giác (Mỹ thuật thiên văn phương Tây):**
  - Khi một Vòng Con được gắn vào **Vành `k`** của Vòng Cha (chiếm **`2 ô`** trên vành đó), nó hiển thị thành **một vòng tròn nhỏ xoay quanh tâm dọc theo quỹ đạo của Vành `k`** (như vệ tinh/hành tinh quay quanh mặt trời — mô hình *Epicycle*).
  - Khi chưa kích hoạt (đang chờ sự kiện), Vòng Con quay chậm ở trạng thái *chờ*; ngay khi dòng `Năng Lượng` chảy vào cổng, Vòng Con bừng sáng, tăng tốc xoay và giải phóng hiệu ứng tại đúng `Tọa Độ / Thực Thể` được truyền vào.

---

## 2. Cấu Trúc Đóng Gói Một Vòng Con (`Đóng Gói Vòng / DefCircle`)

Khác với Vòng Chính (tối đa 7 vòng, khóa Vòng 1 là `Nguồn Mana Chính`), một **Vòng Con** được thiết kế gọn nhẹ để có thể đọc rõ khi thu nhỏ trên quỹ đạo:

| Thành phần của Vòng Con | Quy định chi tiết |
| :--- | :--- |
| **Số vòng nội bộ tối đa** | **`3 vòng`** *(Vành 1 = Cổng Nhận, Vành 2–3 = Xử lý & Tác động)* |
| **Vành 1 (Tâm Vòng Con)** | **Không có `Nguồn Mana Chính` riêng**, mà là **Cổng Nhận (`Input Port`)** tiếp nhận `Năng Lượng` từ Vòng Cha (tuân thủ tuyệt đối ĐL1 — không tự sinh mana). |
| **Tham số đầu vào (`Inputs`)** | Bắt buộc: **`Năng Lượng`** *(có thể kèm sẵn nguyên tố từ Vòng Cha)*<br>Tùy chọn: **`Tọa Độ`**, **`Hướng`**, **`Thực Thể`** (truyền từ cảm biến hoặc sự kiện của Vòng Cha). |
| **Đầu ra (`Outputs`)** | Hoặc **giải phóng trực tiếp** ra thế giới (như `Xả`, `Chắn`, `Rút`), hoặc **trả về ngữ cảnh** (`Tọa Độ / Thực Thể / Năng Lượng dư`) cho vành kế tiếp của Vòng Cha. |
| **Độ rộng chiếm chỗ trên Vòng Cha** | **`2 ô`** cho mỗi lần đặt `Gọi Vòng Con` (`Invoke`). |

---

## 3. 3 Cách Gọi Vòng Con (`Gọi Vòng Con / Invoke`) Trong Vòng Cha

| Kiểu gọi | Cách nối trên Vòng Cha | Hành vi thực tế |
| :--- | :--- | :--- |
| **1. Gọi Tức Thì** | Nối thẳng từ vành trong ra `Gọi Vòng Con` ở vành ngoài | Dòng năng lượng chảy tới vành đó là Vòng Con chạy ngay lập tức. |
| **2. Gọi Theo Sự Kiện** | `Chờ Đến Khi(Sự Kiện)` → `Gọi Vòng Con` | Vòng Con quay chờ trên quỹ đạo; chỉ bung ra tại đúng `Tọa Độ / Thực Thể` của sự kiện (VD: *đạn chạm mục tiêu*, *địch bước vào bẫy*). |
| **3. Gọi Đa Nhánh / Lặp** | `Tách` hoặc `Nhịp` / `Lặp Có Hạn` → `Gọi Vòng Con` | Một định nghĩa Vòng Con duy nhất được tái sử dụng cho nhiều nhánh hoặc nhiều nhịp liên tiếp (chia đều năng lượng theo ĐL1). |

---

## 4. Quy Tắc An Toàn & Chống Đệ Quy Vô Hạn

Để hệ thống Hàm Ma Pháp mạnh mẽ nhưng không làm treo mô phỏng hoặc phá vỡ cân bằng:

1. **Giới hạn độ sâu lồng vòng (`Max Nesting Depth`):**
   - **Pháp sư đơn lẻ (`v0.1`):** Tối đa **`2 tầng`** (`Vòng Cha → Vòng Con → Vòng Cháu`).
   - **Có `Tế Đàn` hoặc `Đồng Niệm` (`v0.2`):** Mở khóa lên tối đa **`3 tầng`**.
2. **Cấm đệ quy vòng tròn (No Circular Call):**
   - Một Vòng Con **không được gọi lại chính nó** (trực tiếp `A → A` hoặc gián tiếp `A → B → A`).
   - Trình biên dịch kiểm tra đồ thị gọi hàm trước khi chạy và báo ngay **`LỖI_CÚ_PHÁP: ĐỆ_QUY_VÒNG`**.
3. **Phí tải lồng vòng (ĐL2):**
   - Mỗi tầng lồng cộng thêm một khoản **phí tải điều phối** (chốt hệ số ở Phần 2).
   - Nếu người dùng cố đặt `Bơm Mana Phụ` *bên trong* Vòng Con → phạt tải **nhân đôi** vì không gian Vòng Con quá hẹp, cực dễ nổ ngược.

---

## 5. Ví Dụ Minh Họa Hoàn Chỉnh Bằng Tiếng Việt

### Ví dụ 1: *Đạn Hỏa Gọi Vòng Con Nổ Chân Không*
- **Định nghĩa Vòng Con tên `Vòng_Chân_Không`** *(nhận: `Năng Lượng`, `Tọa Độ`)*:
  - Vành 1: `Cổng Nhận (Năng Lượng, Tọa Độ)`
  - Vành 2: `Vùng` + `Rút (Khí)` + `Xung Lực (Đẩy ra biên)`
  - Vành 3: `Vỏ (Giữ biên 1.5s)` *(hết giờ tự thả gây Sập Áp Suất)*
- **Vòng Cha (4 vòng):**
  - Vòng 1: `Nguồn Mana Chính (70)` *(1/1 ô)*
  - Vòng 2: `Nhuộm Hệ (Hỏa)` + `Điểm` *(2/2 ô)*
  - Vòng 3: `Phóng (Hướng)` + `Chờ Đến Khi (Chạm)` *(3/3 ô)*
  - Vòng 4: `Gọi Vòng Con (Vòng_Chân_Không)` nhận `Tọa Độ chạm` *(2/4 ô)*
- **Kết quả:** Viên đạn Hỏa bay đi, vừa chạm mục tiêu thì Vòng Con xoay quanh vành 4 bung ra ngay tại chỗ chạm, hút sạch không khí rồi sập áp suất nổ ngược vào tâm!

### Ví dụ 2: *Khiên Thông Minh Tự Phản Đòn Theo Trạng Thái Địch*
- **Định nghĩa Vòng Con tên `Vòng_Phản_Tứ_Tính`** *(nhận: `Năng Lượng`, `Thực Thể`)*:
  - Vành 1: `Cổng Nhận (Năng Lượng, Thực Thể)`
  - Vành 2: `Đọc Trạng Thái (Thực Thể)` + `Nếu – Thì (Địch đang Nóng ?)`
  - Vành 3: Nhánh Đúng → `Nhuộm Hệ (Thủy) + Trói` | Nhánh Sai → `Nhuộm Hệ (Hỏa) + Xả`
- **Vòng Cha (5 vòng):**
  - Vòng 1: `Nguồn Mana Chính (50)` *(1/1 ô)*
  - Vòng 2: `Nhuộm Hệ (Thổ)` + `Bản Thân` *(2/2 ô)*
  - Vòng 3: `Vỏ` + `Neo (Bản Thân)` + `Tách (70% / 30%)` *(3/3 ô)*
  - Vòng 4: Nhánh 70% → `Chắn` *(1 ô)* | Nhánh 30% → `Chờ Đến Khi (Bị Đánh)` *(2 ô)* → truyền `Thực Thể tấn công` sang Vòng 5
  - Vòng 5: `Gọi Vòng Con (Vòng_Phản_Tứ_Tính)` *(2/5 ô)*
