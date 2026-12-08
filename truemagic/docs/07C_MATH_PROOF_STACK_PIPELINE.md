# Phụ Lục Toán Học — Chứng Minh Vì Sao Bọc Vòng Xả Ở Tầng Giữa Tháp Vòng Gây Lãng Phí Năng Lượng Cực Lớn

> **Dành cho người muốn đào sâu hệ thống toán học TrueMagic.**  
> **Tài liệu chính:** [07B_EARLY_MAGE_TOWER_CANON.md](./07B_EARLY_MAGE_TOWER_CANON.md) · [07_V02_STACK_SYNC_ALCHEMY.md](./07_V02_STACK_SYNC_ALCHEMY.md)

---

## 1. Thiết Lập Bài Toán So Sánh

Xét một tầng trung gian (Tầng $k$, với $2 \le k \le N-1$) trong Tháp 5 Tầng chạy trên Tế Đàn Chuẩn (`Cp ≈ 94.5`, ngưỡng an toàn bắt buộc để không sập tháp là $U_k \le 1.0$, tức $G_k \le 94.5$).

So sánh hai cấu trúc tầng giữa:
- **Phương án A (Mạch Hở Chuẩn — 4 vành):** `BottomPort` (V1) → `Stabilize` (V2) → `src_boost` (V3) → `TopPort` (V4). Không có lớp vỏ xả ngoài.
- **Phương án B (Bọc Vòng Xả An Toàn — 6 vành):** Phải thêm nhánh tách van xả áp `Fork` (tách 15% năng lượng) → `Shell` (V5) → `Discharge / Absorb` (V6) song song với `TopPort`.

---

## 2. Tổn Thất Kép Theo 2 Định Luật TrueMagic

### A. Định luật 1 — Hao Hụt Năng Lượng Trực Tiếp (Lũy Tiến Qua Các Tầng)
Nếu mỗi tầng giữa tách tối thiểu $15\%$ năng lượng để nuôi lớp vỏ xả an toàn (`Fork 85/15`), qua **3 tầng giữa** (Tầng 2, 3, 4 của Tháp 5 Tầng), tỷ lệ năng lượng còn lại tới được Tầng Đỉnh chỉ là:

$$\eta_{\text{van xả}} = (0.85)^3 = 0.6141 \quad (\text{mất ngay } \mathbf{38.6\%} \text{ tổng năng lượng trước cả hao hụt chuyển tầng!})$$

Khi cộng thêm hao hụt chuyển tầng `2%/bậc` và chi phí nuôi 4 Vòng Đệm Nâng–Xoay (`360 Mana`), tổng hiệu suất thực của tháp tụt từ **`67.6%`** xuống dưới **`39%`**.

### B. Định luật 2 — "Ăn Mòn" Trần Sức Chứa `Cp` Và Chặn Trần Mana
So sánh tải kết cấu cố định (chưa tính áp suất Mana) giữa hai phương án trên cùng một tầng giữa:

| Thành phần tải `G` | Phương án A (4 vành, không xả) | Phương án B (6 vành, bọc vỏ xả) | Chênh lệch (`ΔG`) |
| :--- | :---: | :---: | :---: |
| Tải khung vành (`g_rings`) | `2.80 G` (V1–V4) | `5.80 G` (V1–V6) | **`+3.00 G`** |
| Tải nguyên tử thêm (`Fork + Shell + Discharge`) | `0.00 G` | `5.00 G` | **`+5.00 G`** |
| **Tổng tải khung + nguyên tử bị đội lên** | — | — | **`+8.00 G / tầng`** |

Do tải áp suất Mana tăng theo hàm $G_{\text{mana}} = (M_{\text{total}} / 25)^{1.15}$, việc mất đi **`8.00 G`** dung lượng chịu tải ở mỗi tầng giữa làm giảm trực tiếp lượng Mana tối đa tầng đó có thể truyền qua trước khi chạm ngưỡng sập tháp $U = 1.0$:
- Tầng giữa bị **giảm `~110 – 130 Mana` lưu lượng tối đa** trên mỗi tầng.
- Khi kết hợp cả **(A) mất `38.6%` năng lượng** lẫn **(B) giảm trần Mana truyền qua**, tổng uy lực tại Tầng Đỉnh sụt giảm **`45% – 55%`**!

---

## 3. Kết Luận Chứng Minh
1. **Về mặt toán học:** Bọc vòng xả ở tầng giữa vi phạm nguyên tắc tối ưu cả hai Định luật TrueMagic (vừa thất thoát năng lượng lũy tiến, vừa ăn mòn trần `Cp`).
2. **Về mặt trình biên dịch (`v0.2`):** Bộ biên dịch khóa cứng lỗi `STACK_PREMATURE_DISCHARGE` cho Tầng `1 .. N-1` và bắt buộc `STACK_TOP_MISSING_TERMINAL` cho Tầng Đỉnh `N`.
3. **Về mặt thế giới quan:** Chính sự đánh đổi khắc nghiệt này tạo ra hai nhánh kỹ thuật tách biệt — **Tháp Quân Sự Sơ Khai** (bỏ vỏ xả để tối đa hóa sát thương → phải chiếu vòng lên không trung đầu địch) vs **Tháp Dân Sinh Kỷ Nguyên Sau** (chấp nhận hy sinh hiệu suất để đổi lấy an toàn khi đã có Mag-Lev).
