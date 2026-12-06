# TrueMagic — Bảng Dữ Liệu Các Thành Phần Nguyên Tử (Phi-Nguyên Tố)

> **Quy ước:** Dùng **tên tiếng Việt ngắn gọn** làm tên chính thức khi thiết kế & đọc vòng phép; cột **Mã kỹ thuật** chỉ dùng cho lập trình viên khi viết trình biên dịch.

---

## Bảng 1: 4 Loại Dữ Liệu Chảy Trong Vòng Phép

| Tên tiếng Việt | Mã kỹ thuật | Nó là cái gì? | Ví dụ thực tế |
| :--- | :--- | :--- | :--- |
| **Năng Lượng** | `Energy` | Dòng mana (sau này sẽ mang thêm tính chất nguyên tố) | 40 mana chảy từ tâm vòng |
| **Tọa Độ** | `Pos` | Một điểm vị trí trong không gian | Chỗ pháp sư đứng, chỗ viên đạn vừa chạm |
| **Hướng** | `Dir` | Mũi tên chỉ phương hướng | Hướng tay chỉ, hướng đạn đang bay |
| **Thực Thể** | `Entity` | Một đối tượng sống hoặc vật thể cụ thể | Bản thân pháp sư, con quái vừa trúng đòn |

---

## Bảng 2: 11 Nguyên Tử Vật Lý & Hành Động (Tách từ các khối cũ)

| Nhóm | Tên tiếng Việt | Mã kỹ thuật | Vai trò ngắn gọn | Thay cho cái gì ở bản cũ? |
| :--- | :--- | :--- | :--- | :--- |
| **Hình thái** | **Điểm** | `Point` | Tạo 1 hạt/điểm năng lượng tại 1 tọa độ | Lõi của Đạn, Tia, Ấn |
| **Hình thái** | **Vùng** | `Field` | Tạo 1 vùng không gian có bán kính | Lõi của Vùng nổ, Vùng quét |
| **Hình thái** | **Vỏ** | `Shell` | Tạo lớp màng bọc quanh người hoặc dựng tường | Lõi của Khiên, Tường chắn |
| **Động học** | **Phóng** | `Propel` | Đẩy vật mang bay đi theo một `Hướng` | Biến Điểm thành Đạn / Tia |
| **Động học** | **Neo** | `Anchor` | Gắn cố định vào 1 `Tọa Độ` hoặc dính lên `Thực Thể` | Tạo Bẫy (neo đất) hoặc Bám (neo người) |
| **Biến đổi** | **Tách** | `Fork` | Chia 1 dòng năng lượng thành nhiều nhánh song song | Phân Nhánh (chia theo không gian) |
| **Biến đổi** | **Nhịp** | `Pulse` | Phát năng lượng lặp lại nhiều lần theo thời gian | Vòng Lặp / Đốt theo giây (DoT) |
| **Biến đổi** | **Nén** | `Focus` | Thu nhỏ kích thước để tăng mật độ / độ xuyên | Nén / Xuyên giáp |
| **Biến đổi** | **Ổn Định** | `Stabilize` | Gia cố khung vòng để chịu tải cao hơn | Ổn Định |
| **Hành động** | **Xả** | `Discharge` | Bung năng lượng thành sát thương / hiệu ứng | Nổ, Gây sát thương trực tiếp |
| **Hành động** | **Chắn** | `Absorb` | Biến năng lượng thành lớp hấp thụ đòn đánh | Phần giáp ảo của Khiên |

---

## Bảng 3: 9 Nguyên Tử Lập Trình & Vòng Con (Mới cho TrueMagic)

| Nhóm | Tên tiếng Việt | Mã kỹ thuật | Vai trò ngắn gọn | Ví dụ dùng trong phép |
| :--- | :--- | :--- | :--- | :--- |
| **Cảm biến** | **Bản Thân** | `Self` | Lấy thông tin người niệm (`Thực Thể`, `Tọa Độ`, `Hướng`) | Neo Khiên lên chính mình |
| **Cảm biến** | **Quét** | `Scan` | Dò tìm `Thực Thể` trong một `Vùng` theo tiêu chí | Tìm kẻ địch gần nhất / yếu máu nhất |
| **Cảm biến** | **Đọc Trạng Thái** | `SenseState` | Kiểm tra đặc tính của `Thực Thể` | Xem địch đang *Ẩm*, *Nóng* hay *đứng yên* |
| **Cảm biến** | **Sự Kiện** | `SenseEvent` | Bắt khoảnh khắc xảy ra va chạm / tác động | *Khi chạm*, *Khi địch bước vào*, *Khi bị đánh*, *Khi hết giờ* |
| **Điều khiển** | **Chờ Đến Khi** | `When` | Giữ phép chờ `Sự Kiện` xảy ra, rồi truyền tiếp `Tọa Độ / Thực Thể` vừa chạm | Đạn bay tới nơi → chạm → mới kích nổ |
| **Điều khiển** | **Nếu – Thì** | `BranchIf` | Rẽ làm 2 nhánh Đúng / Sai dựa trên `Đọc Trạng Thái` | Nếu địch đang *Ẩm* → đóng băng; không thì → đốt |
| **Điều khiển** | **Lặp Có Hạn** | `RepeatWhile` | Lặp lại thao tác khi điều kiện còn đúng (có số lần tối đa để không treo) | Lặp tối đa 3 lần chừng nào còn năng lượng |
| **Vòng Con** | **Đóng Gói Vòng** | `DefCircle` | Lưu 1 vòng nhỏ thành 1 ký hiệu riêng có cổng nhận dữ liệu | Tạo sẵn vòng con tên *"Vòng Nổ Nhỏ"* |
| **Vòng Con** | **Gọi Vòng Con** | `Invoke` | Đặt và kích hoạt vòng con ngay trên vành vòng lớn (dùng chung năng lượng vòng lớn) | Chạm mục tiêu → bung *"Vòng Nổ Nhỏ"* tại đúng chỗ chạm |

---

## Bảng 4: Thử Ghép Phép Bằng Tiếng Việt Thuần

| Phép muốn tạo | Cách ghép bằng nguyên tử **TrueMagic** |
| :--- | :--- |
| **Đạn Nổ** | `Điểm` + `Phóng(Hướng)` → `Chờ Đến Khi(Chạm)` → `Gọi Vòng Con(Vùng + Xả)` tại `Tọa Độ chạm` |
| **Khiên Phản Đòn** | `Vỏ` + `Neo(Bản Thân)` → `Tách(70% Chắn / 30% Chờ Đến Khi Bị Đánh → Xả)` |
| **Bẫy Chờ Địch** | `Điểm` + `Neo(Tọa Độ đất)` + `Vùng Quét` → `Chờ Đến Khi(Địch bước vào)` → `Gọi Vòng Con(Xả)` |
| **Bám Đốt Theo Giây** | `Điểm` + `Neo(Thực Thể trúng)` → `Nhịp(10 lần, mỗi 0.5s)` → `Xả` |
| **Phép Thông Minh (Mới!)** | `Quét(Địch gần nhất)` → `Đọc Trạng Thái` → `Nếu – Thì(Đang Ẩm ? Phóng Sét : Phóng Lửa)` |
