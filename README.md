# Arcane Language — Hệ Ngôn Ngữ Ma Pháp 5 Tầng (Standalone)

Dự án độc lập tách riêng phần **Ngôn ngữ Ma Pháp** từ *Arcane Pipe* để nghiên cứu, mở rộng và phát triển song song (cả logic biên dịch DSL lẫn hệ thống hoa văn thị giác).

## Cấu trúc dự án
- `simulator/` & `specs/`: Bộ biên dịch & đặc tả chuẩn Python cho **Arcane Pipe DSL `3.2.0-partB`** (5 tầng: Nguồn → Nguyên tố → Thể truyền → Xử lý → Tác động, 18 ký hiệu, công thức quá tải `U`, phân nhánh, vòng lặp, ổn định).
- `tests/`: Bộ 83 bài kiểm thử Python (`pytest`).
- `client/`: Dự án Godot 4.7 gọn nhẹ gồm:
  - `scripts/core/`: Port GDScript 100% tương đương (`ArcaneCircleCompiler`, `ArcaneSpecLoader`, `ArcanePipelineEngine`...).
  - `scripts/visuals/arcane_circle_renderer.gd`: Bộ vẽ **Ngôn ngữ Hoa văn Vòng Ma Pháp 5 tầng** (18 ký hiệu + 3 Phù hiệu tâm + 16 biến thể song nguyên tố 70/30).
  - `shaders/arcane_circle_instability.gdshader`: Shader 4 tầng bất ổn theo tỷ số tải `U`.
  - `tests/run_golden_tests.gd`: Bộ 24 Golden Parity tests xác minh kết quả Python ↔ GDScript khớp tuyệt đối.
- `web/`:
  - `arcane_circle_5tier_grammar.html`: **Bản HTML thử nghiệm tương tác** (xem từng ký hiệu lẻ theo 5 tầng và thử kết hợp trực tiếp trong trình duyệt).
  - `arcane_pipe_motifs_sheet.jpg`: Bảng tư liệu hoa văn tham khảo.
- `docs/game_design/`: Đặc tả đầy đủ DSL (`v3.1.0-partA` → `v3.2.0-partB`).
- `.agents/rules/MAGIC_CIRCLE_GRAMMAR_LOCK.md`: Quy tắc khóa cứng hình học 18 ký hiệu & 3 Phù hiệu tâm (yêu cầu xác nhận 2 lần trước khi sửa).

## Cách chạy nhanh
1. **Mở bản HTML thử nghiệm:** Mở trực tiếp `web/arcane_circle_5tier_grammar.html` bằng trình duyệt bất kỳ.
2. **Chạy Python tests:**
   ```powershell
   d:\Code\arcane-pipe\.venv\Scripts\pytest -q
   ```
3. **Chạy Godot Golden Parity tests (24/24):**
   ```powershell
   Godot_v4.7.2-stable_win64_console.exe --headless --path d:\Code\arcane-language\client --script res://tests/run_golden_tests.gd
   ```
