# Sổ quyết định sản phẩm và kỹ thuật

Mười mã ADR dưới đây được lập tại M0 theo [SPEC §14](../SPEC.md). Bản cập nhật ngày 06/12/2026 ghi quyết định trực tiếp của chủ dự án, bằng chứng triển khai và phần còn chờ ở từng mốc.

## Mốc đối chiếu

- Chủ dự án đã nghiệm thu M0 và proxy M1 phiên bản `0.2.1`. Proxy chứng minh đường truyền Blender → GLB → trình duyệt, tiếp xúc hai tay và va chạm ở cảnh hậu d6 ăn mã e5. [Hồ sơ M0](../validation/M0.md) · [Hồ sơ M1 và T-01–03](../validation/M1.md)
- M2 đã tích hợp điều khiển phát lại và bỏ qua `UX-02`, cùng góc máy giao đấu `CAM-02`. Hai mươi lượt thử đo hành vi điều khiển trên proxy. Âm thanh, vật lý mảnh vỡ, kiểm tra nguồn gốc tài nguyên sản xuất và nghiệm thu mỹ thuật M2 còn chờ. [Bàn giao UX-02](../validation/M2-UX-02.md) · [Bàn giao CAM-02](../validation/M2-CAM-02.md)
- Chủ dự án đã duyệt hiệu ứng bụi `FX-01` trên proxy. Thay đổi vào `main` qua commit merge `4ec77df`. [PR #5](https://github.com/tuannk2722/Wizard-s-Chess/pull/5)
- Ngày 17/12/2026, chủ dự án chốt cỡ ô bàn cờ **`60 mm` (`0,06 m`)** và duyệt mẫu quân **Mã rút gọn thân ngựa xuống `55,00 mm`** (giữ nguyên vùng yên, bàn đạp, kỵ sĩ và vũ khí) để Mã đứng thẳng vừa trong ô `60 mm` không cần đặt chéo. Số liệu đã đồng bộ vào [hồ sơ M3B R12](../validation/M3B-R12.md) và [hồ sơ R12-board](../validation/M3B-R12-board.md).

<a id="adr-001"></a>

## ADR-001 · Nền tảng và công nghệ web

Chủ dự án chọn **web trên máy tính, Vite, Three.js, React, React Three Fiber (R3F) và TypeScript** cho sản phẩm sau lab.

**Hiện trạng.** Lab dùng JavaScript, Three.js và Vite. Blender CLI tạo GLB, script xác thực tệp rồi sao chép model và manifest vào thư mục phục vụ trình duyệt. React, R3F và TypeScript còn chờ tích hợp. Các thư viện luật cờ, vật lý và âm thanh ở SPEC §5 có phạm vi quyết định riêng. [Phụ thuộc và lệnh build](../../web-preview/package.json) · [Script xác thực và sao chép](../../web-preview/scripts/promote.mjs) · [Mã tải lab](../../web-preview/src/lab.js)

<a id="adr-002"></a>

## ADR-002 · Hướng mỹ thuật của hậu và mã

Chủ dự án chốt hướng mỹ thuật cho hậu và mã ở M2. Cả hai là tượng để bàn nguyên tác lấy cảm hứng từ bộ cờ Lewis, với bề mặt gợi chất ngà hoặc đá cũ. Nghiệm thu mẫu sản xuất sẽ xét riêng ngoại hình, vật liệu và chuyển động. Proxy M1 là mốc đối chiếu cho động tác hậu dùng ngai theo ADR-010.

**Tại cổng M2.** Chủ dự án xem mẫu thực từ nhiều góc, ở tốc độ thường và chậm. SPEC §12.2 đề xuất từng tiêu chí mỹ thuật đạt ít nhất 4/5. Chủ dự án sẽ quyết định ngưỡng điểm sau khi xem mẫu sản xuất M2. Hồ sơ M1 có phép đo chân trụ, hai tay, điểm chạm và tâm ô trên proxy. [Bảng ảnh tiếp xúc của proxy](../../validation/m1/contacts.jpg) · [Kết quả đo](../validation/M1.md)

**Cập nhật cho lab nội bộ ngày 06/12/2026.** Chủ dự án yêu cầu dùng chính scan hậu trong bộ tham chiếu và GLB mã đã cung cấp, giữ màu ngà nâu gốc của hậu trong lab, kế thừa chuyển động M1 và so với đoạn phim 0:55–1:00. Mã là quân bị ăn trong cảnh này. Hai GLB do The British Museum cung cấp với giấy phép CC BY-NC-SA 4.0. Giữ bản đối chứng nguyên vẹn và ghi rõ thay đổi trên bản dùng cho hoạt ảnh. Quyết định phát hành theo ADR-003 còn mở. [Điều khoản CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

<a id="adr-003"></a>

## ADR-003 · Tên sản phẩm, phát hành và quyền sử dụng

Chủ dự án xác nhận dùng `Wizard Chess Lab` làm tên nội bộ và để mở việc phát hành, thương mại hóa. Tên công khai, mục đích phát hành hoặc thương mại và quyền sử dụng tài nguyên khi phân phối cần được xác định trước khi phát hành. Hồ sơ nguồn gốc, giấy phép và yêu cầu ghi công của từng tài nguyên thuộc SPEC §6.6 và §15. [Giao diện lab](../../web-preview/lab.html) · [Yêu cầu về phát hành](../SPEC.md)

<a id="adr-004"></a>

## ADR-004 · Nhà cung cấp AI và chi phí

**Đã kiểm chứng.** Hình học, chuyển động và vật liệu của proxy do script Blender cục bộ tạo. Meshy là nhà cung cấp được đề xuất tại M0. Manifest ghi `credits: 0`. Báo cáo M0 và M1 ghi nhận chi phí nhà cung cấp bằng 0. [Script dựng proxy](../../blender/scripts/m1_proxy.py) · [Manifest đã xuất](../../assets/lab/m1/manifest.json) · [Kiểm toán M0](../validation/M0.md)

**Quyết định của chủ dự án cho sản xuất.** Codex được chọn Blender, Meshy qua MCP hoặc công cụ khác theo chất lượng đầu ra trong phạm vi công việc được giao. Chủ dự án cho phép dùng credit và thử lại theo nhu cầu, không đặt trần và không cần xin duyệt từng lượt, kể cả kiểm tra tương thích. Ghi nguồn gốc, quyền sử dụng, tác vụ, bản xuất và chi phí thực tế có thể xác định vào hồ sơ sản xuất. Việc nghiệm thu tài nguyên và mở milestone vẫn thuộc chủ dự án. [Quy trình tài nguyên trong SPEC §6](../SPEC.md)

**Kiểm tra kết nối ngày 05/12/2026.** Meshy trả lời truy vấn chỉ đọc `get_balance`. Blender MCP có mặt trong phiên, nhưng `get_addon_status` báo chưa kết nối được `localhost:9876`. Blender CLI 4.5.9 đã có bằng chứng xuất GLB tại M1. Lần rà soát ADR chỉ kiểm tra kết nối, chưa thử tạo model hoặc rig qua MCP.

<a id="adr-005"></a>

## ADR-005 · Cách di chuyển của từng quân

Chủ dự án giữ mở phong cách của các quân còn lại và sẽ duyệt từng quân khi sẵn sàng. M2 có thể tiếp tục với cảnh hậu ăn mã đã duyệt. Các dáng đi ở SPEC §2.3 và §7.5 là ý tưởng để dựng mẫu. Khi chốt một động tác, cập nhật đúng dòng của quân đó với phạm vi nước đi, phiên bản mẫu, ngày duyệt và liên kết bằng chứng. [Bảng đặc trưng từng quân và nguyên tắc chuyển động](../SPEC.md)

| Quân | Phạm vi đã duyệt | Phần còn mở |
| --- | --- | --- |
| Hậu | Cảnh `d6e5` trên proxy 0.2.1. Hậu tiến khi còn ngồi, đứng lên lấy ngai, đánh, đặt ngai và ngồi lại tại e5. [Nghiệm thu M1](../validation/M1.md) | Nước đi thường và các tình huống ăn quân khác. |
| Mã | Vai trò quân bị ăn trong cùng cảnh M1. [Phản ứng sau va chạm](../validation/M1.md) | Dáng chạy, nhảy, tiếp đất và đòn đánh khi mã chủ động. |
| Vua | Chờ mẫu. | Dáng đi và đòn ăn quân. |
| Tượng | Chờ mẫu. | Dáng đi và đòn ăn quân. |
| Xe | Chờ mẫu. | Dáng đi và đòn ăn quân. |
| Tốt | Chờ mẫu. | Dáng đi và đòn ăn quân. |

Luật xác định ô xuất phát, ô đích và quân bị ăn. Phần trình diễn chọn chuyển động trong các ràng buộc đó. Mỗi lần duyệt kiểu di chuyển có thể ghi ngay tại bảng này. Thay đổi ảnh hưởng đến luật, hợp đồng dùng chung hoặc tiêu chí nghiệm thu vẫn theo quy trình ADR của dự án. [SPEC §3.1, §5.3 và §7.5](../SPEC.md)

<a id="adr-006"></a>

## ADR-006 · Chính sách hòa của MVP

Chủ dự án chọn chính sách hòa tự động theo SPEC §3.1 cho MVP M3. Ván kết thúc khi thế cờ xuất hiện lần thứ ba hoặc khi mỗi bên đã đi 50 nước liên tiếp mà không có quân tốt nào di chuyển và không có quân nào bị ăn. Người chơi không cần yêu cầu hòa. SPEC cũng yêu cầu xử lý pat và thiếu vật chất theo bộ máy luật cờ. Lab M1 chỉ trình diễn fixture `d6e5`. Kiểm chứng luật, lịch sử lặp thế và ưu tiên chiếu hết thuộc `GAME-04` và `T-11` ở M3. [Quy định luật và bài thử](../SPEC.md) · [Phạm vi fixture M1](../validation/M1.md)

<a id="adr-007"></a>

## ADR-007 · Thiết bị, trình duyệt và ngôn ngữ

**Đã đo.** Máy Windows 11 với Core i7-1255U, Intel UHD và màn hình 1920×1080 đã chạy Chrome. Bài smoke M0 dùng khung nhìn 960×720. Hồ sơ M0 chỉ ghi phiên bản Edge. CI chạy smoke Chrome trên Ubuntu. Giao diện lab hiện dùng tiếng Việt. [Môi trường M0](../validation/M0.md) · [Cấu hình CI](../../.github/workflows/foundation.yml) · [Giao diện lab](../../web-preview/lab.html)

**Chủ dự án chọn Windows và Chrome trên máy tính cho bản đầu, với giao diện tiếng Việt.** Cấu hình phần cứng tối thiểu và độ phân giải hỗ trợ sẽ được chốt sau khi đo. Tiếng Anh và các trình duyệt khác còn mở. Quy tắc dùng tiếng Việt cho tài liệu hệ thống áp dụng độc lập với ngôn ngữ giao diện. [Quy ước tài liệu](../../AGENTS.md)

<a id="adr-008"></a>

## ADR-008 · Ngân sách tải và mức chi tiết

SPEC §10 đề xuất dùng chung hình học, texture và clip khi phù hợp, đồng thời giữ bộ xương và trạng thái phát hoạt ảnh riêng cho từng quân. Các mức số tam giác, kích thước texture và FPS trong SPEC là mục tiêu khởi điểm. M1 đã đo chuyển động của một cặp proxy. Bài `T-16` dành cho hiệu năng toàn bàn ở M3. [Phạm vi phép đo M1](../validation/M1.md) · [Ngân sách và bài thử hiệu năng](../SPEC.md)

**Chủ dự án chốt cách xác lập ngân sách.** Đo dung lượng tải, bộ nhớ và hiệu năng của cặp hậu–mã trên mẫu M2, sau đó đo toàn bàn 32 quân ở M3 rồi mới chốt ngân sách tải, bộ nhớ và ngưỡng chuyển LOD. Ghi cấu hình máy, trình duyệt, độ phân giải và chế độ chất lượng cùng số đo để so sánh. Ngưỡng phần cứng của bản đầu còn chờ theo ADR-007.

<a id="adr-009"></a>

## ADR-009 · Bối cảnh và các chế độ mở rộng

**Chủ dự án sẽ quyết định bối cảnh sau khi xem bản phác thảo căn phòng, và quyết định riêng từng chế độ sau khi xem bản mô tả mục tiêu, phạm vi và cách chơi của chế độ đó.** Cảnh phim tham chiếu diễn ra tại bàn trong Đại Sảnh Đường. Phòng sinh hoạt chung trung cổ nguyên tác là hướng mỹ thuật từng được đề xuất cho M4. SPEC phân kỳ môi trường ở `VIS-05` và các chế độ chơi trực tuyến, điều khiển bằng giọng nói, phát lại toàn ván ở `GAME-10/11` cho M5. Nút phát lại trên lab hiện chỉ phát lại cảnh hậu ăn mã. [Phạm vi sản phẩm](../SPEC.md) · [Điều khiển đã tích hợp](../validation/M2-UX-02.md)

<a id="adr-010"></a>

## ADR-010 · Tham chiếu và chuyển động hậu dùng ngai

Chủ dự án yêu cầu M2 kế thừa hai tay nắm mép trên tựa lưng và cú quét theo chiều kim đồng hồ khi nhìn từ trên xuống của proxy `0.2.1`. Có thể tinh chỉnh nhịp trên mẫu sản xuất. Với clip proxy dài 4 giây ở 30 FPS, marker `Impact` nằm tại khung 70. Khi chỉnh nhịp, xuất lại marker theo clip và kiểm tra va chạm theo SPEC §4.3, §7.6. [Manifest của proxy](../../assets/lab/m1/manifest.json) · [Ảnh đường quét nhìn từ trên](../../validation/m1/sweep.jpg)

Chủ dự án đã cung cấp đoạn 0:55–1:00 của clip chính thức. Hồ sơ M1 ghi chi tiết hậu tiến tới, đổi hướng, quét ngai và mã nghiêng. Góc máy và chuyển cảnh che một phần bàn tay. Quỹ đạo 3D chính xác và thế cờ toàn bàn trong phim còn chưa xác định. Việc đặt lại ngai và ngồi ở e5 là lựa chọn của dự án. [Đối chiếu theo mốc thời gian và liên kết nguồn](../validation/M1.md)

**Cập nhật cho bản lab M2 sau phản hồi PR #7.** Chủ dự án yêu cầu dựng chuyển động mới với trượt khi ngồi (0–0,8 s), đứng và nắm (0,8–1,5 s), nhấc ngai lấy đà (1,5–2,1 s), quét trong 7–9 khung và ghìm lại đến 3,2 s. Chọn kết thúc bằng tư thế đứng giữ ngai để giữ hình dáng cảnh tham chiếu. Impact tính theo khung tiếp xúc mới. Mã dùng 15–25 mảnh Voronoi và Rapier theo SPEC §8. [Hồ sơ kiểm thử M2](../validation/M2-Lewis.md)
