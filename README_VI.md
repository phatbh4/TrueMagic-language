# TrueMagic — Ngôn Ngữ Vòng Ma Pháp 7 Tầng (`v0.1`)

> 🌐 **English version:** [README.md](./README.md)

> **Sứ mệnh dự án:** Hệ thống hóa phép thuật thành một ngôn ngữ có tính logic chặt chẽ — giúp phép thuật trong các câu chuyện trở nên hợp lý, nhất quán và mang lại chiều sâu thực sự cho thế giới giả tưởng.
>
> **Triết lý cốt lõi:** Phần đắt giá nhất của TrueMagic nằm ở **chuỗi logic của ngôn ngữ ma pháp** — giúp mọi phép thuật có sự liên kết chặt chẽ và cân bằng, tránh cảnh nhân vật niệm hết phép này tới phép kia mà chẳng ăn nhập gì với nhau, mỗi phép một kiểu. Toàn bộ phần lịch sử, kinh tế, địa hình hay tôn giáo đi kèm chỉ là **thế giới quan gợi ý** để bạn tham khảo hoặc dùng ngay. Bạn hoàn toàn có thể tùy biến theo ý mình: kể cả đẩy dòng thời gian đi thêm **30.000 năm** rồi cho **Bô Hoàng** xuất hiện, *tay phải đấm Đại Thừa, tay trái túm cổ Chaos God* cũng chẳng sao cả!

- **Chơi thử & Ghép phép trực tiếp trên Web (GitHub Pages):** https://phatbh4.github.io/TrueMagic-language/
- **Trang tải chính thức trên itch.io:** https://phatbh4.itch.io/truemagic
- **Mở thẳng TrueMagic Studio:** `./truemagic/web/truemagic_studio.html`
- **Bách Khoa Thế Giới Quan & Dòng Thời Gian (Web):** https://phatbh4.github.io/TrueMagic-language/truemagic/web/truemagic_world_bible.html *(hoặc mở `./truemagic/web/truemagic_world_bible.html`)*
- **Tổng quan Thế Giới Quan (Markdown):** `./truemagic/Cấu trúc thế giới/00_Tong_quan_the_gioi.md`
- **Giấy phép Mở cho Lore & Thế Giới Quan (`CC BY 4.0`):** Tự do viết truyện, làm game (kể cả thương mại) chỉ cần ghi nguồn — xem `./truemagic/Cấu trúc thế giới/02_Giay_phep_va_Huong_dan_sang_tac.md`.
- **Chính sách Đóng góp Canon & Chia sẻ Ủng hộ (`90% / 10%`):** Các cốt truyện, vật phẩm hoặc mảnh lore phù hợp do cộng đồng sáng tạo và chia sẻ có thể được tuyển chọn bổ sung vào dự án (ghi rõ credit tác giả); nếu nhận được kinh phí ủng hộ từ cộng đồng cho phần đó, dự án **chia lại 90% cho tác giả** và chỉ giữ **10% duy trì dự án**.

---

## 1. Triết Lý & Đặc Điểm Cốt Lõi

- **Visual Dataflow trên 7 vòng đồng tâm:** Vòng 1 khóa cứng làm `Nguồn Mana Chính`, Vòng 2–7 sắp xếp tự do với sức chứa theo chu vi (`1, 2, 3, 4, 5, 6, 8` ô), hỗ trợ 4 loại dữ liệu ngữ cảnh (`Năng Lượng`, `Tọa Độ`, `Hướng`, `Thực Thể`).
- **Đại số Tứ Đại & Tứ Tính Aristotle:** 4 nguyên tố (*Hỏa – Khí – Thủy – Thổ*) sinh ra từ 2 trục tính chất (*Nóng/Lạnh × Khô/Ẩm*), kết hợp trạng thái chuyển pha **`Tinh Chất (Aether)`** khi hội tụ cân bằng cả 4 hệ.
- **Hàm Ma Pháp (Vòng Con — Epicycle):** Đóng gói chuỗi phép thành Vòng Con xoay quanh quỹ đạo vành cha với cơ chế kiểm tra chống đệ quy vô hạn.
- **2 Định luật bất biến:**
  1. **Bảo toàn năng lượng:** Mọi nhánh tách, vòng lặp hay vòng con đều chia sẻ chung ngân sách từ nguồn.
  2. **Độ cụ thể có giá:** Càng nhiều nhánh, điều kiện, chuyển trục, nén áp hay lồng vòng con → tải `G` càng tăng; tỷ số `U = G / Cp` quyết định 5 trạng thái bất ổn từ *Ổn định* tới *Vỡ vòng*.

---

## 2. Cấu Trúc Thư Mục

```text
TrueMagic-language/
├── index.html                                # Trang giới thiệu chính (GitHub Pages)
├── README.md                                 # Bản giới thiệu Tiếng Anh (Quốc tế)
├── README_VI.md                              # Bản giới thiệu Tiếng Việt
├── LICENSE                                   # Giấy phép kép MIT (Code) & CC BY 4.0 (Lore)
├── docs/
│   └── language_v2_research_notes.md         # Ghi chú nghiên cứu triết học & 6 trụ cột
└── truemagic/
    ├── docs/
    │   ├── TRUEMAGIC_CHARTER.md              # Hiến chương khởi tạo dự án
    │   ├── TRUEMAGIC_MASTER_SPEC.md          # Tài liệu tổng ngôn ngữ v0.1
    │   ├── TRUEMAGIC_PLAN.md                 # Lộ trình v0.1 -> v0.2
    │   ├── TRUEMAGIC_HANDOVER.md             # Tóm tắt tiến độ & bàn giao
    │   ├── 01A_7RINGS_AND_IMPACTS.md         # 7 vòng, khóa V1, 7 Tác động & Tổ hợp
    │   ├── 01B_SUBCIRCLE_FUNCTIONS.md        # Vòng Con (Epicycle) & chống đệ quy
    │   ├── 01C_STACK_AND_SYNC_PORTS.md       # Chuẩn 3 cổng v0.2 (Xếp chồng & Đồng niệm)
    │   ├── 02_MATH_AND_BALANCE.md            # Công thức tải G, Cp, U & cân bằng
    │   └── 03_GLYPH_ALPHABET.md              # 33 ký hiệu, 10 khung nhóm & chuẩn Hybrid B+A
    ├── specs/
    │   ├── truemagic_v0.1.json               # Đặc tả toán học & 33 nguyên tử
    │   ├── truemagic_visuals_v0.1.json       # Tọa độ hình học chuẩn hóa của 33 ký hiệu
    │   └── game_ready/                       # Gói JSON Game-Ready cho Godot / Unity / JS (Items, Resources, Bestiary)
    ├── simulator/                            # Bộ biên dịch & mô phỏng lõi Python
    │   ├── model.py, spec.py, validator.py, engine.py, presets.py
    │   └── experiments/verify_math_v0_1.py
    ├── tests/
    │   └── test_truemagic_compiler.py        # Bộ kiểm thử đơn vị (pytest)
    ├── Cấu trúc thế giới/                    # Bách khoa Thế giới quan TrueMagic (23 tài liệu + bản đồ)
    │   ├── 00_Tong_quan_the_gioi.md          # Tổng quan & bản đồ điều hướng
    │   ├── 01_Ke_hoach_mo_rong_the_gioi.md   # Lộ trình mở rộng thế giới quan
    │   ├── 02_Giay_phep_va_Huong_dan_sang_tac.md # Giấy phép mở CC BY 4.0 & Vùng Đất Trắng (Sandbox)
    │   ├── 03_Moi_cot_truyen_va_Y_tuong_Game.md  # 12 Mồi cốt truyện & ý tưởng game theo từng kỷ nguyên
    │   ├── Địa hình/                         # Bản đồ nguyên bản chuẩn thủy văn–gió mùa & 6 bản vẽ kiến trúc SVG
    │   ├── Kinh tế/                          # 3 kỷ Giả Kim, Sổ tay Tài nguyên & Vật phẩm, Tiền tệ & Phiếu Mù Pha
    │   ├── Dân cư/                           # Văn hóa đời thường, Y học, Bệnh Khô Hốc & Xả Mana
    │   └── Chính trị - Tôn giáo/             # Kỹ trị Tam trụ, Hội Kín, Dòng thời gian 4 kỷ, Biên niên sử & Tôn giáo 4 tầng
    └── web/
        ├── truemagic_studio.html             # Phòng Thí Nghiệm Web (chạy offline/online)
        └── truemagic_world_bible.html        # Trang Bách Khoa Thế Giới Quan, Bản Đồ & Tạo Nhân Vật theo Kỷ Nguyên
```

---

## 3. Cách Chạy Thử Trên Máy

### Mở Web Studio (Không cần cài đặt)
Mở trực tiếp file `truemagic/web/truemagic_studio.html` (hoặc `index.html`) bằng Chrome / Edge / Firefox.

### Chạy Bộ Mô Phỏng & Kiểm Thử Python
```bash
python -m pytest truemagic/tests
```

---

## 4. Ủng Hộ & Đóng Góp

Nếu **TrueMagic** giúp ích cho câu chuyện, thế giới giả tưởng hoặc dự án game của bạn:
- ★ **Tặng 1 Star** cho kho lưu trữ này trên GitHub.
- 💬 Tham gia [GitHub Discussions](https://github.com/phatbh4/TrueMagic-language/discussions) hoặc mở [Issues](https://github.com/phatbh4/TrueMagic-language/issues) để đề xuất tổ hợp phép mới, góp lore hoặc cân bằng công thức.
- ☕ **Ủng hộ Quốc tế (Ko-fi):** https://ko-fi.com/truemagiclanguage *(hoặc nhấn nút **`♥ Ủng hộ`** trên Web để quét VietQR trong nước)*.
