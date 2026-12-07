# Handover — Teaser Video TrueMagic ("Tế Đàn Sống" / Asymmetric Sync)

**Cập nhật:** 2026-12-08  
**Trạng thái:** Tạm gác (chờ thêm kinh phí / credit miễn phí hằng ngày)

---

## 1. Tiến độ hiện tại
- **Tạo hình Thánh Nữ (đã xong):** [thanh_nu_concept.jpg](Dân%20cư/thanh_nu_concept.jpg)
- **Shot 1 (đã xong — Kling AI):** Thánh Nữ bước lên đầu thành trì, giơ tay niệm ma pháp, ánh lửa vàng cam bùng sau lưng (`5s`, `720p`, `16:9`).
- **Shot 2 (đã xong — Kling AI):** Cận mặt Thánh Nữ tập trung niệm chú quá tải `ΔG` (`5s`, `720p`, `16:9`).
- **Shot 3 → Shot 6:** Chưa tạo (thiếu credit).
- **Môi trường kỹ thuật đã cài sẵn trên máy:**
  - Python `google-genai 3.7.0` đã cài.
  - Biến môi trường `GEMINI_API_KEY` đã cấu hình (hiện tài khoản ở Free Tier nên model video `gemini-omni-flash-preview` trả `RESOURCE_EXHAUSTED`).
  - **Lưu ý bảo mật:** Nhớ xóa / rotate API key cũ đã gửi trong chat tại [aistudio.google.com/apikey](https://aistudio.google.com/apikey).

---

## 2. Kịch bản & Prompt sẵn sàng để làm tiếp (Shot 3 → Shot 6)

> **Phong cách chung (giữ đồng bộ với Shot 1–2):** `Painterly Arcane dark-fantasy 3D cinematic style, 16:9, 720p, twilight storm clouds, dramatic golden-amber rim lighting.`

### Shot 3 (7–12s) — Kéo máy ra xa lộ Con Rồng khổng lồ sau thành trì
- **Mục tiêu:** Để nền trời sau lưng Rồng thoáng để ghép vòng ma pháp 7 tầng (TrueMagic Astrolabe) bằng CapCut/AE.
```text
Epic rapid camera pull-back from the tiny priestess standing on the dark stone fortress battlement, revealing a colossal ancient obsidian-and-crimson dragon rising majestically behind the jagged castle towers against brooding twilight storm clouds. Blinding molten-gold energy radiates behind the dragon's massive arched back and spread wings, swirling sparks and ash filling the sky. Clean dark stormy sky behind the dragon's back, painterly Arcane dark-fantasy 3D cinematic style, awe-inspiring monumental scale, smooth continuous shot.
```

### Shot 4 (12–16s) — Khai hỏa Mưa Thiên Thạch
```text
Dramatic low-angle cinematic shot looking past the silhouette of the colossal ancient dragon as a blinding pillar of molten-gold fire erupts upward into the dark storm clouds and fractures into hundreds of blazing meteors streaking down across the twilight sky, glowing trails of fire and smoke illuminating the fortress spires below. Painterly Arcane dark-fantasy 3D cinematic style, intense atmospheric lighting, smooth continuous shot.
```

### Shot 5 (16–20s) — Đạo quân dưới chân thành hoảng loạn
```text
High-angle wide aerial cinematic shot of a massive medieval dark-fantasy armored army gathered on a muddy battlefield below towering fortress walls, soldiers breaking formation and scattering in terror as flaming meteors slam into the ground, sending up violent plumes of fire, glowing embers, and dark smoke. Painterly Arcane dark-fantasy 3D cinematic style, dramatic contrast between cold stormy night and fiery impacts, smooth continuous shot.
```

### Shot 6 (20–25s) — Góc nhìn người lính ngước lên thấy quả cầu lửa khổng lồ
```text
Cinematic shot of a terrified armored foot soldier kneeling in the mud, dropping his spear and tilting his helmeted head straight up toward the sky, smoothly transitioning to his point of view looking directly up as one colossal blazing meteor fireball fills the entire stormy sky, descending straight toward the camera with blinding orange-gold flames and trailing smoke. Painterly Arcane dark-fantasy 3D cinematic style, terrifying scale, dramatic lens glow.
```

---

## 3. Cách làm tiếp khi quay lại (0 đồng hoặc có kinh phí)
1. **Cách 0 đồng ngay bây giờ (dùng luôn Shot 1 + Shot 2):**
   - Ghép **Shot 1 + Shot 2** thành **Teaser 10–12 giây** trên **CapCut miễn phí**.
   - Cuối Shot 2 cắt đột ngột sang màn hình đen + tiếng rồng gầm + dòng chữ **"TRUEMAGIC — TẾ ĐÀN SỐNG (Coming Soon)"** để đăng TikTok / Facebook / YouTube Shorts kéo cộng đồng ủng hộ trước!
2. **Cách gom credit miễn phí:**
   - Tích credit miễn phí hằng ngày/tháng trên **Kling AI** (hoặc Hailuo / PixVerse / Luma free tier) rồi copy-paste lần lượt 4 prompt ở mục 2.
3. **Cách tự động bằng Gemini API (khi có Billing / Credit Google Cloud):**
   - Bật Billing tại `https://console.cloud.google.com/billing`, tạo API key mới, cập nhật `GEMINI_API_KEY` rồi mở lại chat nhờ Antigravity chạy hàng loạt Shot 3 → Shot 6.
