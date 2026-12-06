# Kế Hoạch Mở Rộng Cấu Trúc Thế Giới — TrueMagic

> **Tài liệu gốc:** [00_Tong_quan_the_gioi.md](./00_Tong_quan_the_gioi.md)  
> **Mục tiêu:** Lấp đầy các khoảng trống thế giới quan sau khi trích xuất & kiểm định 8 nguồn NotebookLM, đảm bảo mọi thiết lập mới khớp 100% với đặc tả kỹ thuật tại `truemagic/docs/`.

---

## 1. Các Quyết Định Đã Chốt (Baseline)

- **Nguồn Mana Vòng 1 của máy Giả Kim Từ Trường (Mag-Lev):** Máy chỉ gánh tải cấu trúc $C_p$ và độ chính xác hình học; nguồn Mana Vòng 1 do **tập thể công nhân $C_p$ thấp bơm mana thô theo ca** (qua tụ đệm Đá Tụ Năng) hoặc đặt cố định trên **Tế Đàn công nghiệp**.
- **Loại bỏ *Nhẫn Giả Kim Hai Tầng*:** Đã gỡ khỏi lore chính thức để thiết kế công cụ ám sát mới tuân thủ nghiêm ngặt luật diện tích vòng (`01C`), luật không bảo lưu vĩnh cửu và toán học `Cp` (`02_MATH_AND_BALANCE.md`).

---

## 2. Lộ Trình Viết Tiếp (5 Đợt Ưu Tiên)

### Đợt 1 — Địa Lý, Bản Đồ & Tuyến Tài Nguyên *(✅ Đã hoàn thành)*
1. **Đã chốt bản đồ nguyên bản chuẩn địa chất – thủy văn – gió mùa:** [ban_do_the_gioi_truemagic.jpg](./%C4%90%E1%BB%8Ba%20h%C3%ACnh/ban_do_the_gioi_truemagic.jpg) và tài liệu phân vùng chính thức [Ban_do_dia_ly_va_vung_mien.md](./%C4%90%E1%BB%8Ba%20h%C3%ACnh/Ban_do_dia_ly_va_vung_mien.md).
2. **Đã khóa đầy đủ:** 7 vùng chính (bao gồm Rừng Nguyên Sinh & Đồng Bằng Nông Nghiệp ven sông), 4 Khu Vực Cực Đoan (`Lò Siêu Nóng`, `Đứt Gãy Mỏ Đá Tụ Năng`, `Tâm Vịnh Siêu Bão`, `Băng Hà Cực Nam`) và **Vùng Đất Mới Phía Đông** dành riêng cho *Kỷ Nguyên Khai Phá*.

---

### Đợt 2 — Xương Sống Chính Trị & Lịch Sử *(✅ Đã hoàn thành)*
1. **Đã chốt mô hình nhà nước Kỹ trị Tam trụ:** *Pháp viện Chuẩn hóa* + *Tổng cục Hạ tầng* + *Viện Giám Sát & Hiến Binh*; cơ chế **Hội Đồng Tam Trụ** (bỏ phiếu 2/3, không có Quốc hội → giải thích sự trỗi dậy của **Các Hội Kín & Gia tộc lũng đoạn xuyên 3 trụ**). Cập nhật tại [The_che_ky_tri_tam_tru_va_can_bang_quyen_luc.md](./Ch%C3%ADnh%20tr%E1%BB%8B%20-%20T%C3%B4n%20gi%C3%A1o/The_che_ky_tri_tam_tru_va_can_bang_quyen_luc.md).
2. **Đã hoàn thiện hồ sơ *Chiến tranh Thứ hai* (đại chinh phạt Kỵ binh thời sơ khai vài trăm năm trước, mô hình Đế quốc Mông Cổ):** Khớp trực tiếp với bản đồ Đợt 1 tại [Lich_su_chien_tranh_thu_hai.md](./Ch%C3%ADnh%20tr%E1%BB%8B%20-%20T%C3%B4n%20gi%C3%A1o/Lich_su_chien_tranh_thu_hai.md).

---

### Đợt 3 — Thiết Kế Công Cụ Ám Sát Mới *(Đã tách sang giai đoạn Chế tạo Ma cụ — Phần 8 / `v0.2`)*
- Tạm đóng trong giai đoạn xây dựng thế giới quan; sẽ thiết kế đồng bộ cùng toàn bộ hệ thống **Ma cụ & Giả Kim (`v0.2`)** dựa trên khung ràng buộc vật lý đã ghi sẵn tại [Chien_tranh_thu_hai_va_an_ninh_am_sat.md](./Ch%C3%ADnh%20tr%E1%BB%8B%20-%20T%C3%B4n%20gi%C3%A1o/Chien_tranh_thu_hai_va_an_ninh_am_sat.md).

---

### Đợt 4 — Tôn Giáo, Giáo Phái & Văn Hóa Đời Thường *(✅ Đã hoàn thành)*
1. **Đã chốt hệ sinh thái tôn giáo 4 tầng** tại [Tin_nguong_te_dan_va_bien_dang_ngon_ngu.md](./Ch%C3%ADnh%20tr%E1%BB%8B%20-%20T%C3%B4n%20gi%C3%A1o/Tin_nguong_te_dan_va_bien_dang_ngon_ngu.md): Thánh Điện Đại Tinh Bàn (độc lập ngoài nhà nước), Tôn thờ Tự nhiên & Sinh vật cực đoan (chủ đạo tại *Vùng Đất Mới Phía Đông*), Tôn giáo đối lập thua Thánh Chiến (thâm nhập từ nước nhỏ, nông thôn & khu ổ chuột), và Đa thần dân gian (rải rác / hệ thống ẩn).
2. **Đã chốt chính thức Mảng 7 Văn hóa Đời thường** tại [Doi_song_van_hoa_va_tang_lop_Cp_thap.md](./D%C3%A2n%20c%C6%B0/Doi_song_van_hoa_va_tang_lop_Cp_thap.md).

---

### Đợt 5 — Kinh Tế Vi Mô & Đồng Bộ Spec Kỹ Thuật *(✅ Đã hoàn thành)*
1. **Đã chốt hệ tiền tệ 3 bậc (*Đồng Khắc – Bạc Mạch – Vàng Tinh*), định mức ca bơm mana & bảng giá tham chiếu** tại [Tien_te_va_dinh_muc_kinh_te.md](./Kinh%20t%E1%BA%BF/Tien_te_va_dinh_muc_kinh_te.md).
2. **Đã đồng bộ ngược vào `truemagic/docs/01C_STACK_AND_SYNC_PORTS.md`:** Thêm dòng môi trường chạy **Máy Giả Kim Từ Trường (Mag-Lev cỡ lớn)** mở `5–7 vòng` + lồng Vòng Con và cấp Mana Vòng 1 qua ca bơm mana `Cp` thấp / Tế Đàn công nghiệp.

---

## 3. Quy Trình Kiểm Định Sau Mỗi Đợt
- Mỗi đợt viết xong đều đối chiếu lại với `truemagic/docs/` (`01A`, `01B`, `01C`, `02_MATH_AND_BALANCE.md`) để đảm bảo không phát sinh mâu thuẫn vật lý hay lệch thuật ngữ.
- Cập nhật bảng điều hướng trong [00_Tong_quan_the_gioi.md](./00_Tong_quan_the_gioi.md) và kiểm tra 100% liên kết nội bộ.
