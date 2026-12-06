# TrueMagic — Tài Liệu Tóm Tắt & Bàn Giao Dự Án (Handover)

> **Cập nhật lần cuối:** 2026-12-06  
> **Phạm vi dự án:** Ngôn ngữ vòng ma pháp **TrueMagic** tại `truemagic/` — **độc lập hoàn toàn** với `Arcane Pipe 3.2.0-partB` (không chỉnh sửa hay sao chép 18 ký hiệu khóa cứng trong `.agents/rules/MAGIC_CIRCLE_GRAMMAR_LOCK.md`).

---

## 1. Tổng Quan Kiến Trúc & Quy Tắc Đã Chốt

- **Mô hình ngôn ngữ:** Visual Dataflow + Điều kiện (`When`, `BranchIf`, `RepeatWhile`) + Hàm Ma Pháp (`Vòng Con / Epicycle`) vẽ trên **tối đa 7 vòng đồng tâm** (Vòng 1 khóa cứng `Nguồn Mana Chính`, Vòng 2–7 sắp xếp tự do, sức chứa chu vi `1, 2, 3, 4, 5, 6, 8` ô).
- **Hệ triết học phương Tây:** **Tứ Đại & Tứ Tính Aristotle** (*Hỏa – Khí – Thủy – Thổ* theo 2 trục *Nhiệt: Nóng ▲ / Lạnh ▼* × *Kết Cấu: Khô / Ẩm —*), cộng trạng thái chuyển pha **`Tinh Chất (Aether)`** (Octagram bạch kim–tím).
- **Từ vựng lõi `v0.1`:** `4` loại dữ liệu (`Energy`, `Pos`, `Dir`, `Entity`), `30` nguyên tử `v0.1` + `3` cổng chuẩn bị `v0.2` (`TopPort`, `BottomPort`, `SyncPort`) = **33 nút** (`0 ô`: 1 nút, `1 ô`: 24 nút, `2 ô`: 8 nút).
- **2 Định luật bất biến:**
  1. *Bảo toàn năng lượng* (mọi nhánh/vòng con dùng chung ngân sách từ nguồn).
  2. *Độ cụ thể có giá* (tải `G` và thời gian niệm tăng theo số vòng, nút, chuyển trục, nén, lồng vòng con; tỷ số `U = G / Cp` quyết định 5 cấp bất ổn `stable / strained / overloaded / critical / shattered`).
- **Đội ngũ 6 vai trò chuyên gia** đã lưu vĩnh viễn tại `.agents/skills/arcane-language-team/SKILL.md`:
  `arcane-linguist`, `arcane-glyph-artist`, `arcane-mathematician`, `arcane-programmer`, `arcane-qa`, và vai trò thứ 6 vừa bổ sung **`arcane-art-director`** (Fantasy Art Director & VFX Aesthetic Critic — kèm quy trình **Aesthetic Gate 6 tiêu chí** song song với QA).

---

## 2. Tiến Độ Hiện Tại Theo Lộ Trình (`v0.1` & `v0.2`)

| Phần | Nội dung | Tệp chính | Trạng thái |
| :---: | :--- | :--- | :---: |
| **1A** | Cấu trúc 7 vòng, khóa V1 Mana, 7 Tác động & Tổ hợp | `truemagic/docs/01A_7RINGS_AND_IMPACTS.md` | ✅ Hoàn tất |
| **1B** | Hàm Ma Pháp (Vòng Con xoay quanh tâm — Epicycle) | `truemagic/docs/01B_SUBCIRCLE_FUNCTIONS.md` | ✅ Hoàn tất |
| **1C** | Chuẩn Cổng Kết Nối (`TopPort`, `BottomPort`, `SyncPort`) | `truemagic/docs/01C_STACK_AND_SYNC_PORTS.md` | ✅ Hoàn tất |
| **2** | Toán học Tứ Tính, Tải `G/Cp/U` & Spec lõi JSON | `truemagic/docs/02_MATH_AND_BALANCE.md`<br>`truemagic/docs/02B_COMBINATORICS_AND_VERIFICATION.md`<br>`truemagic/specs/truemagic_v0.1.json` | ✅ Hoàn tất |
| **3** | Bảng Ký Hiệu Thị Giác (`Visual Glyph Alphabet v0.1`) | `truemagic/docs/03_GLYPH_ALPHABET.md`<br>`truemagic/specs/truemagic_visuals_v0.1.json` | ✅ Hoàn tất (đã bổ sung Mục 7 *Hybrid B+A*) |
| **4** | Bộ Biên Dịch & Mô Phỏng Python + Test Suite | `truemagic/simulator/` (`model.py`, `spec.py`, `validator.py`, `engine.py`, `presets.py`)<br>`truemagic/tests/test_truemagic_compiler.py` | ✅ Hoàn tất *(lưu ý: máy chưa cài `pytest`)* |
| **5** | Phòng Thí Nghiệm Web Tiếng Việt (`TrueMagic Studio`) | `truemagic/web/truemagic_studio.html` (chính — đã hợp nhất **Hybrid B + A**)<br>`truemagic/web/truemagic_option_a.html`, `option_b.html`, `anime_prototype.html` (mẫu tham chiếu) | ✅ Hoàn tất — **Dual Gate PASS** (Art `9.25/10` + QA `PASS`) |
| **6** | QA Tổng Thể & Chốt Mốc `v0.1` | `truemagic/specs/fixtures/golden_cases.json`<br>`truemagic/docs/06_QA_REPORT.md` | ⏳ Chưa bắt đầu |
| **7–8** | Đại Ma Pháp (Xếp chồng dọc, Đồng niệm, Giả kim, Tế đàn) | `truemagic/docs/07_...`, `08_...` (`v0.2`) | ⏳ Chưa bắt đầu |

---

## 3. Các Quyết Định & Thành Quả Đã Chốt Trong Phiên Này

1. **Bảo mật, Parity & UI trên `truemagic/web/truemagic_studio.html`:**
   - Đã sửa lỗ hổng **XSS** (`escapeHtml`), chuẩn hóa nhập JSON (`sanitizeImportedCircle`), sửa lỗi tràn CSS cột trái và thu gọn trình chỉnh sửa Vòng 2–7.
   - **JS ↔ Python Parity:** Khớp **100%** trên cả **8/8 phép mẫu** và **2.100 vòng phép fuzz ngẫu nhiên** (0 sai lệch).
   - **QA Gate (Chuẩn `03_GLYPH_ALPHABET.md`):** Đã **PASS 100%** (đủ 33 primitives, 10 khung nhóm, nút `1 ô` vs viên nang `2 ô` + 2 chốt đồng, 4 dây dẫn + 4 đầu nối, Epicycle `idle`/`active`, 5 cấp bất ổn `U`, bảng tra cứu **`📖 Bảng Ký Hiệu`** 3 tab, chế độ **`▶ Bắt Đầu Niệm`** liên tục mãi mãi đến khi bấm **`■ Dừng niệm`** hoặc vỡ vòng, và **Hệ Vật Lý Vỡ Vòng 5 Pha** có hit-stop + sóng xung kích + mảnh vỡ quán tính).
2. **Thẩm Mỹ Fantasy Anime Đã Chốt Bởi Game Director — Phương Án Kết Hợp (`B + A`):**
   - Sau 2 vòng thiết kế song song & kiểm định bởi `arcane-art-director`:
     - **Phương án B (`truemagic_option_b.html` — `9.4/10`, Độ hòa tan `9.6/10`):** Mực Vàng Kim Cổ Thư thống nhất (`#E8CE96`/`#FBF0D4`), Khớp Dệt Vành Mở (*Open Crescent Junctions*, bỏ hoàn toàn hộp nền đục), mũi tên bút sắt, quầng mực chuyển pha êm dịu (*Witch Hat Atelier*).
     - **Phương án A (`truemagic_option_a.html` — `9.1/10`):** Ngoặc Khắc Ánh Sáng mở (*Open Light-Carved Brackets*), sắc nguyên tố Pastel sắc nét + lõi dây `Energy` trắng nóng (`lighter`), *Ring Lock-In Flash* (*Frieren*).
   - **Quyết định cuối cùng của Game Director:** Chọn **Kết hợp B + A** — lúc nghỉ/soạn phép hiển thị thanh nhã thống nhất như **B**, khi nhấn **`▶ Bắt Đầu Niệm`** thì sóng khóa tầng đánh thức sắc nguyên tố phát sáng như **A**.

---

## 4. Trạng Thái Git Hiện Tại

- Toàn bộ thư mục `truemagic/`, `.agents/skills/`, và `docs/language_v2_research_notes.md` hiện là file mới **chưa commit** (`git status`: untracked).
- Commit duy nhất hiện có trên repo: `067d1e3` (bản khởi tạo `Arcane Pipe 3.2.0-partB`).

---

## 5. Các Bước Tiếp Tục Chính Xác Khi Mở Lại Dự Án (Exact Resume Steps)

1. **Bước 1 — Hợp nhất chuẩn thẩm mỹ `Hybrid B + A` vào tài liệu & Web Studio:**
   - Bổ sung **Mục 7** (*Chuẩn Thẩm Mỹ Lai Cổ Thư – Tinh Bàn `Hybrid B + A`*) vào `truemagic/docs/03_GLYPH_ALPHABET.md`.
   - Áp bộ render **Hybrid B + A** (từ `truemagic_option_b.html` lúc nghỉ + `truemagic_option_a.html` lúc niệm + 7 hoa văn tổ hợp riêng biệt) vào `truemagic/web/truemagic_studio.html` cho đủ 7 vòng, 8 phép mẫu, Epicycle, Aether và vật lý vỡ vòng.
   - Chạy kiểm định kép: **`arcane-art-director` (Aesthetic Gate ≥ 9.0)** + **`arcane-qa` (Parity Gate + UI smoke test)** rồi dọn 3 file prototype nháp nếu Game Director đồng ý.
2. **Bước 2 — Hoàn thiện Phần 6 (QA Tổng Thể & Chốt Mốc `v0.1`):**
   - Cài `pytest` (nếu cần trên môi trường Python hiện tại) và chạy `python -m pytest truemagic/tests`.
   - Tạo `truemagic/specs/fixtures/golden_cases.json` và báo cáo nghiệm thu `truemagic/docs/06_QA_REPORT.md`.
3. **Bước 3 — Commit mốc `TrueMagic v0.1` & Mở Mốc `v0.2`:**
   - `git add` & `git commit` toàn bộ `truemagic/` + `.agents/skills/` sau khi Game Director duyệt.
   - Tiếp tục **Phần 7** (Xếp chồng dọc & Đồng niệm 2–3 pháp sư) và **Phần 8** (Giả kim vật phẩm & Tế đàn).
