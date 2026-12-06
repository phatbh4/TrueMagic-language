# Ghi Chú Nghiên Cứu & Điểm Thiếu Hụt Cốt Lõi — Định Hướng Ngôn Ngữ Vòng Ma Pháp Mới

> Tài liệu này lưu lại kết quả phân tích trước khi khởi tạo ngôn ngữ ma pháp mới (độc lập với `Arcane Pipe 3.2.0-partB`).

## 1. Nền tảng triết học phương Tây tương đồng để đồng bộ với Vòng Ma Pháp
- **Aristotle — Tứ Đại & Tứ Tính:** 4 nguyên tố (*Hỏa – Khí – Thủy – Thổ*) sinh ra từ 2 trục tính chất (*Nóng/Lạnh × Khô/Ẩm*). Chuyển hóa nguyên tố là phép toán đảo 1 tính chất; xung khắc là trái ngược cả 2 tính chất.
- **Stoicism — *Pneuma* & *Sympatheia*:** Dòng sinh khí thống nhất (tương đồng *Khí/Qi*) và sự cộng hưởng vũ trụ lý giải cơ chế kích hoạt hiện tượng qua vòng phép.
- **Giả Kim Thuật & Hermetic — *Prima Materia* & *Tria Prima*:** Chuyển hóa từ vật chất nguyên thủy chưa định hình qua các tầng biến tính, lưu chuyển và cố định.
- **Ramon Llull — *Ars Magna* (thế kỷ 13):** Đĩa tròn đồng tâm xoay được để tổ hợp ký hiệu thành mệnh đề mới — tiền thân lịch sử của vòng tròn tổ hợp phương Tây.
- **Leibniz — *Characteristica Universalis* (thế kỷ 17):** Bảng chữ cái ký hiệu phổ quát có thể biên dịch và tính toán chính xác (*"Calculemus!"*).

## 2. Chẩn đoán bản cũ (`Arcane Pipe 3.2.0-partB`)
- Gần nhất với **Fixed-Function Pipeline / Typed Configuration DSL** (5 ô cấu hình tuyến tính cố định `1 → 2 → 3 → 4 → 5`).
- `prc_split` và `prc_loop` chỉ là cờ/hệ số điều chỉnh, chưa phải cấu trúc điều khiển thực sự.

## 3. 6 Điểm Thiếu Hụt Cốt Lõi (Kim chỉ nam phát triển ngôn ngữ mới)
1. **Cây cú pháp / Đồ thị tự do (AST / DAG):** Thoát khỏi 5 ô tuyến tính cố định; cho phép đổi thứ tự toán tử, chạy song song nhiều nhánh khác nguyên tố và hợp nhất dòng chảy.
2. **Hợp thành & Vòng con (Functions / Sub-circles):** Đóng gói một vòng phép thành "hàm" để vòng lớn gọi lại, lồng ghép và tái sử dụng.
3. **Luồng điều khiển thực sự (`If / When / Loop`):** Rẽ nhánh theo điều kiện thực tế và vòng lặp có điều kiện dừng động.
4. **Truyền dữ liệu & Ngữ cảnh (Data & Context Passing):** Đầu ra của bước/sự kiện trước (tọa độ va chạm, mục tiêu trúng, hướng bay) trở thành đầu vào cho bước hoặc vòng con kế tiếp.
5. **Cảm biến môi trường (Input / Sensors):** Các nút đọc dữ liệu thế giới (vị trí, khoảng cách, trạng thái mục tiêu, nguyên tố xung quanh) để thuật toán có dữ liệu xử lý.
6. **Biến & Trạng thái (Variables / State):** Khả năng lưu giá trị trung gian (như năng lượng dư, bộ đếm, mục tiêu đã khóa) giữa các bước xử lý.

## 4. Hướng đi đã chốt bởi Game Director
- **Mô hình:** Hướng B — Ngôn ngữ lập trình dạng luồng dữ liệu & thuật toán, giữ ý tưởng **niệm theo vòng tròn đồng tâm**.
- **Độc lập:** Không phát triển chung hay chỉnh sửa vào bộ ngôn ngữ `Arcane Pipe 3.2.0-partB` hiện có.
