# Sổ Tay Kiến Trúc & 6 Công Trình Tiêu Biểu — TrueMagic

> **Mục đích:** Bộ tài nguyên kiến trúc chuẩn vật lý TrueMagic dành cho tác giả viết truyện, họa sĩ concept và nhà phát triển game indie. Mỗi công trình đi kèm **Cấu trúc kỹ thuật**, **Không khí giác quan (ánh sáng – âm thanh – mùi)** và **Gợi ý thiết kế màn chơi / cơ chế game**.

---

## 1. Tháp Tinh Bàn Pháp Viện *(Trụ Sở Pháp Viện Chuẩn Hóa — Lõi Thành Astrolia)*

![Bản vẽ kỹ thuật Tháp Tinh Bàn Pháp Viện](./kien_truc/01_thap_tinh_ban_phap_vien.svg)

- **Kiến trúc & Vật liệu:** Khối tháp đá vôi trắng – đồng thau xếp thành **7 tầng mái xoay đồng tâm** lấy cảm hứng từ *Đĩa Tinh Bàn (Astrolabe)* và đài quan sát thiên văn cổ. Trung tâm tháp là khoảng thông tầng lớn để các vòng ma pháp trình diễn hoặc kiểm định không chạm tường.
- **Cơ chế TrueMagic tích hợp:**
  - Sân huấn luyện **Khóa Xả Mana Vỡ Lòng** ở tầng trệt có hệ thống **rãnh đồng xả năng lượng xuống nền đá sâu**, giúp học viên ($C_p = 16.0$) tập xả mana an toàn mà không gây phản chấn lan sang người bên cạnh.
  - Phòng lưu trữ tài liệu cấm (tài liệu về *Anti-Magic*, *Thực thể Cao chiều*) được lót toàn bộ bằng **Vật Liệu Cách Nhiễu**.
- **Không khí giác quan:** Ánh sáng trắng dịu lọc qua các ô kính hình học; tiếng kêu lạch cạch đều đặn của các vành đồng đo pha; mùi phấn đá, giấy in mới và không khí khô lạnh sạch sẽ (đối lập hoàn toàn với vùng rìa).
- **🎮 Gợi ý dùng trong Game Indie:**
  - *Narrative RPG / Visual Novel:* Khu học viện hướng dẫn cơ chế (tutorial hub) nơi người chơi thi **Khóa Xả Mana Vỡ Lòng**.
  - *Stealth / Heist:* Đột nhập tầng lưu trữ lót sáp cách nhiễu (không dùng được nút `Quét` bên trong).

---

## 2. Xưởng Lò Từ Trường *(Vành Đai Công Xưởng Cơ – Ma — Vùng Rìa Thành Astrolia)*

![Bản vẽ kỹ thuật Xưởng Lò Từ Trường](./kien_truc/02_xuong_lo_tu_truong.svg)

- **Kiến trúc & Vật liệu:** Nhà xưởng mái vòm khung sắt – gạch nung trần cao, cửa sổ hẹp bám muội than, nối trực tiếp ra nhánh sông Châu thổ để lấy nước làm mát.
- **Cơ chế TrueMagic tích hợp:**
  - **Lõi treo Mag-Lev trung tâm:** Các vành kim loại khổng lồ (5–7 vòng) lơ lửng hoàn toàn trong không khí, xoay tốc độ cao không ma sát.
  - **Buồng Bơm Mana Theo Ca:** Bao quanh lõi là **24–40 ghế sắt gắn cổng nạp Vòng 1** nối qua các **tụ đệm Đá Tụ Năng** — nơi công nhân $C_p$ thấp ($C_p < 16.0$) ngồi truyền mana thô đồng bộ suốt ca 6–8 tiếng.
  - **Bảng đồng hồ tải `U`:** Cột thủy ngân / kim đồng lớn treo trên cao báo chỉ số tải toàn xưởng; quá ngưỡng vàng là còi hơi hú báo động xả tải.
- **Không khí giác quan:** Tiếng ù trầm rền rĩ của trường từ tính (gây cảm giác tê nhẹ ở răng và tóc); ánh sáng xanh tím nhấp nháy từ lõi xoay pha lẫn ánh đèn Khắc Tĩnh vàng vọt; mùi dầu máy, mồ hôi, mùi khét nhẹ của không khí bị ion hóa và mùi *thuốc kích thích chợ đen*.
- **🎮 Gợi ý dùng trong Game Indie:**
  - *Management / Colony Sim (kiểu Frostpunk):* Cân bằng sản lượng lò Mag-Lev vs. tỷ lệ công nhân ngã quỵ vì **Bệnh Khô Hốc** và nguy cơ **đình công ca bơm mana**.
  - *Action / Roguelike:* Đấu trường có vùng nhiễu nền — phá tụ đệm Đá Tụ Năng để gây quá tải cục bộ lên boss.

---

## 3. Pháo Đài Đèo Núi & Hàng Cọc Tiếp Địa *(Trạm Biên Phòng — Viện Giám Sát & Hiến Binh)*

![Bản vẽ kỹ thuật Pháo Đài Đèo Núi và Hàng Cọc Tiếp Địa](./kien_truc/03_phao_dai_deo_nui.svg)

- **Kiến trúc & Vật liệu:** Thành lũy đá bazan đen xây găm thẳng vào vách hẹp của các đèo trên **Dãy Núi Trung Tâm** (ngăn hướng Thảo Nguyên Khô), tường dày lót **sáp khoáng cách nhiễu**.
- **Cơ chế TrueMagic tích hợp:**
  - **Hàng Cọc Tiếp Địa Hút Xả:** Các trụ kim loại cao vút gắn nút *Rút / Triệt Tiêu* dựng dọc đỉnh tường thành như rừng cột thu lôi — cưỡng bức hút dòng năng lượng cao chiều đang tụ trên vòng phép địch và xả thẳng xuống lòng núi.
  - **Trạm Soi Ngân Phiếu & Hàng Hóa:** Buồng kiểm tra hẹp có máy giám định sâu để phát hiện tiền giả ***"Phiếu Mù Pha"***, lựu đạn nhiễu pha lậu và bào tử nấm cấm.
- **Không khí giác quan:** Gió đèo rít mạnh khô khốc (ranh giới hiệu ứng bóng mưa); tiếng vo ve tĩnh điện trên đỉnh các cọc tiếp địa khi có mây dông; ánh đèn lồng sắt lạnh lẽo và mùi đá ướt, sắt gỉ.
- **🎮 Gợi ý dùng trong Game Indie:**
  - *Document-Inspection Sim (kiểu Papers, Please):* Vào vai sĩ quan Viện Giám Sát kiểm tra giấy thông hành, soi hàng lậu qua đèo và phát hiện ***"Phiếu Mù Pha"*** giả của giáo phái ngầm!
  - *Tower Defense / Tactics:* Bảo vệ các Cọc Tiếp Địa khỏi bị đặc công dùng đạn khói bào tử vô hiệu hóa.

---

## 4. Thánh Đường Nhịp Điệu *(Thánh Điện Đại Tinh Bàn — Giáp Ranh Trung Tâm & Dân Cư)*

![Bản vẽ kỹ thuật Thánh Đường Nhịp Điệu](./kien_truc/04_thanh_duong_nhip_dieu.svg)

- **Kiến trúc & Vật liệu:** Không xây kín như công trình Kỹ trị mà là một **quảng trường tròn đồng tâm lộ thiên** bằng đá vôi ấm, bao quanh bởi hàng cột vòng cung mở ra bốn hướng gió. Chính giữa là **Tế Đàn Cộng Đồng** đặt thấp ngang tầm mắt dân thường.
- **Cơ chế TrueMagic tích hợp:**
  - Các vòng đồng thau khảm chìm trên nền sân được tính toán để **cộng hưởng âm thanh và ánh sáng tự nhiên** trong các **lễ hội mùa màng – nhịp điệu** mà không cần đốt quá nhiều mana.
  - Có **chẩn xá từ thiện** nép bên hành lang Đông, nơi phe cải cách trong Thánh Điện hỗ trợ nghỉ dưỡng cơ bản cho công nhân $C_p$ thấp chớm *Bệnh Khô Hốc*.
- **Không khí giác quan:** Tiếng chuông đồng ngân theo nhịp chậm đều; ánh nắng xiên qua các vòm cột tạo bóng đồng tâm như đồng hồ mặt trời; mùi thảo mộc sấy, bánh mì nướng và sáp ong.
- **🎮 Gợi ý dùng trong Game Indie:**
  - *RPG Safe Hub:* Điểm hồi phục, nhận nhiệm vụ cải cách xã hội và nghe tin đồn đường phố từ tầng lớp lao động.

---

## 5. Nhà Sàn Chống Bào Tử & Trạm Than *(Đầm Lầy Than & Rừng Vi Nấm)*

![Bản vẽ kỹ thuật Nhà Sàn Chống Bào Tử và Trạm Than](./kien_truc/05_nha_san_chong_bao_tu.svg)

- **Kiến trúc & Vật liệu:** Nhà sàn dựng trên cọc gỗ lõi cứng ngâm nhựa sáp, cao hơn mặt nước đầm lầy 2–3 mét; mái lá/ngói dốc đứng để thoát mưa gió mùa xối xả quanh năm.
- **Cơ chế TrueMagic tích hợp:**
  - Cửa sổ căng **lưới vải tẩm sáp khoáng cách nhiễu & dầu thảo mộc** để chặn bào tử **Vi Nấm Rạn Mạch** bay vào làm hỏng đèn Khắc Tĩnh và gây hại phổi/mạch dẫn.
  - Sân phơi than có mái che và rãnh thoát nước, nối bằng cầu ván hẹp tới các thuyền đáy bằng chở than về xưởng Cơ – Ma.
- **Không khí giác quan:** Mưa rơi lộp độp không ngớt, sương mù đục ngầu tầm nhìn thấp; tiếng côn trùng đầm lầy và tiếng chèo khua nước; mùi bùn than, mùi nấm ẩm ngai ngái hòa với mùi nhựa sáp hăng.
- **🎮 Gợi ý dùng trong Game Indie:**
  - *Survival / Horror / Extraction:* Quản lý độ bền màng lọc bào tử trên áo/đèn; mọi phép thuật trong vùng này có nguy cơ *nhiễu pha* cao hơn, Lưu Tinh rã cực nhanh.

---

## 6. Phố Ổ Chuột Vùng Rìa & Kho Bến Bãi *(Đời Sống Tầng Lớp $C_p$ Thấp)*

![Bản vẽ kỹ thuật Phố Vùng Rìa và Kho Bến Bãi](./kien_truc/06_pho_vung_ria_ben_bai.svg)

- **Kiến trúc & Vật liệu:** Những dãy nhà ống 3–4 tầng ghép từ gỗ tái chế, gạch vỡ và tôn sắt cũ chen chúc dọc kênh đào dẫn ra **bến bãi thềm biển nông**. Dây phơi đồ và ống dẫn hơi nước chằng chịt trên đầu.
- **Cơ chế TrueMagic tích hợp:**
  - Hẻm treo dày **đèn Khắc Tĩnh rẻ tiền** (`2–5 Đồng Khắc`) hay nhấp nháy rồi nứt tắt giữa chừng vì ứng suất cắt.
  - Nằm xen kẽ là **căng-tin đổi *"Phiếu Xưởng"***, **tiệm thuốc chắp vá** bán *"Rượu Độc Giải Khát"*, và những tầng hầm bí mật nơi **Tôn giáo Đối lập** đặt bàn in ***"Phiếu Mù Pha"***.
  - Dù chật chội, mỗi cụm phố đều có **một khoảng sân chung** có bếp lửa/bàn dài — nơi hàng xóm chia nhau bữa ăn và chăm người bệnh đúng sắc thái *"chật vật có ánh sáng"*.
- **Không khí giác quan:** Tiếng còi tàu hơi nước ngoài bến bãi, tiếng rao chợ, tiếng cãi vã lẫn tiếng cười ấm từ sân chung; ánh đèn vàng chập chờn phản chiếu xuống mặt kênh; mùi cá muối, than củi, thuốc bắc đắng và hơi biển mặn.
- **🎮 Gợi ý dùng trong Game Indie:**
  - *Detective / Noir RPG (kiểu Disco Elysium / Citizen Sleeper):* Bản đồ thành phố sống động để điều tra đường dây tiền giả, chợ đen *"phụ tùng chiến trận"* và gây dựng phong trào nghiệp đoàn.

---

## Liên Kết Liên Quan
- [Quay về Tổng quan Thế giới](../00_Tong_quan_the_gioi.md)
- [Bản đồ Địa lý, Địa chất & Phân vùng Thế giới](./Ban_do_dia_ly_va_vung_mien.md)
- [Sổ Tay Tài Nguyên & Vật Phẩm](../Kinh%20t%E1%BA%BF/So_tay_Tai_nguyen_va_Vat_pham.md)
- [12 Mồi Cốt Truyện & Ý Tưởng Game](../03_Moi_cot_truyen_va_Y_tuong_Game.md)
- [Giấy phép Mở & Hướng dẫn Sáng tác](../02_Giay_phep_va_Huong_dan_sang_tac.md)
