# TrueMagic — Hiến Chương Khởi Tạo Ngôn Ngữ (Project Charter)

> **Trạng thái:** Đã chốt định hướng nền tảng bởi Game Director (2026-12-03).  
> **Phạm vi:** Dự án ngôn ngữ ma pháp độc lập tại `truemagic/`, **tách biệt hoàn toàn** với `Arcane Pipe 3.2.0-partB` (không chia sẻ hay chỉnh sửa bộ 18 ký hiệu khóa cứng của bản cũ).

---

## 1. Các Quyết Định Nền Tảng Đã Chốt

1. **Tên & Không gian làm việc (`1A`):**
   - Tên ngôn ngữ: **TrueMagic**
   - Thư mục độc lập: `truemagic/` (`docs/`, `specs/`, `simulator/`, `web/`, `tests/`).
2. **Nền tảng triết học & Hệ nguyên tố (`2A`):**
   - Đồng bộ 100% triết học phương Tây: **Tứ Đại + Tứ Tính Aristotle** (*Hỏa – Khí – Thủy – Thổ* sinh ra từ 2 trục tính chất *Nóng/Lạnh × Khô/Ẩm*), kết hợp tinh thần vòng tổ hợp đồng tâm ***Ars Magna*** (Ramon Llull) và ngôn ngữ ký hiệu tính toán ***Characteristica Universalis*** (Leibniz).
   - Chuyển hóa nguyên tố là **phép toán đại số trên trục tính chất** (đảo 1 trục = chuyển sang nguyên tố kề; đảo 2 trục = xung khắc đối đỉnh).
3. **Mô hình ngôn ngữ & Mức độ lập trình (`3A`):**
   - **Visual Dataflow + Điều kiện & Vòng con** vẽ trên **vòng tròn đồng tâm**.
   - Vừa biên dịch được thành thuật toán/luồng dữ liệu chặt chẽ, vừa đọc được bằng mắt theo cấu trúc vòng tròn.

---

## 2. 6 Điểm Thiếu Hụt Cốt Lõi (Kim Chỉ Nam Phát Triển)

Phạm vi ưu tiên của **TrueMagic `v0.1` (`3A`)** tập trung giải quyết triệt để **4 trụ cột đầu**, và để ngỏ 2 trụ cột sau cho các phiên bản mở rộng nếu cần:

- **[Trụ cột 1 — Ưu tiên `v0.1`] Đồ thị luồng dữ liệu tự do (DAG / AST):** Thoát khỏi 5 ô cố định; hỗ trợ đổi thứ tự toán tử, chạy song song nhiều nhánh nguyên tố và hợp nhất dòng chảy.
- **[Trụ cột 2 — Ưu tiên `v0.1`] Hợp thành & Vòng con (Sub-circles / Functions):** Đóng gói một vòng phép thành "hàm" để vòng lớn gọi lại, lồng ghép và tái sử dụng.
- **[Trụ cột 3 — Ưu tiên `v0.1`] Luồng điều khiển thực sự (`Sensor / When / If / Loop`):** Rẽ nhánh theo điều kiện thực tế và vòng lặp có điều kiện dừng rõ ràng.
- **[Trụ cột 4 — Ưu tiên `v0.1`] Truyền ngữ cảnh (Context Passing):** Đầu ra sự kiện trước (tọa độ va chạm, mục tiêu trúng, hướng bay) trở thành đầu vào cho bước hoặc vòng con kế tiếp.
- **[Trụ cột 5 — Dự phòng tương lai] Biến & Trạng thái cục bộ (Variables / State).**
- **[Trụ cột 6 — Dự phòng tương lai] Biểu thức số học tổng quát & Đệ quy tự do.**

---

## 3. Lộ Trình Đề Xuất Cho `TrueMagic v0.1`

1. **Giai đoạn 1 — Kiến trúc Ngôn ngữ & Đại số Tứ Tính** (`arcane-linguist` + `arcane-mathematician`):
   - Định nghĩa hệ kiểu dữ liệu (Type System), Đại số Tứ Tính (2 trục *Hot/Cold × Dry/Wet*), cách ánh xạ đồ thị DAG + Vòng con lên hình học vòng tròn đồng tâm.
2. **Giai đoạn 2 — Ngôn ngữ Thị giác & Bộ Ký Hiệu Lõi** (`arcane-glyph-artist` + `arcane-linguist`):
   - Thiết kế bảng chữ cái ký hiệu mới riêng cho **TrueMagic** (Nút Cảm biến, Nút Điều kiện, Toán tử Tứ Tính, Cổng nối Vòng con).
3. **Giai đoạn 3 — Bộ Biên Dịch & Web Sandbox thử nghiệm** (`arcane-programmer` + `arcane-qa`):
   - Xây trình biên dịch Python + giao diện Web tương tác cho phép vẽ/ghép vòng **TrueMagic** và chạy mô phỏng từng bước trực tiếp trên trình duyệt.
