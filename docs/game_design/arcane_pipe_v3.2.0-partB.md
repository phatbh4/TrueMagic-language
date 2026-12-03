# Arcane Pipe DSL — Đặc tả kỹ thuật `3.2.0-partB` (Đủ 18 Ký Hiệu: Phần A + Phần B)

Tài liệu đặc tả cho ngôn ngữ vòng ma pháp **Arcane Pipe DSL** phiên bản `3.2.0-partB`, mở rộng từ bản `3.1.1-partA` (lưu nguyên trạng tại `specs/archive/arcane_pipe_v3.1.1-partA.json`) bằng đủ 6 ký hiệu Phần B đã được Game Director duyệt định hướng trong `AP-004` và `AP-005`.

---

## 1. Bảng 18 Ký Hiệu Chính Thức (5 Tầng)

| Tầng | Tên | Đầu vào → Đầu ra | Số lượng | Ký hiệu Phần A (12) | Ký hiệu Phần B (6) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Nguồn | `ManaPool → RawMana` | Đúng 1 | `src_std` (trung tính) | `src_pure` (chọn hệ nguồn) |
| 2 | Chuyển hóa | `RawMana → ElementalStream` | 1 đơn hoặc 2 (`70/30`) | `elem_fire`, `elem_water`, `elem_wood`, `elem_earth` | — |
| 3 | Định hình | `ElementalStream → ShapedSpell` | Đúng 1 (Lv 1–3) | `shp_bolt` (Đạn), `shp_area` (Vùng) | `shp_beam` (Tia), `shp_shield` (Khiên) |
| 4 | Xử lý | `ShapedSpell → ProcessedSpell` | 0–2 khác nhau (Lv 1–3) | `prc_split` (Phân Nhánh), `prc_stab` (Ổn Định) | `prc_loop` (Vòng Lặp), `prc_comp` (Nén) |
| 5 | Tác động | `ProcessedSpell → WorldEffect` | Đúng 1 (Lv 1–3) | `imp_blast` (Nổ), `imp_pierce` (Xuyên), `imp_cling` (Bám) | `imp_trig` (Kích Hoạt / Bẫy) |

> Toàn bộ 2 định luật nền **ĐL1 (Bảo toàn năng lượng)** và **ĐL2 (Độ cụ thể có giá)**, mô hình Tải `G` / Sức chứa `Cp` / `R_load(U)`, ngưỡng ngắt niệm `1.75s`, hòa trộn `70/30` (phụ phí niệm `+0.05s` cho cả cặp sinh và khắc), 3 phương ngữ và Quen tay được kế thừa nguyên vẹn từ `3.1.1-partA`.

---

## 2. Cơ Chế 6 Ký Hiệu Phần B

### 2.1. `src_pure` — Nguồn Thuần (Tầng 1)
- Cho phép người chơi chọn `source_element` (`elem_fire | elem_water | elem_wood | elem_earth`), đồng thời tương thích hệ số chuyên hệ nhân vật (`character_affinity` nhân vào phí tạo mana `M_in`).
- **Hao hụt chuyển hóa Tầng 1 → Tầng 2 (`L_conv`, kẹp trong `L_total ∈ [0.05, 0.80]`):**
  - Cùng hệ: `+0.00`
  - Đơn hệ sang hệ tương sinh: `+0.05`
  - Tương khắc: `+w_i × 0.35` (tính riêng từng thành phần theo trọng số `1.0` hoặc `0.70 / 0.30`)
- **Thưởng tương sinh lai Cách 2 (Quy tắc Y):** Kích hoạt khi Tầng 2 là cặp tương sinh `70/30` **VÀ** `source_element` thuộc 1 trong 2 hệ của cặp đó:
  - Nền chung: `+0.03` vào `K_total` (vẫn kẹp `<= 2.00`).
  - Thưởng riêng theo hệ chính 70% tại Tầng 5:
    - `elem_fire` + `imp_blast`: `+0.04` uy lực (`+0.2m` bán kính nổ).
    - `elem_earth` + `imp_pierce`: `+0.08` xuyên giáp (`0.50 → 0.58`, bảo vệ M9 ở giáp `0%`).
    - `elem_wood` + `imp_cling`: `+0.04` uy lực DoT (giữ `5.0s` / 10 tick, bảo vệ M10).
    - `elem_water` + `imp_cling | imp_pierce`: `+0.04` uy lực (và `imp_cling` tăng làm chậm `20% → 30%`, dưới trần `40%`).

### 2.2. `shp_beam` — Tia (Tầng 3)
- Tia tức thời theo đường thẳng (`12.0m`, rộng `0.8m`), chính xác cao (`+0.10`), xuyên nhiều mục tiêu với hệ số giảm dần `[1.0, 0.75, 0.55]`.
- Đánh đổi ĐL2: niệm chậm hơn Đạn (`0.28s` + delta Lv2/3 `0.14/0.28s`), tải `2.30` (+`1.20/2.70`).

### 2.3. `shp_shield` — Khiên (Tầng 3)
- Hấp thụ + Phản kích theo Tầng 5 (`shield_duration_sec = 3.5s`).
- Chia ngân sách `S_final` theo tỷ lệ **`70%` giáp ảo (`barrier_value`) + `30%` phản kích (`retaliate_damage`)**, tổng bằng `100% S_final` (giữ tuyệt đối ĐL1).

### 2.4. `prc_loop` — Vòng Lặp (Tầng 4)
- Chia năng lượng theo **thời gian** thành `2` nhịp liên tiếp (`0.40s` giữa mỗi nhịp) từ 1 lần niệm, với `M_loop <= 1.00` (ĐL1).
- Khi ghép chung `prc_split`, tổng hệ số là `M_split × M_loop <= 1.00`.

### 2.5. `prc_comp` — Nén (Tầng 4)
- Thu hẹp bán kính `Vùng` (`×0.70`) để tăng mạnh uy lực (`+0.12`, delta Lv2/3 `+0.08/+0.14`), đổi lại tải `G` và thời gian niệm tăng rất cao (`2.80` + `1.40/3.00`).
- **Xung khắc đối xứng (`incompatible_with`) với `prc_split`** (`ERR_INCOMPATIBLE_SYMBOLS`).

### 2.6. `imp_trig` — Kích Hoạt / Bẫy (Tầng 5)
- Đặt Ấn / Bẫy chờ kích hoạt (`arm_time_sec = 0.50s`, `trap_duration_sec = 8.0s`, hệ Mộc `+2.0s`), uy lực nền `+0.24`, bung khi địch chạm hoặc trúng phép kế tiếp.
- Giới hạn cứng tối đa **`3` bẫy hoạt động đồng thời** (`max_active_traps = 3`) để giữ ĐL1.
