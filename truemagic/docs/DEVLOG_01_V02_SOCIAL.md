# Devlog #1 — Bài Cập Nhật MXH cho `TrueMagic v0.2`

> **Chủ đề:** Ra mắt **Tháp Vòng Xếp Chồng 3D (`Vertical Stack`)**, **Đồng Niệm Lệch "Tế Đàn Sống" (`Asymmetric Sync` với Cổ Long)** & **Phần Cứng Giả Kim (`Alchemy Hardware`)**.  
> **Gợi ý quay clip 8 giây (dễ hút like/repost nhất):**
> 1. Mở [truemagic_studio.html](../web/truemagic_studio.html).
> 2. **Cảnh 1 (3 giây):** Bấm Preset **9. Tháp Hỏa Ngục** → quay cảnh Tháp 2 tầng xoay 3D với tia plasma bắn dọc từ `TopPort` tầng 1 lên `BottomPort` tầng 2.
> 3. **Cảnh 2 (5 giây):** Bấm Preset **7. Đồng Niệm Cổ Long** → kéo thanh trượt **Lệch nhịp Δt** từ `0.10s` lên `0.70s` để vòng phép bùng tia sét đỏ cảnh báo **CHÁY THẦN KINH** theo thời gian thực!

---

## 1. Bản Tiếng Anh — X (Twitter) / Bluesky (Ngắn gọn, đánh vào cơ chế lạ)

```text
What if casting a high-tier spell with a dragon worked like multi-threaded async code? 🐉⚡

Just shipped TrueMagic v0.2 in the live browser studio:
• 3D Vertical Spell Stacks (TopPort → BottomPort energy transfer with axis-conflict rules)
• Living Altar (Asymmetric Sync): the Dragon carries the 7-ring base load, the human caster only carries the custom ΔG branch — desync past 0.25s and you trigger Neural Backlash
• Alchemy Hardware: engrave rings onto blades/rings with real ring caps & durability decay

Try it free in browser (open-source MIT / CC BY 4.0):
https://phatbh4.github.io/TrueMagic-language/

#worldbuilding #magicbuilding #gamedev #indiedev #buildinpublic
```

---

## 2. Bản Tiếng Anh — itch.io Devlog #1 (Để đẩy game lên trang mới cập nhật)

**Title:** `Devlog #1 — TrueMagic v0.2: 3D Vertical Spell Stacks, Living Altar (Dragon Sync) & Alchemy Hardware`

```markdown
We just shipped **TrueMagic v0.2** across both the Python simulator and the interactive browser Studio!

### What's New in v0.2
1. **3D Vertical Spell Stacks (`TopPort` → `BottomPort`):**
   - Stack multiple complete spell circles vertically so the remaining energy & elemental color of Floor 1 feeds directly into Floor 2's core.
   - Strict compilation rules: lower floor must stay stable (`U ≤ 1.0`), opposite-axis vertical jumps (`d = 2`) shatter the tower unless stabilized by an Altar or Mag-Lev Engine.
   - Includes a new **3D Stacked Astrolabe View** in the browser studio (try **Preset 9**).

2. **Asymmetric Sync — "Living Altar" (Human + Ancient Dragon):**
   - Instead of breaking the hard 7-ring ceiling, the Dragon sustains the heavy 7-ring structural frame (`G_dragon`) while the human priest only bears the incremental load (`ΔG_caster`) of custom sub-circles and outer-ring branches.
   - Drag the new **Sync Desync (`Δt`) slider** past `0.25s` to watch **Neural Backlash** crackle across the circle in real time (try **Preset 7**).

3. **Alchemy Hardware Limits & Durability:**
   - Added **Alchemy Ring** (max 2 rings, 12 Cp), **Alchemy Blade** (max 4 rings, 26 Cp), and **Mag-Lev Alchemy Engine** (7 rings, 65 Cp).
   - Engraving a 4-ring spell onto a 2-ring ring now triggers a compile-time hardware error (`HOST_RING_LIMIT_EXCEEDED`), and overloading accelerates durability wear.

### Next Up
- Full **English / Vietnamese toggle** inside the interactive Spell Studio (`truemagic_studio.html`) so international visitors get 100% EN UI end-to-end.

Try it live: https://phatbh4.github.io/TrueMagic-language/
```

---

## 3. Bản Tiếng Việt — Facebook / Threads / Cộng đồng Worldbuilding & Gamedev VN

```text
Cập nhật TrueMagic v0.2 — Khi phép thuật chạy như hệ thống phần cứng & đa luồng! ⚡🐉

Vừa nâng cấp xong cả lõi Python Simulator lẫn Phòng thí nghiệm Web cho TrueMagic v0.2:
1. Tháp Vòng Xếp Chồng 3D (TopPort → BottomPort): Chồng nhiều vòng phép theo trục đứng, truyền năng lượng từ tầng dưới lên tầng trên có kiểm lỗi xung đột hệ & sập tháp.
2. Tế Đàn Sống (Đồng Niệm Lệch Người – Rồng): Rồng gánh toàn bộ khung 7 vòng chính, pháp sư chỉ gánh phần tải tùy biến ΔG — nhưng kéo lệch nhịp quá 0.25 giây là nổ cảnh báo Cháy Thần Kinh ngay trên vòng phép!
3. Phần Cứng Giả Kim: Nhẫn (tối đa 2 vòng), Kiếm (4 vòng), Máy Từ Trường (7 vòng) có giới hạn số vòng và độ bền suy hao theo tải U.

Chơi thử trực tiếp trên trình duyệt (miễn phí, mã nguồn mở):
https://phatbh4.github.io/TrueMagic-language/

(Kèm clip 8 giây quay Preset 9 Tháp 3D + kéo thanh Lệch nhịp Preset 7 Cổ Long)
```
