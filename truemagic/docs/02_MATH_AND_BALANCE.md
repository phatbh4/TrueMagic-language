# TrueMagic — Phần 2: Toán Học Tứ Tính, Bảo Toàn & Tải Vòng (`v0.1`)

> **Nguồn dữ liệu chuẩn:** [truemagic_v0.1.json](../specs/truemagic_v0.1.json)  
> **Script kiểm chứng thực nghiệm:** [verify_math_v0_1.py](../simulator/experiments/verify_math_v0_1.py)  
> **Quy ước:** Mọi con số trong tài liệu này đều được kiểm chứng trực tiếp bằng mô phỏng Python từ file đặc tả chuẩn, tuân thủ tuyệt đối 2 Định luật (*Bảo toàn năng lượng* và *Độ cụ thể có giá*).

---

## 1. Bảng Sức Chứa 7 Vòng & Tọa Độ Tứ Tính

### 1.1. Sức chứa ô và tải khung của 7 vòng đồng tâm
Càng mở rộng ra vành ngoài, chu vi chứa được nhiều ô hơn nhưng phí tải duy trì khung hình học cũng tăng dần:

| Vành | Số ô tối đa | Tải khung vòng | Vai trò đặc biệt |
| :---: | :---: | :---: | :--- |
| **Vòng 1** | `1 ô` | `0.4` | **Khóa cứng:** `Nguồn Mana Chính` *(hoặc `Cổng Đáy` khi xếp chồng `v0.2`)* |
| **Vòng 2** | `2 ô` | `0.6` | Khởi tạo nguyên tố / cảm biến đầu vào |
| **Vòng 3** | `3 ô` | `0.8` | Hình thái / động học cơ bản |
| **Vòng 4** | `4 ô` | `1.0` | Biến đổi / rẽ nhánh / gắn Vòng Con |
| **Vòng 5** | `5 ô` | `1.3` | Chiến thuật trung – cao |
| **Vòng 6** | `6 ô` | `1.7` | Đại ma pháp / ổn định & hội tụ |
| **Vòng 7** | `8 ô` | `2.2` | Vành ngoài cùng — giải phóng đại ma pháp |

> **Giới hạn chống trùng lặp:** Không đặt 2 ký hiệu giống hệt nhau trên cùng 1 vành; tối đa `1` nút `Bơm Mana Phụ` trên mỗi vành và tối đa `2` nút trên toàn bộ 7 vòng.

### 1.2. Tọa độ 2 trục Tứ Tính & Khoảng cách trục (`0 / 1 / 2`)
Mỗi nguyên tố Tứ Đại nằm ở 1 đỉnh của hình vuông trên 2 trục **Nhiệt (`+1` Nóng / `-1` Lạnh)** và **Kết Cấu (`+1` Khô / `-1` Ẩm)**:

| Nguyên tố | Mã | Trục Nhiệt | Trục Kết Cấu | Đặc tính cốt lõi |
| :--- | :--- | :---: | :---: | :--- |
| **Hỏa** | `elem_fire` | `+1` *(Nóng)* | `+1` *(Khô)* | Bùng nổ, thiêu đốt, sát thương cao |
| **Khí** | `elem_air` | `+1` *(Nóng)* | `-1` *(Ẩm)* | Tốc độ cao, lan rộng, đẩy/cuốn |
| **Thủy** | `elem_water` | `-1` *(Lạnh)* | `-1` *(Ẩm)* | Làm chậm, dẻo dai, dẫn trạng thái |
| **Thổ** | `elem_earth` | `-1` *(Lạnh)* | `+1` *(Khô)* | Cứng chắc, nặng, chắn đòn & xuyên phá |
| **Tinh Chất** *(Chuyển pha)* | `aether` | `0` | `0` | **Không chọn trực tiếp**; bỏ qua kháng nguyên tố & giáp thường (`×1.80` sát thương) |

**Công thức khoảng cách trục giữa hai nguyên tố $A$ và $B$:**
$$d(A, B) = \frac{|\text{Nhiệt}_A - \text{Nhiệt}_B| + |\text{Kết Cấu}_A - \text{Kết Cấu}_B|}{2} \in \{0, 1, 2\}$$

---

## 2. Hệ Công Thức Bảo Toàn, Hao Hụt & Tải Vòng

### 2.1. Hao hụt chuyển hóa & tải theo khoảng cách trục (`0 / 1 / 2`)
Khi dòng năng lượng trải qua `Đảo Tính Chất` hoặc `Hòa Trộn`, hao hụt và tải cộng thêm phụ thuộc trực tiếp vào số trục thay đổi:

| Khoảng cách trục `d` | Quan hệ | Hao hụt năng lượng | Tải cộng thêm | Ghi chú khi có Tế Đàn (`v0.2`) |
| :---: | :--- | :---: | :---: | :--- |
| **`0`** | Đồng hệ | `0%` | `+0.0` | Không đổi |
| **`1`** | Kề nhau *(Tương sinh)* | `6%` | `+1.5` | Giảm 50% (`3%` hao hụt, `+0.75` tải) |
| **`2`** | Đối đỉnh *(Xung khắc)* | `18%` | `+5.5` | Giảm 50% (`9%` hao hụt, `+2.75` tải) |

**Định luật 1 (Bảo toàn năng lượng):** Tổng năng lượng hiệu dụng luôn thỏa $0 \le E_{\text{hiệu dụng}} \le M_{\text{tổng}}$:
$$E_{\text{hiệu dụng}} = M_{\text{tổng}} \times \prod_k (1 - l_k) \times (1 - l_{\text{rò rỉ}})$$

### 2.2. Phạt `Bơm Mana Phụ` (Áp suất + Xung đột trục)
Mỗi lần đặt `Bơm Mana Phụ` (bơm lượng $M_{\text{phụ}}$ vào dòng gốc $M_{\text{chính}}$ với khoảng cách trục $d$):
$$G_{\text{bơm phụ}} = m_{\text{vòng con}} \times \left[ 6.0 \times \left(\frac{M_{\text{phụ}}}{M_{\text{chính}}}\right)^{1.5} + P_{\text{trục}}(d) \right]$$

| Khoảng cách trục `d` khi bơm | Phạt tải trục $P_{\text{trục}}(d)$ | Hao hụt bổ sung | Đặt trong Vòng Con (`m_vòng con`) |
| :---: | :---: | :---: | :--- |
| **`0`** *(Đồng hệ)* | `+0.5` | `3%` | Phạt tổng **nhân đôi độc lập (`×2.0`)**, không bị giảm bởi hệ số truyền tải nội bộ Vòng Con |
| **`1`** *(Kề nhau)* | `+2.0` | `8%` | Phạt tổng **nhân đôi độc lập (`×2.0`)**, không bị giảm bởi hệ số truyền tải nội bộ Vòng Con |
| **`2`** *(Xung khắc nặng)* | `+6.5` | `22%` | Phạt tổng **nhân đôi độc lập (`×2.0`)**, không bị giảm bởi hệ số truyền tải nội bộ Vòng Con |

> **Lưu ý về Tế Đàn (`v0.2`):** Khi thi triển trên **Tế Đàn Chuẩn**, cả **phạt tải trục $P_{\text{trục}}(d)$** lẫn **hao hụt bổ sung theo trục** của `Bơm Mana Phụ` đều được **giảm `50%`** (`axis_load_discount = 0.50`, `axis_loss_discount = 0.50`), trong khi phần phạt áp suất $6.0 \times (M_{\text{phụ}}/M_{\text{chính}})^{1.5}$ giữ nguyên. Giới hạn tối đa **`2` nút `Bơm Mana Phụ`** tính gộp cho cả Vòng Cha lẫn mọi Vòng Con.

### 2.3. Chồng nhiều tầng `Nén` (Tăng mật độ đơn mục tiêu vs. Tải hàm mũ)
Với $n$ tầng `Nén` nối tiếp trên cùng 1 luồng:
- **Hệ số mật độ sát thương đơn mục tiêu:** $D(n) = 1 + 0.45n + 0.15n(n-1)$
- **Tải cộng thêm theo hàm mũ:** $G_{\text{nén}}(n) = 2.2 \times (2.15^{n-1} - 1)$
- **Xuyên giáp:** Chặn trần tối đa **`85%`** (`max_armor_penetration = 0.85`) cho mọi trường hợp $n \ge 4$.

| Số tầng `Nén` (`n`) | Mật độ sát thương đơn | Xuyên giáp | Tỉ lệ bán kính | Tải cộng thêm $G_{\text{nén}}$ | Đánh giá cân bằng |
| :---: | :---: | :---: | :---: | :---: | :--- |
| **1 tầng** | `×1.45` | `15%` | `65%` | `+0.00` | An toàn, tối ưu cho đạn xuyên |
| **2 tầng** | `×2.20` | `35%` | `42%` | `+2.53` | Mạnh rõ rệt, bắt đầu căng tải |
| **3 tầng** | `×3.25` | `60%` | `27%` | `+7.97` | **Tia Cực Áp** — đẩy pháp sư đơn sang vùng *Quá tải* |
| **4 tầng** | `×4.60` | `85%` | `18%` | `+19.66` | Cực đoan — vỡ vòng ngay nếu thiếu `Ổn Định` / Tế Đàn |

### 2.4. Phí tải lồng Vòng Con (Hàm Ma Pháp)
Khi gọi Vòng Con ở độ sâu $k$, tải truyền về Vòng Cha bằng:
$$G_{\text{vòng con}} = \text{Phí điều phối}(k) + G_{\text{nội bộ}} \times \text{Hệ số truyền}(k)$$

| Độ sâu lồng vòng | Phí điều phối | Hệ số truyền tải nội bộ | Phụ phí thời gian niệm | Phạm vi cho phép |
| :---: | :---: | :---: | :---: | :--- |
| **Tầng 1** *(Vòng Con)* | `+1.5` | `×0.75` *(tiết kiệm 25% cấu trúc)* | `+0.20s` | Pháp sư đơn (`v0.1`) |
| **Tầng 2** *(Vòng Cháu)* | `+3.8` | `×0.90` | `+0.40s` | Pháp sư đơn (`v0.1`) |
| **Tầng 3** *(Đại lồng ghép)* | `+7.5` | `×1.15` | `+0.70s` | Chỉ mở khi có Tế Đàn / Đồng Niệm (`v0.2`) |

### 2.5. Tổng Tải `G`, Sức Chứa `Cp` & Thang Bất Ổn `U = G / Cp`
- **Tổng tải vòng:**
  $$G = G_{\text{khung vòng}} + G_{\text{nguyên tử}} + \left(\frac{M_{\text{tổng}}}{25}\right)^{1.15} + G_{\text{trục}} + G_{\text{bơm phụ}} + G_{\text{nén}} + G_{\text{vòng con}}$$
- **Sức chứa tải (`Cp`):**
  - Mốc gốc pháp sư chuẩn: `Cp_gốc = 22.0` *(Tân thủ `16.0`, Đại pháp sư `28.0`)*.
  - Mỗi nút `Ổn Định` cộng thêm sức chứa theo lợi suất giảm dần: $+22\% \times \sum_{i=1}^{k} 0.75^{i-1}$ *(1 nút `+22%`, 2 nút `+38.5%`, 3 nút `+50.9%`)*.
  - Môi trường & Đồng Niệm: **Tế Đàn Chuẩn** (`×1.60`), **Đồng Niệm 2 người** (`×1.65`), **Đồng Niệm 3 người** (`×2.20`).
- **Thời gian niệm:** Các ký hiệu trên cùng 1 vành chạy song song nên thời gian mỗi vành bằng nút chậm nhất trên vành cộng `+0.08s` cho mỗi nút song song thêm vào.

| Mức bất ổn | Khoảng chỉ số `U = G / Cp` | Rò rỉ năng lượng | Ý nghĩa & Rủi ro |
| :--- | :---: | :---: | :--- |
| **Ổn định** | `U < 0.75` | `0%` | An toàn tuyệt đối, phù hợp phép chiến đấu thường xuyên |
| **Căng tải** | `0.75 ≤ U ≤ 1.00` | `0%` | **Vùng hiệu suất tối ưu** cho phép chiến thuật 4–5 vòng |
| **Quá tải** | `1.00 < U ≤ 1.25` | `5%` | Rạn tia lửa, phản chấn nhẹ; vẫn giữ được chuyển pha *Tinh Chất* |
| **Nguy kịch** | `1.25 < U ≤ 1.50` | `15%` | Phản chấn mạnh, dễ vỡ vòng; **thất bại** chuyển pha *Tinh Chất* |
| **Vỡ vòng** | `U > 1.50` | `100%` | Vòng sụp đổ hoàn toàn, nổ ngược năng lượng vào người niệm |

### 2.6. Điều kiện Chuyển Pha `Tinh Chất (Aether)`
Một phép chỉ chuyển pha thành công sang **Tinh Chất (`Aether`)** khi thỏa **đồng thời cả 4 điều kiện**:
1. Hội tụ đủ **4 nguyên tố Tứ Đại** (*Hỏa + Khí + Thủy + Thổ*).
2. Tỉ lệ mỗi nguyên tố trong luồng đạt tối thiểu **`15%`** (tránh lách luật pha 1% tượng trưng).
3. Đạt tối thiểu **`2` tầng `Nén`** tới hạn.
4. Giữ được độ ổn định **`U ≤ 1.25`** (không rơi vào *Nguy kịch* hay *Vỡ vòng*).

---

## 3. Bảng Kết Quả Thực Nghiệm 5 Phép Mẫu

Số liệu xuất trực tiếp từ [verify_math_v0_1.py](../simulator/experiments/verify_math_v0_1.py) với pháp sư chuẩn (`Cp_gốc = 22.0`):

| Phép mẫu | Mana tổng | Hao hụt | Năng lượng hiệu dụng | Tổng tải `G` | Sức chứa `Cp` | Chỉ số `U` | Trạng thái | Niệm (s) | Tinh Chất (`Aether`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- | :---: | :---: |
| **1. Đạn Hỏa cơ bản (3 vòng)** | `40.0` | `0.0%` | `40.0` | `7.82` | `22.00` | **`0.355`** | **Ổn định** | `0.81s` | Không |
| **2. Lốc Xoáy Gom Địch & Nổ Chuỗi (5 vòng)** | `60.0` | `6.0%` | `56.4` | `19.44` | `22.00` | **`0.883`** | **Căng tải** | `1.57s` | Không |
| **3. Tia Nén Cực Áp 3 tầng (5 vòng)** | `80.0` | `5.0%` | `76.0` | `23.78` | `22.00` | **`1.081`** | **Quá tải** | `1.59s` | Không *(Mật độ `×3.25`)* |
| **4. Đạn Hỏa Gọi Vòng Con Chân Không (4+3 vòng)** | `70.0` | `0.0%` | `70.0` | `19.59` | `22.00` | **`0.891`** | **Căng tải** | `2.22s` | Không |
| **5A. Đại Ma Pháp Aether (7 vòng — 1 người niệm tay)** | `140.0` | `100.0%` | `0.0` | `62.94` | `26.84` | **`2.345`** | **Vỡ vòng** | `3.17s` | **Thất bại** |
| **5B. Đại Ma Pháp Aether (7 vòng — Tế Đàn + 3 Ổn Định)** | `140.0` | `29.8%` | `98.3` | `55.69` | `53.11` | **`1.049`** | **Quá tải** | `3.43s` | **CÓ** *(kèm rạn vòng)* |
| **5C. Đại Ma Pháp Aether (7 vòng — Tế Đàn + Đồng Niệm 2 người)** | `140.0` | `26.1%` | `103.5` | `56.49` | `70.86` | **`0.797`** | **Căng tải** | `3.35s` | **CÓ** *(an toàn)* |

### Phân rã nguồn gốc tải `G` của từng phép mẫu

| Mã phép | Khung vòng | Nguyên tử | Áp suất Mana | Đổi trục | Bơm phụ | Chồng Nén | Vòng Con | Tổng `G` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Phép 1** | `1.80` | `4.30` | `1.72` | `0.00` | `0.00` | `0.00` | `0.00` | **`7.82`** |
| **Phép 2** | `4.10` | `11.10` | `2.74` | `1.50` | `0.00` | `0.00` | `0.00` | **`19.44`** |
| **Phép 3** | `4.10` | `7.90` | `3.81` | `0.00` | `0.00` | `7.97` | `0.00` | **`23.78`** |
| **Phép 4** | `2.80` | `6.10` | `3.27` | `0.00` | `0.00` | `0.00` | `7.43` | **`19.59`** |
| **Phép 5A** | `8.00` | `21.70` | `7.25` | `10.00` | `8.02` | `7.97` | `0.00` | **`62.94`** |
| **Phép 5B** | `8.00` | `22.70` | `7.25` | `5.00` | `4.77` | `7.97` | `0.00` | **`55.69`** |
| **Phép 5C** | `8.00` | `23.50` | `7.25` | `5.00` | `4.77` | `7.97` | `0.00` | **`56.49`** |

---

## 4. Kết Luận Cân Bằng Cho `v0.1`
1. **Nhịp tiến triển rõ ràng:** Phép 3 vòng cơ bản nhẹ và nhanh (`U = 0.355`, `0.81s`), phép chiến thuật 5 vòng hoặc có Vòng Con nằm gọn trong vùng **Căng tải tối ưu** (`U = 0.88 – 0.89`), còn ép xung 3 tầng `Nén` đẩy rõ rệt sang **Quá tải** (`U = 1.081`) để đổi lấy mật độ sát thương `×3.25`.
2. **Không thể lạm dụng Đại Ma Pháp một mình:** Phép 7 vòng hội tụ đủ 4 nguyên tố kèm `Bơm Mana Phụ` xung khắc có tổng tải `G = 62.94`, khiến 1 pháp sư đơn lẻ niệm tay lập tức **Vỡ vòng (`U = 2.345`)**.
3. **Giá trị chiến lược của `Ổn Định`, `Tế Đàn` và `Đồng Niệm`:** Nhờ giảm 50% phạt xung khắc trục của Tế Đàn kết hợp `Ổn Định` (`U = 1.049`) hoặc `Đồng Niệm 2 người` (`U = 0.797`), đại ma pháp kích hoạt thành công **Tinh Chất (`Aether`)** với `98.3 – 103.5` năng lượng hiệu dụng xuyên toàn bộ kháng nguyên tố.
