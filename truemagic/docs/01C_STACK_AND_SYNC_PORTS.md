# TrueMagic — Phần 1C: Chuẩn Cổng Kết Nối (Xếp Chồng Dọc, Đồng Niệm & Phần Cứng)

> **Thuộc kế hoạch:** [TRUEMAGIC_PLAN.md](./TRUEMAGIC_PLAN.md) — Hoàn tất Phần 1 (`v0.1`)  
> **Mục tiêu:** Định nghĩa sẵn **chuẩn giao tiếp cổng (Port Contracts)** ngay từ `v0.1` để sang `v0.2` (Phần 7–8) mở rộng lên Tháp Vòng Dọc, Đồng Niệm và Giả Kim/Tế Đàn mà không phải sửa lại cấu trúc lõi.

---

## 1. Cổng Trục Dọc (`Cổng Đỉnh` / `Cổng Đáy`) — Cho Xếp Chồng Nhiều Vòng Chiều Dọc

Khác với **Vòng Con xoay quanh tâm** (hàm con nội bộ cùng mặt phẳng), **Xếp Chồng Dọc (`Vertical Stack`)** nối nhiều vòng ma pháp hoàn chỉnh theo trục đứng 3D: đầu ra của vòng tầng dưới nuôi thẳng vào tâm của vòng tầng trên.

### 1.1. Nguyên lý nối cổng
- **Vòng Tầng Dưới** kết thúc bằng **`Cổng Đỉnh` (`TopPort`, chiếm `2 ô` ở vành ngoài cùng)** thay vì xả trực tiếp ra thế giới.
- **Vòng Tầng Trên** thay thế `Nguồn Mana Chính` ở Vòng 1 bằng **`Cổng Đáy` (`BottomPort`, `1 ô` tại tâm)** để hứng trọn dòng chảy từ tầng dưới lên.

### 1.2. 5 Điều kiện kết nối khắt khe (Bắt buộc thỏa đủ)

| # | Điều kiện | Quy định cụ thể | Nếu vi phạm |
| :---: | :--- | :--- | :--- |
| **1** | **Khớp Kiểu Dữ Liệu** | `Cổng Đỉnh` tầng dưới xuất ra bộ dữ liệu nào (`Năng Lượng` + `Tọa Độ / Hướng / Thực Thể`) thì `Cổng Đáy` tầng trên phải nhận **đúng bộ kiểu đó**. | `LỖI_KIỂU_DỮ_LIỆU` (không biên dịch được) |
| **2** | **Tương Thích Tứ Tính** | Nguyên tố ra ở tầng dưới và nguyên tố vào tầng trên chỉ được **đồng hệ (`0` trục)** hoặc **kề nhau (`1` trục)**. Cấm nối thẳng cặp **đối đỉnh (`2` trục)** qua trục dọc *(trừ khi có `Tế Đàn` trung gian)*. | `LỖI_XUNG_ĐỘT_TRỤC_DỌC` (vỡ tháp ngay lúc kích hoạt) |
| **3** | **Ngưỡng Ổn Định** | Vòng tầng dưới phải đang ở trạng thái **Ổn định (`U ≤ 1.0`)** trước khi đẩy năng lượng lên tầng trên. | Phản chấn / Sập tháp vòng |
| **4** | **Giới Hạn Chiều Cao Tháp** | Pháp sư đơn lẻ tối đa **`3 tầng vòng`**; có *Đồng Niệm* hoặc *Tế Đàn* mở lên **`5 – 7 tầng`**. | `LỖI_TÀI_NGUYÊN: VƯỢT_CHIỀU_CAO_THÁP` |
| **5** | **Khóa Trục Tâm** | Toàn bộ các tầng chia sẻ chung 1 trục tâm không gian; tầng trên kế thừa đúng `Tọa Độ / Hướng` gốc từ tầng dưới. | Mất đồng bộ quỹ đạo |

---

## 2. Cổng Đồng Bộ (`Cổng Đồng Niệm / SyncPort`) — Cho 2–3 Pháp Sư Cùng Niệm

Mô hình **đa luồng đồng bộ**: nhiều pháp sư góp sức tạo nên đại ma pháp mà 1 người không đủ sức chứa tải `Cp` hoặc không đủ tay giữ 4 nguyên tố.

### 2.1. Vai trò & Cách ghép
- **Chủ Vòng (1 pháp sư chính):** Dựng khung vòng chính và mở `1 – 2` **`Cổng Đồng Niệm` (`SyncPort`, chiếm `2 ô`/cổng)** trên các vành ngoài.
- **Pháp Sư Phụ (1 – 2 người):** Mỗi người niệm một vòng hỗ trợ kết nối thẳng vào `Cổng Đồng Niệm` để góp thêm:
  - Nhánh **Năng Lượng + Nguyên Tố** khác (đây là con đường chuẩn mực để hội tụ đủ **4 nguyên tố** tạo *Tinh Chất Aether*!).
  - Hoặc nhánh **`Ổn Định`** giúp đỡ áp lực quá tải cho Chủ Vòng.

### 2.2. 3 Điều kiện đồng bộ
1. **Cửa Sổ Đồng Bộ Nhịp Niệm (`Sync Window`):** Thời điểm hoàn tất niệm giữa Chủ Vòng và Pháp Sư Phụ phải khớp trong khoảng sai số cho phép (dự kiến `≤ 0.5s`). Nếu lệch nhịp → gây **Lệch Pha** (hao hụt mạnh năng lượng và tăng đột biến tải `U`).
2. **Cộng Gộp Sức Chứa Tải (`Cp`):** Đồng bộ thành công giúp nâng trần tải của đại ma pháp (dự kiến 2 người `×1.65`, 3 người `×2.20` — sẽ cân bằng chính xác ở Phần 2 & Phần 7).
3. **Khớp Giao Thức Cổng:** Vòng của Pháp Sư Phụ phải xuất đúng loại dữ liệu (`Năng Lượng` / `Ổn Định` / `Cảm Biến`) mà `Cổng Đồng Niệm` yêu cầu.

---

## 3. Khung Giao Tiếp Môi Trường Chạy (Đệm Sẵn Cho Phần 8: Giả Kim & Tế Đàn)

Ngay từ `v0.1`, mọi vòng phép khi biên dịch đều nhận 1 bản ghi **Môi Trường Thi Triển (`ExecutionHost`)** để dễ dàng cắm thêm Vật Phẩm và Tế Đàn ở `v0.2`:

| Loại Môi Trường (`Host`) | Trạng thái | Giới hạn số vòng & ô | Trần chịu tải (`Cp`) | Hiệu ứng đặc biệt |
| :--- | :---: | :--- | :--- | :--- |
| **Niệm Tay (Pháp sư đơn)** | Có ngay ở `v0.1` | Tối đa `7 vòng` (theo cấp pháp sư) | Theo cấp nhân vật | Linh hoạt, không cần chuẩn bị |
| **Khắc Giả Kim (Vật thể tĩnh / Cơ khí)** | Mở ở `v0.2` (Phần 8) | Giới hạn theo **Độ rộng bề mặt** *(Nhẫn: 1–2 vòng · Kiếm/Khiên: 3–4 vòng · Trụ/Giáp lớn: 5–6 vòng)* | Giới hạn theo **Độ bền vật liệu** *(vượt tải làm nứt/vỡ vật phẩm do ứng suất cắt / ma sát)* | Kích hoạt nhanh; đồ Khắc Tĩnh nứt vỡ sau 1–vài lần dùng |
| **Máy Giả Kim Từ Trường (Mag-Lev cỡ lớn)** | Mở ở `v0.2` (Phần 8) | Mở `5–7 vòng` + lồng Vòng Con *(cỗ máy công nghiệp cố định)* | Trần `Cp` cao theo **hệ treo từ tính** *(triệt tiêu ma sát & ứng suất cắt)* | Thay đại pháp sư gánh tải cấu trúc; nguồn Mana Vòng 1 cấp qua cụm cổng nạp ca bơm mana `Cp` thấp hoặc Tế Đàn công nghiệp |
| **Tế Đàn (Altar)** | Mở ở `v0.2` (Phần 8) | Mở tối đa `7 vòng` + Tháp dọc `5–7 tầng` + Vòng Con `3 tầng` | Cộng thưởng `Cp` lớn theo **Vật liệu Tế Đàn** | Giảm hao hụt đổi trục, cho phép nối cặp xung khắc & ổn định *Tinh Chất (Aether)* |

---

## Tổng Kết Hoàn Thành Phần 1 (`1A + 1B + 1C`)
Toàn bộ ngữ pháp vòng tròn, 7 vòng đồng tâm, 7 nguyên tử Tác Động + Siêu cực đoan, Hàm Ma Pháp xoay quanh tâm và chuẩn cổng mở rộng đã khớp nối hoàn chỉnh, sẵn sàng chuyển sang **Phần 2: Toán Học Tứ Tính, Bảo Toàn & Tải Vòng** (`arcane-mathematician`).
