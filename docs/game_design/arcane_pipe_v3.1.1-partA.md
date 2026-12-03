# Arcane Pipe DSL — Đặc tả kỹ thuật `3.1.1-partA` (Phần A: Cấp 0–1)

Tài liệu đặc tả chính thức cho ngôn ngữ vòng ma pháp **Arcane Pipe DSL** phiên bản `3.1.1-partA` (phạm vi MVP 12 ký hiệu, Cấp 0–1), áp dụng các quyết định đã được Game Director chốt sau AP-001. Bản `3.1.0-partA` được lưu nguyên trạng trong `specs/archive/`.

---

## 1. Hai Định Luật Nền & Kiến Trúc Đường Ống

### Hai định luật bất biến
1. **ĐL1 — Bảo toàn năng lượng:** Không có ký hiệu hay tổ hợp nào tạo thêm mana ($L_{\text{total}} \in [0.05,\; 0.80]$, $M_{\text{rem}} \le 0.95\,M_{\text{in}}$). Chia nhánh không sinh sát thương tổng miễn phí ($M_{\text{split}} \le 1.00$).
2. **ĐL2 — Độ cụ thể có giá:** Nâng mức tinh chỉnh (Lv1 → Lv2 → Lv3), thêm tầng xử lý hoặc hòa trộn hệ giúp tăng uy lực/kiểm soát nhưng đánh đổi bằng thời gian niệm, hao hụt và tải cấu trúc $G$ theo quy luật lợi ích giảm dần.

### Đường ống 5 tầng & Hệ thống kiểu dữ liệu
Dòng chảy một chiều từ tâm ra viền:

```text
nguồn(chuẩn, <M_in>)
  -> chuyển(<hệ_1> [| <hệ_2>])
  -> định_hình(<dạng>, lv=<1..3>)
  [-> xử_lý(<bộ_1>(lv=<1..3>)[, <bộ_2>(lv=<1..3>)])]
  -> tác_động(<kiểu>, lv=<1..3>)
```

| Tầng | Tên | Đầu vào | Đầu ra | Số lượng | Ký hiệu MVP (12) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | Nguồn | `ManaPool` | `RawMana` | Đúng 1 | `src_std` |
| 2 | Chuyển hóa | `RawMana` | `ElementalStream` | 1 đơn hoặc 2 hòa trộn | `elem_fire`, `elem_water`, `elem_wood`, `elem_earth` |
| 3 | Định hình | `ElementalStream` | `ShapedSpell` | Đúng 1 (Lv 1–3) | `shp_bolt`, `shp_area` |
| 4 | Xử lý | `ShapedSpell` | `ProcessedSpell` | 0–2 khác nhau (Lv 1–3) | `prc_split`, `prc_stab` |
| 5 | Tác động | `ProcessedSpell` | `WorldEffect` | Đúng 1 (Lv 1–3) | `imp_blast`, `imp_pierce`, `imp_cling` |

> **6 ký hiệu tách sang Phần B:** `src_pure`, `shp_beam`, `shp_shield`, `prc_loop`, `prc_comp`, `imp_trig`.

### 3 nhóm lỗi biên dịch / kiểm tra
- `SYNTAX_ERROR`: Thiếu tầng bắt buộc (1, 2, 3, 5), sai thứ tự tầng, trùng ký hiệu Tầng 4, vượt quá 2 ký hiệu Tầng 4, sai mức tinh chỉnh.
- `TYPE_COMPATIBILITY_ERROR`: Lệch kiểu đường ống, nối cặp xung khắc, hòa trộn 2 hệ giống nhau.
- `RESOURCE_LIMIT_ERROR`: $M_{\text{in}} \notin [10, 100]$, vượt trần $M_{\text{in}}$ theo cấp nhân vật, hoặc quá tải vượt ngưỡng vỡ vòng ($U > 1.50$).

---

## 2. Bộ Công Thức Tính Toán Chính

### 2.1. Công thức Mana, Hao hụt & Thời gian niệm

1. **Tổng Mana tiêu hao ($M_{\text{total}}$):**
   $$M_{\text{total}} = M_{\text{in}} + \sum_{i \in \text{vòng}} C_i + C_{\text{blend}}$$

2. **Tổng tỷ lệ hao hụt ($L_{\text{total}}$) và Mana còn lại ($M_{\text{rem}}$):**
   Tách riêng tổng hao hụt dương ($L_+$) và tổng giảm hao hụt ($L_-$), giới hạn trần giảm hao hụt $L_{\text{red\_cap}} = 0.08$:
   $$L_{\text{base}} = L_+ + L_{\text{blend}} - \min(L_- + L_{\text{dialect\_blend}},\; 0.08)$$
   $$L_{\text{total}} = \text{clamp}\left(L_{\text{base}} + L_{\text{instab}}(U),\; 0.05,\; 0.80\right)$$
   $$M_{\text{rem}} = M_{\text{in}} \times (1 - L_{\text{total}})$$

3. **Thời gian niệm ($T_{\text{cast}}$):**
   $$T_{\text{raw}} = t_{\text{src}} + t_{\text{elem}} + \sum_{i \in \{3,4,5\}} (t_i + \Delta t_{\text{ref},i}) + t_{\text{combo}}$$
   $$T_{\text{charge}} = 0.010 \times \max(0,\; M_{\text{in}} - 20)$$
   $$T_{\text{cast}} = T_{\text{raw}} \times m_{\text{dialect\_cast}} \times \left(1 - \min(0.075,\; 0.015 \times \text{rank}_{\text{fam}})\right) + T_{\text{charge}}$$

---

### 2.2. Mô hình Tải ($G$), Sức chứa ($C_p$) & Tỷ lệ tải ($U$)

1. **Tổng tải cấu trúc ($G$):**
   $$M_{\text{rated}} = 25 + 5(\text{Lv}_{T3}-1) + 5(\text{Lv}_{T5}-1) + B_{\text{stab}}$$
   Trong đó $B_{\text{stab}}$ lần lượt là `+15 / +25 / +35` ở Lv1/Lv2/Lv3; không có `prc_stab` thì bằng 0.
   $$g_{\text{mana}}(M_{\text{in}}) = 0.04 \times \max(0,\; M_{\text{in}} - 20) + 0.60 \times \left[\max\left(0,\; \frac{M_{\text{in}} - M_{\text{rated}}}{10}\right)\right]^2$$
   $$G = g_{\text{src}} + g_{\text{elem}} + \sum_{i \in \{3,4,5\}} \left(g_i + \Delta g_{\text{ref},i}\right) + g_{\text{interact}} + g_{\text{combo}} + g_{\text{mana}}(M_{\text{in}})$$

2. **Sức chứa vòng ($C_p$):**
   `Ổn Định` (`prc_stab`) đóng vai trò chính là **mở rộng sức chứa $C_p$** (+2.5 / +4.5 / +6.0 ở Lv1 / Lv2 / Lv3; cộng thêm +0.8 khi đi cùng hệ Hỏa):
   $$C_{p,\text{base}}(\text{Lv}) = 11.0 + 0.7 \times (\text{Lv} - 1)$$
   $$C_{p,\text{raw}} = C_{p,\text{base}}(\text{Lv}) + C_{p,\text{stab}} + C_{p,\text{interact}} + \min(1.25,\; 0.25 \times \text{rank}_{\text{fam}})$$
   $$C_p = \max\left(6.0,\; C_{p,\text{raw}} \times m_{\text{dialect\_cap}}\right)$$

3. **Tỷ lệ sử dụng tải ($U$):**
   $$U = \frac{G}{C_p}$$
   Nếu $U > 1.50$: kích hoạt lỗi `ERR_CRITICAL_OVERLOAD_SHATTER` (vỡ vòng trước khi phóng).

---

### 2.3. Đường cong thưởng lõm 3 bậc $R_{\text{load}}(U)$ & 4 bậc bất ổn xác định

$$
R_{\text{load}}(U) =
\begin{cases}
1.00 + 0.15 \times \dfrac{U}{0.70} & \text{nếu } 0 \le U \le 0.70 \quad (\text{Bậc 1: An toàn, độ dốc } +0.214) \\[10pt]
1.15 + 0.05 \times \dfrac{U - 0.70}{0.30} & \text{nếu } 0.70 < U \le 1.00 \quad (\text{Bậc 2: Căng tải lõm, độ dốc } +0.167,\; \max = 1.20) \\[10pt]
\max\left(0.60,\; 1.20 - 0.80 \times (U - 1.00)\right) & \text{nếu } U > 1.00 \quad (\text{Bậc 3: Quá tải, độ dốc } -0.800)
\end{cases}
$$

| Bậc bất ổn | Mã | Khoảng $U$ | Hao hụt cộng thêm $L_{\text{instab}}$ | Phạt chính xác | Phản chấn (tỷ lệ $M_{\text{in}}$) | Trạng thái 2D |
| :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| 0 | `INSTAB_STABLE` | $[0.00,\; 0.70]$ | `+0%` | `0%` | `0%` | Phát sáng ổn định |
| 1 | `INSTAB_RESONANT` | $(0.70,\; 1.00]$ | `+0%` | `0%` | `0%` | Nhịp sáng cộng hưởng |
| 2 | `INSTAB_OVERLOADED` | $(1.00,\; 1.25]$ | `+5%` | `-5%` | `5%` | Tia lửa chớp giật |
| 3 | `INSTAB_CRITICAL` | $(1.25,\; 1.50]$ | `+12%` | `-12%` | `15%` | Rạn nứt đỏ cảnh báo |

---

### 2.4. Sức mạnh cuối, Chia nhánh, Chính xác & DoT theo tick

1. **Hệ số uy lực cộng ($K_{\text{total}}$) và Chính xác ($A_{\text{final}}$):**
   $$K_{\text{total}} = \text{clamp}\left(1.0 + \sum P_i + \Delta P_{\text{ref}} + P_{\text{dialect}},\; 0.50,\; 2.00\right)$$
   $$A_{\text{final}} = \text{clamp}\left(0.85 + \sum A_i + \Delta A_{\text{ref}} + A_{\text{instab}}(U),\; 0.50,\; 1.00\right)$$

2. **Hệ số chia nhánh ($M_{\text{split}}$) tuân thủ ĐL1:**
   Nếu không có `prc_split`: $n = 1,\; M_{\text{split}} = 1.00$.
   Nếu có `prc_split`:
- Mặc định: $n = 2,\; m_0 = 0.46$. Với hệ Thủy: $n = 3,\; m_0 = 0.31$ (bước tăng tinh chỉnh nhân $0.5$).
- $m_{\text{stream}} = \min\left(m_0 + \Delta m_{\text{ref}},\; \dfrac{1.00}{n}\right)$
- $M_{\text{split}} = \min\left(1.00,\; n \times m_{\text{stream}}\right)$

3. **Sức mạnh kỳ vọng tổng ($S_{\text{final}}$) và hiệu suất:**
   $$S_{\text{final}} = M_{\text{rem}} \times K_{\text{total}} \times R_{\text{load}}(U) \times M_{\text{split}} \times A_{\text{final}} \times K_{\text{rel}}$$
   $$S_{\text{per\_stream}} = \frac{S_{\text{final}}}{n}, \qquad \text{DPM} = \frac{S_{\text{final}}}{M_{\text{total}}}, \qquad \text{DPS}_{\text{eff}} = \frac{S_{\text{final}}}{T_{\text{cast}} + 0.50}$$
   Giáp mục tiêu áp dụng công thức `DamageMult = 1 - Armor * (1 - ArmorPen)` lên sát thương sau các hệ số khác.
   Chỉ số gốc M9: `imp_blast.power_bonus = 0.22`; `imp_pierce.power_bonus = 0.08`.
   `prc_stab` có `loss_rate` Lv1/Lv2/Lv3 là `0.00/-0.01/-0.02` và `accuracy_mod` tổng lần lượt `0.04/0.06/0.08`.

4. **DoT theo tick thời gian thật (`imp_cling`):**
- Chu kỳ tick: $\Delta t_{\text{tick}} = 0.50\text{s}$ (tick đầu tiên ở $t = 0.50\text{s}$).
  - Tổng số tick: $N_{\text{tick}} = \lfloor D_{\text{sec}} / 0.50 \rfloor$ (mặc định 4.0s = 8 ticks; hệ Mộc 5.0s = 10 ticks).
  - Sát thương mỗi tick: $S_{\text{tick}} = S_{\text{final}} / N_{\text{tick}}$.
  - Sát thương thực tế trong cửa sổ giao tranh $T_{\text{win}}$: $S_{\text{real}}(T_{\text{win}}) = S_{\text{tick}} \times \min\left(N_{\text{tick}},\; \lfloor T_{\text{win}} / 0.50 \rfloor\right)$.
  - DPM cửa sổ được chuẩn hóa thành $DPM(T) = D_{\text{real}}(T) / M_{\text{total}}$; báo cáo tại `2.5s` và `5.0s`.
  - Giới hạn cứng: tối đa `3` cộng dồn DoT; hiệu ứng làm chậm (Thủy + Bám) làm mới thời gian và không cộng dồn quá `40%`.

---

## 3. Quy Tắc `Vùng + Phân Nhánh` (`shp_area` + `prc_split`)

Tổ hợp `shp_area + prc_split` được phép ghép với cơ chế **Đa vùng con (`multi_sub_zones`)**. Người chơi chọn `targeting_mode`:

1. **Tự khóa (`auto_lock`):** Một chạm; vùng con tự khóa cụm gần nhất trong phạm vi `6.0m`. Hệ số bán kính là `0.72` (2 luồng) / `0.60` (3 luồng), overlap phụ `0.35` và tải combo `+1.10`.
2. **Tự định hướng (`manual_aim`):** Người chơi kéo để đặt hướng. Hệ số bán kính là `0.80` (2 luồng) / `0.68` (3 luồng), overlap phụ `0.50` và tải combo `+0.70`.
3. Cả hai chế độ cộng thời gian combo `+0.10s`. Nếu `shp_area + elem_earth` tạo `blocks_movement`, thời gian chặn giảm còn `50%` khi có `prc_split`.
4. **Quy tắc chồng lấn (Overlap Cap — bảo vệ ĐL1):** Nếu 1 mục tiêu đứng trong vùng giao nhau của $k$ vùng con ($1 \le k \le n$):
- Vùng con đầu tiên gây $100\%$ sát thương mỗi luồng ($m_{\text{stream}}$).
  - Mỗi vùng con chồng lấn thêm chỉ đạt hiệu suất theo chế độ (`0.35` hoặc `0.50`).
  - Tổng hệ số sát thương 1 mục tiêu chịu từ vùng chồng lấn bị chặn trần:
     $$M_{\text{overlap}}(k) = \min\left(1.00,\; m_{\text{stream}} \times \left[1 + \eta_{\text{mode}} \times (k - 1)\right]\right)$$
   Nhờ đó, `Vùng + Phân Nhánh` không bao giờ mạnh hơn `Vùng` thuần trên 1 mục tiêu đứng yên, nhưng vượt trội về độ phủ không gian khi đánh đàn 3–4 quái rải rác.

---

## 4. Hòa Trộn 2 Hệ: Chế Độ Chính Thức `70/30`

### 4.1. Quan hệ nguyên tố gốc
- **Vòng tương khắc ($1.30$ / bị khắc $0.75$):** Thủy > Hỏa > Mộc > Thổ > Thủy.
- **Cặp tương sinh:** Thủy ↔ Mộc, Hỏa ↔ Thổ (kích hoạt cộng hưởng trên mục tiêu dính ấn: $1.20$, +30% thời lượng hiệu ứng mới).

### 4.2. Thứ tự và trọng số chính/phụ

- Chế độ `70_30` là chế độ hòa trộn chính thức duy nhất của Phần A; thứ tự nguyên tố có ý nghĩa.
- Trọng số sát thương là `(0.70, 0.30)`; Tầng 2 có 4 hệ đơn và 12 cặp có thứ tự, tổng `16` lựa chọn và `13.824` cấu hình hợp lệ.
- Hệ chính áp dụng đầy đủ `atomic_mode_targets`, `add_flag` và chỉ số liên tục. Hệ phụ không kích hoạt `atomic_mode_targets`/`add_flag`; chỉ số liên tục áp dụng `30%` phần chênh so với giá trị nền.
- Ví dụ `imp_pierce + elem_earth`: xuyên giáp nền `0.35`; Thổ chính cho `0.50`, Thổ phụ cho `0.395`.
- Các chế độ `50/50` trước đây chỉ thuộc bản lưu trữ `3.1.0-partA`; chúng không còn là chế độ được hỗ trợ chính thức.

### 4.3. Công thức hòa trộn chỉ số Tầng 2 & Hệ số khắc hòa trộn
Với cặp hai hệ khác nhau $(e_1, e_2)$ có trọng số $(w_1, w_2)$:

- **Phụ phí cặp:**
  - **Cặp tương sinh** (Thủy+Mộc, Hỏa+Thổ): $C_{\text{blend}} = +1$, $L_{\text{blend}} = +0.03$, $t_{\text{blend}} = +0.10\text{s}$, $g_{\text{blend}} = +0.80$, thưởng cộng hưởng nội $b_{\text{syn}} = +0.05$.
  - **Cặp tương khắc** (4 cặp còn lại trên vòng khắc): $C_{\text{blend}} = +2$, $L_{\text{blend}} = +0.07$, $t_{\text{blend}} = +0.15\text{s}$, $g_{\text{blend}} = +1.60$, $b_{\text{syn}} = 0.00$.
- **Chỉ số tổng hợp Tầng 2:**
  $$C_{\text{elem}} = \text{round}(w_1 C_1 + w_2 C_2) + C_{\text{blend}}, \qquad L_{\text{elem}} = w_1 L_1 + w_2 L_2 + L_{\text{blend}}$$
  $$t_{\text{elem}} = \max(t_1, t_2) + t_{\text{blend}}, \qquad P_{\text{elem}} = w_1 P_1 + w_2 P_2, \qquad g_{\text{elem}} = w_1 g_1 + w_2 g_2 + g_{\text{blend}}$$
- **Hệ số khắc chế khi hòa trộn ($K_{\text{rel}}$):**
  $$K_{\text{rel}} = \min\left(1.25,\; w_1 \cdot k(e_1, e_{\text{target}}) + w_2 \cdot k(e_2, e_{\text{target}}) + b_{\text{syn}}\right)$$
  *Ví dụ đánh mục tiêu hệ Hỏa:*
- Đơn Thủy: $1.30$
- Hòa trộn `70/30` Thủy (chính) + Mộc (phụ): $0.7(1.30) + 0.3(0.75) + 0.05 = \mathbf{1.185}$
- Hòa trộn `70/30` Mộc (chính) + Thủy (phụ): $0.7(0.75) + 0.3(1.30) + 0.05 = \mathbf{0.965}$

---

## 5. Ngưỡng Ngắt Niệm `1.75 giây`

- **Ngưỡng an toàn:** `interrupt_threshold_sec = 1.75` giây (giảm từ `1.80s` ở v2).
- Thời gian nạp mana dùng `T_charge = 0.010 * max(0, M_in - 20)`: không cộng thêm ở `M_in <= 20`, và cộng `0.20s` tại `M_in = 40`.
- Vòng tinh chỉnh 2 giảm cast-time phổ thông: `src_std = 0.05s`; Hỏa/Thủy `0.20/0.15s`, Mộc/Thổ `0.25s`; phụ phí hòa trộn `0.05s`; Đạn/Vùng `0.15/0.30s`; Phân Nhánh/Ổn Định `0.15/0.20s`.
- Cast Lv2/Lv3 của Nổ là `0.52s` nền với `delta_cast_time = 0.65/0.65s`; Xuyên là `0.17s` nền với `delta_cast_time = 1.00/1.25s`; Bám là `0.10s` nền với `delta_cast_time = 0.05/0.10s`. Phân Nhánh dùng delta `0.05/0.225s`, Ổn Định `0.05/0.45s`.
- Tiêu chí kiểm chứng vòng 2: ít nhất **38%** cấu hình hợp lệ có `T_cast <= 1.75s`, đồng thời **10/10** cấu hình Burst đứng Top 10 DPM có `T_cast > 1.75s` (mục tiêu quan sát `1.80–2.45s`).
- **Khi $T_{\text{cast}} \le 1.75\text{s}$:** Vòng niệm thuộc vùng **An toàn**, miễn ngắt niệm trước đòn đánh thường (chỉ bị ngắt bởi khống chế cứng như Choáng/Đóng băng).
- **Khi $T_{\text{cast}} > 1.75\text{s}$:** Giao diện `dry_run` bật cờ cảnh báo `WARN_INTERRUPT_RISK_ABOVE_1_75S`. Trong thực chiến, nếu nhân vật trúng đòn gây sát thương trong lúc đang niệm vòng loại này:
  1. Vòng bị phá vỡ ngay lập tức (không tạo hiệu ứng).
  2. Mất **50%** lượng mana nạp ($0.50 \times M_{\text{in}}$).
  3. Chịu khóa niệm `0.40s` (`interrupt_lockout_sec`).

---

## 6. Phương Ngữ, Quen Tay & 10 Bộ Thủ 2D

- **3 Phương ngữ (`dialects`):**
  - `dialect_swift` (**Tốc Niệm**): $T_{\text{cast}} \times 0.88$, $C_p \times 0.90$, `power_bonus` $-0.04$.
  - `dialect_ritual` (**Nghi Lễ**): $T_{\text{cast}} \times 1.15$, $C_p \times 1.15$, `power_bonus` $+0.05$.
  - `dialect_harmony` (**Hài Hòa**): $T_{\text{cast}} \times 1.00$, $C_p \times 1.05$, giảm `0.02` hao hụt khi hòa trộn.
- **Quen tay (`familiarity`):** 5 bậc (mốc `10 / 30 / 60 / 100 / 150` lần niệm cùng cấu trúc). Mỗi bậc giảm `1.5%` thời gian niệm (tối đa `7.5%`) và cộng `+0.25` sức chứa $C_p$ (tối đa `+1.25`).
- **10 Bộ thủ (`radicals`):** `rad_core`, `rad_apex_up`, `rad_wave_down`, `rad_vein`, `rad_block`, `rad_vector`, `rad_field`, `rad_fork`, `rad_anchor`, `rad_burst_tip` — kết hợp đồng tâm từ tâm ra viền để tự động dựng hình 2D cho mọi tổ hợp.

---

## 7. Danh Sách 12 Mục Tiêu Kiểm Thử (`M1–M12`)

| Mã | Mục tiêu kiểm thử | Tiêu chí đạt (Pass Criteria) |
| :---: | :--- | :--- |
| **M1** | Bảo toàn năng lượng (ĐL1) | 100% tổ hợp thỏa mãn $L_{\text{total}} \in [0.05, 0.80]$, $M_{\text{rem}} \le 0.95 M_{\text{in}}$ và $M_{\text{split}} \le 1.00$. |
| **M2** | Đường cong thưởng lõm $R_{\text{load}}(U)$ | $R_{\text{load}}$ đạt đỉnh $1.20$ tại $U = 1.00$, lõm đúng 3 bậc; **0 tổ hợp** có $U > 1.15$ lọt Top 10 DPM. |
| **M3** | Vai trò mới của `Ổn Định` (`prc_stab`) | `prc_stab` chiếm **30%–65%** trong Top 20 DPM (không độc chiếm 100%); vòng nhẹ ($U \le 0.70$) không cần `prc_stab` vẫn cạnh tranh tốt. |
| **M4** | Cân bằng 4 nhóm kiểu chơi | Chênh lệch DPM cực đại giữa 4 nhóm (Burst, DoT, AoE, Đa luồng) **$\le 25\%$** ở cấu hình chuẩn ($M_{\text{in}} = 40$). |
| **M5** | Đánh đổi tinh chỉnh Lv1–Lv3 (ĐL2) | **0 tổ hợp** ép toàn bộ Lv3 (Tầng 3, 4, 5) lọt Top 10 DPM; cả 3 mức Lv1/Lv2/Lv3 đều có vùng tối ưu riêng theo $C_p$. |
| **M6** | Cân bằng 4 nguyên tố đơn | Ở trạng thái trung tính ($K_{\text{rel}} = 1.0$), chênh lệch trung vị và đỉnh DPM giữa Hỏa, Thủy, Mộc, Thổ **$\le 18\%$**. |
| **M7** | Hòa trộn 2 hệ (`70/30`) | Chỉ `70/30` là chính thức; $K_{\text{rel}} < 1.30$, độ đa dạng kèo giảm phương sai tối thiểu **30%**, tổng **13.824** cấu hình. |
| **M8** | Quy tắc `Vùng + Phân Nhánh` | Cả `auto_lock` và `manual_aim` phải giữ trần sát thương đơn mục tiêu và tăng tối thiểu **+15%** trên đội hình 4 quái ở hai layout tham chiếu. |
| **M9** | Phân hóa `Xuyên` vs `Nổ` | Trước mục tiêu giáp `0%`, `imp_blast` thắng `imp_pierce`; trước mục tiêu giáp `>= 40%`, `imp_pierce` vượt `imp_blast` tối thiểu **+12%**. |
| **M10** | DoT theo tick thời gian thật | `DPM(T) = D_real(T) / M_total`: Burst thắng tại `2.5s`, DoT thắng tại `5.0s`; Mộc+Bám kéo dài `5.0s` (10 tick). |
| **M11** | Ngưỡng ngắt niệm `1.75 giây` | Tối thiểu **38%** cấu hình hợp lệ (không gồm vòng vỡ `U > 1.50`) có $T_{\text{cast}} \le 1.75\text{s}$; **100%** Top 10 Burst vượt mốc đó. |
| **M12** | Kinh tế mana thấp & $C_p$ theo cấp | `Cp` cơ bản: Lv1 `11.0`, Lv3 `12.4`, Lv10 `17.3`. Mốc `M_in=10, 15`: vòng 4 tầng thắng cả DPS hiệu dụng và DPM; `M_in=18`: giao cắt tự nhiên, vòng nặng hơn DPM tối đa `+1.0%` (thực tế `+0.87%`); `M_in=20`: mốc biên trên, vòng 4 tầng vẫn thắng DPS hiệu dụng còn vòng nặng thắng DPM. Benchmark cấp 1 `M_in=10–30`, cấp 3 `M_in=40`. |