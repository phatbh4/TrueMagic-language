# TrueMagic — Ghi Chú Toán Học Tổ Hợp & Phương Pháp Kiểm Định Ngôn Ngữ

> Tài liệu bổ trợ cho [02_MATH_AND_BALANCE.md](./02_MATH_AND_BALANCE.md), lưu lại công thức đếm tổ hợp và 4 phương pháp kiểm định trình biên dịch áp dụng cho **TrueMagic `v0.1`**.

---

## 1. Công Thức Đếm Số Tổ Hợp Cấu Trúc Trên 7 Vòng

Trong [truemagic_v0.1.json](../specs/truemagic_v0.1.json), khi bỏ qua `Nguồn Mana Chính` (khóa cứng ở Vòng 1), `Đóng Gói Vòng` (`0 ô`) và `3` cổng `v0.2`, ta còn **`28` nguyên tử `v0.1`** có thể đặt lên Vòng 2 → Vòng 7:
- Số nguyên tử chiếm `1 ô`: $n_1 = 22$
- Số nguyên tử chiếm `2 ô`: $n_2 = 6$

### Công thức tổ hợp cho 1 vành có sức chứa $C$ ô
Vì không được đặt 2 ký hiệu giống nhau trên cùng 1 vành, số cách chọn một tập khác rỗng gồm $k_2$ nút `2 ô` và $k_1$ nút `1 ô` sao cho $2k_2 + k_1 \le C$ là:

$$N(C) = \sum_{k_2=0}^{\min(n_2, \lfloor C/2 \rfloor)} \sum_{\substack{k_1=0 \\ k_1 + k_2 \ge 1}}^{\min(n_1, C - 2k_2)} \binom{n_2}{k_2} \binom{n_1}{k_1}$$

### Kết quả tính chính xác trên từng vành & tích lũy theo số vòng

| Vành | Sức chứa $C$ | Số tổ hợp trên riêng vành đó $N(C)$ | Tổng tổ hợp phép có đúng $r$ vòng ($\prod_{i=2}^{r} N(C_i)$) |
| :---: | :---: | :---: | :--- |
| **Vòng 2** | `2 ô` | `259` | **`259`** *(phép 2 vòng)* |
| **Vòng 3** | `3 ô` | `1.931` | **`500.129`** *(phép 3 vòng)* |
| **Vòng 4** | `4 ô` | `10.647` | **`~5,32 × 10⁹`** *(5,3 tỷ — phép 4 vòng)* |
| **Vòng 5** | `5 ô` | `46.551` | **`~2,48 × 10¹⁴`** *(248 nghìn tỷ — phép 5 vòng)* |
| **Vòng 6** | `6 ô` | `168.539` | **`~4,18 × 10¹⁹`** *(phép 6 vòng)* |
| **Vòng 7** | `8 ô` | `1.402.435` | **`~5,86 × 10²⁵`** *(phép 7 vòng)* |

> **Lưu ý:** Con số $5{,}86 \times 10^{25}$ mới chỉ tính tập ký hiệu đặt trên từng vành (chưa tính cách nối dây, chọn 1 trong 4 nguyên tố, lượng mana hay lồng **Vòng Con**). Khi tính thêm **Vòng Con**, không gian tổ hợp trở thành **vô hạn đếm được** — đặc trưng của một ngôn ngữ lập trình thực thụ.

### Tổ hợp cơ bản cốt lõi (dễ nắm bắt trực tiếp)
- **Phép đơn 1 hệ:** $4\text{ nguyên tố} \times 3\text{ hình thái} \times 7\text{ tác động} = \mathbf{84}$ phép cơ bản.
- **Hiệu ứng ghép 2 Tác Động song song trên 1 vành:** $\binom{7}{2} = \mathbf{21}$ cặp tác động $\times 4\text{ nguyên tố} = \mathbf{84}$ hiệu ứng ghép.

---

## 2. Phân Loại Tổ Hợp Vô Nghĩa vs. Tổ Hợp Khả Thi

Nếu chọn ngẫu nhiên ký hiệu xếp vào 7 vòng, đại đa số sẽ là **tổ hợp vô nghĩa** — rơi vào 3 nhóm bị trình biên dịch chặn ngay:

1. **Vô nghĩa về Kiểu dữ liệu (`Type Mismatch`):** Nút nhận dữ liệu không tồn tại ở vành trước (VD: đặt `Phóng` cần `Điểm + Hướng` khi chưa tạo `Điểm` hay `Hướng`).
2. **Vô nghĩa về Cấu trúc (`Dead Code`):** Tạo dòng năng lượng, đổi hệ qua lại rồi không kết thúc bằng bất kỳ `Tác Động` hay `Cổng Đỉnh` nào.
3. **Vô nghĩa về Tài nguyên (`Overload Shatter`):** Tải $G$ vượt quá $1{,}5 \times C_p$ làm vỡ vòng ngay khi niệm.

**Tổ hợp khả thi** là mọi vòng phép vượt qua đủ 3 cửa kiểm tra: *Cú pháp hợp lệ + Khớp kiểu dữ liệu + $U \le 1{,}5$* (tập trung hữu dụng nhất ở vùng **2–5 vòng**, mở rộng lên **6–7 vòng** cho đại ma pháp).

---

## 3. Bốn Phương Pháp Kiểm Định Chuẩn Cho Ngôn Ngữ Lập Trình

Vì không thể duyệt vét cạn $5{,}86 \times 10^{25}$ tổ hợp, dự án áp dụng **4 phương pháp kiểm định trình biên dịch chuẩn ngành**:

| # | Phương pháp | Tên tiếng Anh | Áp dụng ở đâu | Cách hoạt động |
| :---: | :--- | :--- | :---: | :--- |
| **1** | **Kiểm thử Kịch bản Đại diện** | *Scenario / Golden Testing* | Phần 2 & Phần 4 | Chọn các phép mẫu tiêu biểu từ 3 vòng cơ bản tới 7 vòng `Tinh Chất Aether` + `Tế Đàn` để kiểm chứng trực tiếp. |
| **2** | **Kiểm thử Giá trị Biên** | *Boundary & Edge-case Testing* | Phần 2 & Phần 4 | Ép sát các mốc nhảy ngưỡng ($U = 0{,}75 / 1{,}0 / 1{,}25 / 1{,}5$), đầu vào lỗi (`mana <= 0`, `Cp = 0`, `Nén` 5+ tầng, quá độ sâu Vòng Con). |
| **3** | **Kiểm thử Bất biến Ngẫu nhiên** | *Property-Based Testing / Fuzzing* | Phần 4 (`pytest`) | Cho máy tự sinh ngẫu nhiên `10.000 – 100.000` vòng phép để chứng minh: không bao giờ crash, luôn giữ ĐL1 ($0\% \le \text{hao hụt} \le 100\%$), không có tổ hợp phá cân bằng, và đo tỷ lệ hợp lệ thực tế. |
| **4** | **Kiểm tra Kiểu Tĩnh trên Giao diện** | *Static Type Checking* | Phần 4 & Phần 5 (Web) | Chặn tổ hợp vô nghĩa ngay lúc người chơi đang ghép trên vòng tròn, chỉ gợi ý nút khớp kiểu dữ liệu kèm thông báo tiếng Việt. |
