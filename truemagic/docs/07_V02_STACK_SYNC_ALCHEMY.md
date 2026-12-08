# TrueMagic v0.2 — Đặc Tả Tháp Vòng Xếp Chồng, Đồng Niệm Lệch ("Tế Đàn Sống") & Giả Kim Vật Phẩm

> **Đặc tả máy (Source of Truth):** [truemagic_v0.2.json](../specs/truemagic_v0.2.json)  
> **Kế thừa:** 100% tương thích ngược với `v0.1` ([01C_STACK_AND_SYNC_PORTS.md](./01C_STACK_AND_SYNC_PORTS.md) & [truemagic_v0.1.json](../specs/truemagic_v0.1.json)).

---

## 1. Tháp Vòng Xếp Chồng (`VerticalStack`)

Cho phép nối nhiều vòng phép hoàn chỉnh theo trục đứng 3D:
- **Tầng dưới** kết thúc bằng nút `TopPort` (Cổng Đỉnh, 2 ô, đặt trên vành ngoài).
- **Tầng trên** thay `src_main` tại Vòng 1 bằng `BottomPort` (Cổng Đáy, 1 ô, đặt tại Vòng 1) để hứng trọn dòng năng lượng + màu Tứ Tính còn lại (`effective_energy` sau hao hụt chuyển tầng) từ tầng dưới.

### 5 Điều kiện kết nối khắt khe
1. **Khớp cổng & kiểu dữ liệu:** Tầng dưới phải có `TopPort` (nhận dòng `Energy`), tầng trên phải có `BottomPort` tại Vòng 1.
2. **Tương thích Tứ Tính giữa 2 tầng:** Khoảng cách trục `d(E_tầng_dưới, E_tầng_trên)` chỉ được `0` (đồng hệ) hoặc `1` (kề nhau). Cấm nối thẳng cặp đối đỉnh (`d = 2`) **trừ khi** thi triển trên `altar_standard`, `maglev_engine` hoặc `living_altar_dragon`.
3. **Ngưỡng ổn định tầng dưới:** Tầng dưới bắt buộc phải có `U ≤ 1.0` trước khi truyền năng lượng lên tầng trên. Nếu `U > 1.0` → báo lỗi `STACK_LOWER_UNSTABLE` (sập tháp).
4. **Giới hạn chiều cao tháp:**
   - Pháp sư đơn lẻ (`hand_cast`, `sync = 1`): tối đa **3 tầng**.
   - Đồng Niệm (`sync ≥ 2`), `altar_standard`, `maglev_engine`, `living_altar_dragon`: tối đa **5 tầng**.
   - Vật phẩm Giả Kim nhỏ: `alchemy_ring` tối đa **1 tầng**, `alchemy_blade` tối đa **2 tầng**.
5. **Khóa phân vai đường ống (`Pipeline Contract`):**
   - **Tầng Đáy & Tầng Giữa (`1 .. N-1`):** Cấm đặt nút xả kết liễu (`Discharge`, `Absorb`, `Transmute` → báo lỗi `STACK_PREMATURE_DISCHARGE`). Thực nghiệm của vô số pháp sư đã chứng minh việc dùng vòng xả ở tầng giữa gây **lãng phí năng lượng và tụt hiệu suất cực lớn** *(xem chứng minh toán học chi tiết tại [07C_MATH_PROOF_STACK_PIPELINE.md](./07C_MATH_PROOF_STACK_PIPELINE.md))*.
   - **Tầng Đỉnh (`N`):** Cấm đặt `TopPort` (`STACK_TOP_HAS_TOP_PORT`) và **bắt buộc** có ít nhất 1 nguyên tử Tác Động xả ra thế giới (`STACK_TOP_MISSING_TERMINAL`).
6. **Phí điều phối & hao hụt truyền tầng:**
   - Hao hụt truyền tầng theo khoảng cách trục: `d=0: 4%`, `d=1: 10%`, `d=2: 28%` (được giảm theo `axis_loss_discount` của môi trường).
   - Phí tải điều phối cộng vào tầng trên: `+2.0 G` mỗi bậc tầng cao thêm.

---

## 2. Đồng Niệm Lệch ("Tế Đàn Sống" — Cổ Long) & Cửa Sổ Lệch Pha (`Sync Window`)

### 2.1. Phân bổ tải `ΔG` trong `living_altar_dragon`
- **Cổ Long (`G_dragon`, trần `Cp_dragon = 140.0`):** Gánh toàn bộ tải khung 7 vòng chính (`g_rings`), tải áp suất Mana (`g_mana_pressure`), và tải các nguyên tử nền từ Vòng 1 → Vòng 4.
- **Tư tế / Pháp sư (`ΔG_caster`):** Chỉ gánh phần tải gia tăng của các nhánh tùy biến — gồm nguyên tử đặt ở **Vòng 5 → Vòng 7**, toàn bộ **Vòng Con (`g_subcircle`)**, chuyển hóa trục/bơm phụ/nén bổ sung, cộng **phí đồng bộ khác loài `+2.4 G`**.
- **Đánh giá ổn định của Pháp sư:** `U_caster = ΔG_caster / Cp_caster`.

### 2.2. Cửa sổ Đồng Bộ Nhịp Niệm (`sync_desync_sec`)
- Đồng Niệm thường (`sync ≥ 2`): cửa sổ an toàn `≤ 0.50s`.
- Đồng Niệm Lệch Người – Rồng (`living_altar_dragon`): cửa sổ khắc nghiệt `≤ 0.25s`.
- Khi `|sync_desync_sec| > sync_window_sec`:
  - `over = |sync_desync_sec| - sync_window_sec`
  - Phạt tải lệch pha: `+14.0 × over` (nhân `×2.2` nếu là Cổ Long → kích hoạt cảnh báo **Cháy Thần Kinh / Neural Backlash**).
  - Hao hụt năng lượng lệch pha: `min(0.75, 0.35 × over)`.

---

## 3. Phần Cứng Giả Kim Vật Phẩm (`ExecutionHost` v0.2)

| `host_id` | Tên | Trần Vòng | Trần Tháp | `Cp` | Giảm phạt trục | Độ bền cơ bản | Suy hao/lần |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `alchemy_ring` | Nhẫn Giả Kim (Tĩnh) | 2 | 1 | Cố định `12.0` | `0%` | `3` lần | `8%` |
| `alchemy_blade` | Kiếm / Khiên Giả Kim | 4 | 2 | Cố định `26.0` | `10%` | `5` lần | `5%` |
| `maglev_engine` | Máy Giả Kim Từ Trường | 7 | 5 | Cố định `65.0` | `35%` | `50` lần | `1%` |
| `living_altar_dragon` | Tế Đàn Sống (Cổ Long) | 7 | 5 | `Cp_caster × 1.35` (tách `ΔG`) | `60%` | Tự vá sinh học | `0%` |

- Vượt trần vòng của vật liệu (VD: khắc vòng 3 lên Nhẫn Giả Kim 2 vòng) → báo lỗi `RESOURCE_LIMIT_ERROR / HOST_RING_LIMIT_EXCEEDED`.
- Khi vật phẩm chạy ở trạng thái **Quá tải (`1.0 < U ≤ 1.25`)**, hao mòn tăng `×2.5`; ở **Nguy kịch (`1.25 < U ≤ 1.5`)**, hao mòn tăng `×5.0`; ở **Vỡ vòng (`U > 1.5`)**, vật phẩm vỡ ngay lập tức (`0` lần dùng còn lại).
