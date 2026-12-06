# TrueMagic — Kế Hoạch Phát Triển Dự Án (Đã Cập Nhật 7 Hướng Mở Rộng)

> **Tài liệu nền tảng:** [TRUEMAGIC_MASTER_SPEC.md](./TRUEMAGIC_MASTER_SPEC.md)  
> **Nguyên tắc triển khai:** Chia nhỏ từng phần rõ ràng, xong phần nào bàn giao cho **Game Director duyệt** rồi mới làm tiếp. Tách làm 2 mốc lớn:
> - **Mốc `v0.1` (Lõi Ngôn Ngữ Đơn Pháp Sư — Phần 1 → Phần 6):** Hoàn thiện cấu trúc 7 vòng, khóa vòng 1 Mana, sắp xếp tự do vòng 2–7, mở rộng Tác động & tổ hợp, Vòng Con xoay quanh tâm, Toán học tải, Ký hiệu, Python Simulator và Web Studio.
> - **Mốc `v0.2` (Đại Ma Pháp & Phần Cứng Vật Liệu — Phần 7 → Phần 8):** Mở rộng lên Xếp chồng vòng dọc, Đồng niệm 2–3 pháp sư, Giả kim khắc vật phẩm và Tế đàn ổn định đại ma pháp (và sẵn sàng port Godot 4).

---

## Bảng Tổng Quan Lộ Trình

| Phần | Giai đoạn | Phụ trách | Nội dung & Đầu ra chính | Mốc |
| :---: | :--- | :--- | :--- | :---: |
| **1A** | **Cấu Trúc 7 Vòng, Vòng 1 Mana & Mở Rộng Tác Động** | `arcane-linguist` | `truemagic/docs/01A_7RINGS_AND_IMPACTS.md` — Khóa vòng 1 là Mana, tự do vòng 2–7 (kể cả bơm thêm Mana gây rủi ro quá tải), mở rộng ký hiệu Tác động, giới hạn số ký hiệu/vòng & quy tắc tổ hợp hiệu ứng | `v0.1` |
| **1B** | **Hàm Ma Pháp (Vòng Con Xoay Quanh Tâm)** | `arcane-linguist` + `arcane-glyph-artist` | `truemagic/docs/01B_SUBCIRCLE_FUNCTIONS.md` — Quy tắc đóng gói/gọi Hàm ma pháp, hiển thị dạng vòng tròn nhỏ xoay quanh tâm (quỹ đạo vệ tinh), cổng truyền 4 kiểu dữ liệu & trần độ sâu lồng | `v0.1` |
| **1C** | **Chuẩn Cổng Kết Nối (Chuẩn Bị Cho Xếp Chồng Dọc & Đồng Niệm)** | `arcane-linguist` + `arcane-mathematician` | `truemagic/docs/01C_STACK_AND_SYNC_PORTS.md` — Định nghĩa quy tắc kết nối khắt khe giữa các vòng xếp chồng trục dọc và điểm đồng bộ cho 2–3 pháp sư (thiết kế sẵn giao diện cổng ngay từ `v0.1`) | `v0.1` |
| **2** | **Toán Học Tứ Tính, Bảo Toàn & Tải Vòng** | `arcane-mathematician` | `truemagic/docs/02_MATH_AND_BALANCE.md`<br>`truemagic/specs/truemagic_v0.1.json` — Hao hụt đổi trục (`0/1/2`), phí tải 7 vòng, phạt xung đột khi bơm thêm Mana vòng ngoài, phí lồng Vòng Con | `v0.1` |
| **3** | **Bảng Ký Hiệu Thị Giác TrueMagic** | `arcane-glyph-artist` + `arcane-linguist` | `truemagic/docs/03_GLYPH_ALPHABET.md` — Hệ hoa văn riêng biệt hoàn toàn với bản cũ cho 4 nguyên tố Tứ Đại, 23+ nguyên tử, đường truyền 4 kiểu & quỹ đạo Vòng Con | `v0.1` |
| **4** | **Bộ Biên Dịch & Mô Phỏng Lõi Python** | `arcane-programmer` + `arcane-qa` | `truemagic/simulator/` + `truemagic/tests/` — Kiểm lỗi 3 tầng (Cú pháp / Kiểu / Tài nguyên), chạy mô phỏng từng bước bằng tiếng Việt, pass 100% `pytest` | `v0.1` |
| **5** | **Phòng Thí Nghiệm Web Tiếng Việt** | `arcane-programmer` + `arcane-glyph-artist` | `truemagic/web/truemagic_studio.html` — Ghép phép 7 vòng bằng tiếng Việt, vẽ Vòng Con xoay quanh tâm trực quan, chạy mô phỏng & xem tải `U` | `v0.1` |
| **6** | **Kiểm Định Tổng Thể & Chốt Mốc `v0.1`** | `arcane-qa` + `arcane-programmer` | `truemagic/specs/fixtures/golden_cases.json` + `truemagic/docs/06_QA_REPORT.md` — Nghiệm thu toàn bộ `v0.1` | `v0.1` |
| **7** | **Đại Ma Pháp: Xếp Chồng Dọc & Đồng Niệm** | `arcane-linguist` + `arcane-mathematician` + `arcane-programmer` | `truemagic/docs/07_VERTICAL_STACK_AND_COCAST.md` — Hiện thực hóa Tháp vòng xếp chồng chiều dọc (điều kiện kết nối khắt khe) & Đồng niệm 2–3 pháp sư (đồng bộ nhịp niệm, cộng gộp sức chứa tải `Cp`) | `v0.2` |
| **8** | **Giả Kim Vật Phẩm & Tế Đàn Ổn Định** | `arcane-linguist` + `arcane-mathematician` + `arcane-programmer` | `truemagic/docs/08_ALCHEMY_AND_ALTAR.md` — Khắc ma pháp lên vật thể (giới hạn theo *Độ rộng bề mặt* = số vòng, *Độ bền vật liệu* = trần tải `Cp`) & Tế đàn (vật liệu tăng ổn định, giảm hao hụt cho đại ma pháp) | `v0.2` |

---

## Đánh Giá Sơ Lược Tính Khả Thi Của 7 Hướng Phát Triển

1. **Mở rộng ký hiệu Tác động + giới hạn ký hiệu/vòng + tổ hợp hiệu ứng:**
   - **Khả thi: Rất cao (`v0.1` — Phần 1A).** Cần định nghĩa tổ hợp theo *quy luật thuộc tính* thay vì viết tay từng cặp để tránh bùng nổ tổ hợp khi mở rộng.
2. **Cấu trúc 7 vòng ma pháp:**
   - **Khả thi: Cao (`v0.1` — Phần 1A).** Rất hợp truyền thống 7 tầng trời / 7 bước giả kim phương Tây. Quy ước *7 là số vòng tối đa* (phép nhỏ dùng 2–3 vòng, đại ma pháp dùng 5–7 vòng) để tránh rối mắt.
3. **Hàm ma pháp (Vòng Con xoay quanh tâm):**
   - **Khả thi: Rất cao (`v0.1` — Phần 1B).** Khớp hoàn hảo với mỹ thuật quỹ đạo hành tinh phương Tây (*Epicycle*) và cơ chế gọi hàm; cần giới hạn độ sâu lồng (tối đa 2–3 tầng) để chống đệ quy vô hạn.
4. **Đồng niệm 2–3 pháp sư:**
   - **Khả thi: Cao (`v0.2` — Phần 7, đặt sẵn cổng ở Phần 1C).** Tương đương *đa luồng đồng bộ (Sync Barrier)* trong lập trình; cần cơ chế phạt khi các pháp sư lệch nhịp niệm.
5. **Khóa cứng Vòng 1 là Mana, Vòng 2–7 tự do (cho phép bơm thêm Mana vòng ngoài):**
   - **Khả thi: Rất cao (`v0.1` — Phần 1A).** Tạo điểm khởi phát chuẩn (`main()`) nhưng giữ trọn tự do lập trình; bơm thêm Mana vòng ngoài giống *ép xung (overclock)* — rất mạnh nhưng tăng vọt rủi ro quá tải/xung đột dòng chảy.
6. **Xếp chồng nhiều vòng theo chiều dọc (điều kiện kết nối khắt khe):**
   - **Khả thi: Cao (`v0.2` — Phần 7, chuẩn hóa cổng ở Phần 1C).** Tương đương chuỗi module/tháp chương trình; điều kiện kết nối khắt khe (khớp kiểu dữ liệu + khớp trục tính chất + tải ổn định) sẽ giữ cân bằng tốt và cực đẹp khi lên 3D Godot.
7. **Ma pháp vật phẩm (7a. Khắc giả kim theo độ rộng & độ bền; 7b. Tế đàn ổn định đại ma pháp):**
   - **Khả thi: Rất cao (`v0.2` — Phần 8).** Đóng vai trò "phần cứng chạy mã ma pháp": *Độ rộng* = giới hạn số vòng/ký hiệu, *Độ bền* = trần chịu tải `Cp`, *Tế đàn* = bộ ổn áp giúp chạy đại ma pháp 6–7 vòng hoặc tháp vòng dọc mà không vỡ.
