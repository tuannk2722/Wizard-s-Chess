# WIZARD CHESS — Product & Technical Specification

> **Phiên bản 0.1.1** · Cập nhật quyết định ngày 06/12/2026 (UTC+7).
>
> Tên nội bộ **Wizard Chess Lab**. Chủ dự án chịu trách nhiệm phê duyệt.
>
> Tài liệu dành cho chủ dự án, Codex, người phát triển game và sản xuất tài nguyên. Phạm vi đã duyệt của từng quyết định được ghi trong [sổ ADR](decisions/baseline.md).
> Ngôn ngữ tài liệu là tiếng Việt. Định danh và hợp đồng kỹ thuật dùng tiếng Anh.

## 0. Cách sử dụng tài liệu

SPEC quy định phạm vi, hành vi sản phẩm và tiêu chí nghiệm thu. `AGENTS.md` hướng dẫn thực hiện. Chủ dự án phê duyệt và ghi vào ADR khi thay đổi phạm vi, chính sách chi phí, công nghệ lõi, giấy phép hoặc tiêu chí nghiệm thu. Tra quyết định đang áp dụng và bằng chứng tại [sổ ADR](decisions/baseline.md).

### 0.1. Quy ước

- **MUST (P0):** bắt buộc ở milestone được chỉ định.
- **SHOULD (P1):** mục tiêu ưu tiên, có thể thay đổi khi có bằng chứng kỹ thuật và phê duyệt.
- **MAY (P2):** mở rộng, không chặn MVP.
- **Proposed:** lựa chọn mặc định được đề xuất từ cuộc trò chuyện, chưa có xác nhận trực tiếp của chủ dự án.
- **Reference fact:** nội dung có nguồn tham chiếu xác nhận; không đồng nghĩa đã có dữ liệu sản xuất gốc.
- **TBD:** chưa quyết định; không được tự biến thành requirement bắt buộc.

Các chỉ số về FPS, thời gian animation, kích thước, số polygon, sai số tiếp xúc, ngân sách tài nguyên là **engineering targets** khởi điểm để đo và hiệu chỉnh. Chúng không phải thông số của phim hoặc benchmark đã đạt được.

### 0.2. Traceability từ cuộc trò chuyện

| ID | Ý định / đề xuất đã xuất hiện | Cách xử lý trong spec |
|---|---|---|
| SRC-01 | Chơi cờ vua nhưng quân cờ giống phân cảnh cờ phù thủy Harry Potter | VIS, GAME, ANIM; yêu cầu cốt lõi |
| SRC-02 | Tập trung đặc biệt vào hình ảnh và chuyển động của bộ cờ nhỏ | VIS, ANIM, COMBAT; không dùng thiết kế bộ cờ khổng lồ cuối phim |
| SRC-03 | Chuyển động tự nhiên, có tương tác vật thể, phá hủy | ANIM, PHYS, QA; nguyên tắc chất lượng |
| SRC-04 | Phát triển xoay quanh AI | PIPE, OPS; yêu cầu trực tiếp |
| SRC-05 | Codex, Meshy, Blender, React Three Fiber | Nền tảng web theo [ADR-001](decisions/baseline.md#adr-001). Quyền chọn công cụ sản xuất theo [ADR-004](decisions/baseline.md#adr-004). |
| SRC-06 | Tái tạo hậu đỏ đánh mã trắng bằng ngai | M1/M2 vertical slice; đề xuất ưu tiên |
| SRC-07 | Gryffindor Common Room, ánh sáng ấm | Environment đề xuất, phân biệt với vị trí cảnh tham chiếu |
| SRC-08 | Stockfish, voice, online, replay | Phân kỳ M4 trở đi; không tự động mở rộng scope |
| SRC-09 | Dựng proxy trước khi dùng asset AI tốn phí | Gate M1; kiểm chứng feasibility trước |
| SRC-10 | Kiểm tra trực quan, không chỉ dựa trên task success | QA; artifact và evidence bắt buộc |

## 1. Product vision

### 1.1. Mô tả sản phẩm

Một game cờ vua 3D tương tác, trong đó mỗi quân là một tượng cổ thu nhỏ được phù phép để có sự sống. Người chơi ra lệnh bằng giao diện, quân cờ thực hiện nước đi hợp lệ theo luật cờ vua, tự di chuyển, tương tác với vũ khí hoặc vật thể đi kèm, và phá vỡ quân đối phương khi ăn quân. Kết quả ván đấu phụ thuộc hoàn toàn vào luật cờ vua, không phụ thuộc kết quả mô phỏng vật lý.

Trải nghiệm phải giữ hai giá trị đồng thời: **chơi cờ rõ ràng, chính xác** và **cảm giác điện ảnh của vật thể có sự sống**. Không hy sinh khả năng đọc thế cờ để đổi lấy cinematic; không dùng chuyển động trượt đơn giản làm chất lượng cuối cho mọi quân.

### 1.2. Design pillars

1. **Living sculpture:** quân cờ trông như đồ vật cổ thực sự, không phải người thật thu nhỏ hay nhân vật hoạt hình.
2. **Physical credibility:** trọng tâm, điểm tiếp xúc, quán tính, ma sát, nhịp lấy đà và hồi phục thuyết phục; tượng cứng không biến dạng kiểu cao su.
3. **Chess first:** nước đi, lượt, thắng/thua/hòa và vị trí chính xác luôn do chess engine xác định.
4. **Real-time interaction:** model, skeleton, props, camera và VFX tồn tại trong không gian 3D thực; video chỉ dùng làm reference/preview.
5. **AI-first production:** AI tạo và hỗ trợ chỉnh sửa asset, motion, code, tests; có pipeline tái tạo, review và quyền kiểm soát chi phí.

### 1.3. Người dùng và nền tảng

- Đối tượng đề xuất là người chơi cờ phổ thông yêu thích thế giới kỳ ảo và trải nghiệm điện ảnh theo luật cờ chuẩn.
- Bản đầu chạy trên web máy tính, ưu tiên Windows và Chrome với chuột và bàn phím. Ngưỡng phần cứng và độ phân giải chờ đo. Mobile, touch và native app nằm ngoài MVP. [ADR-007](decisions/baseline.md#adr-007)
- MVP ngoại tuyến cho hai người chơi chung thiết bị. Đối thủ máy thuộc giai đoạn sau. Lát cắt M2 và MVP ngoại tuyến không yêu cầu tài khoản, máy chủ hay thanh toán. Chơi trực tuyến chờ brief riêng theo ADR-009.
- Giao diện bản đầu dùng tiếng Việt. Tiếng Anh và các ngôn ngữ khác còn mở. [ADR-007](decisions/baseline.md#adr-007)

### 1.4. Phạm vi theo release

| Phạm vi | Bao gồm | Không bao gồm |
|---|---|---|
| Lab M0–M1 | Environment audit, proxy hậu/ngai/mã, rig và contact, GLB playback | Game hoàn chỉnh, paid generation mặc định |
| Vertical slice M2 | Hậu/mã chất lượng mục tiêu, capture 3D, mảnh vỡ, camera, sound, reset/skip | 32 quân, môi trường hoàn chỉnh, Stockfish, online |
| Gameplay MVP M3 | 6 loại quân/2 phe, luật đầy đủ theo policy, hot-seat, mọi nước đi hợp lệ có presentation, restart, speed/skip, history | Account, ranked, cloud sync, multiplayer network |
| Polish / release candidate M4 | Môi trường, hoàn thiện mỹ thuật, đối thủ máy, lưu cục bộ, cài đặt và tối ưu theo phạm vi được duyệt. Chủ dự án xem bản phác thảo phòng trước khi quyết định bối cảnh. | Hệ thống live service, kiếm tiền, VR |
| Extensions M5 | Voice, replay cinematic, online, accessibility/mobile mở rộng | Chỉ thực hiện sau quyết định riêng |

## 2. Reference & art direction

### 2.1. Reference đã xác nhận và giới hạn

- Phim tham chiếu: *Harry Potter and the Philosopher's Stone* (2001). Clip chính thức *Christmas Preparations at Hogwarts* cho thấy Harry và Ron chơi cờ trước kỳ nghỉ [R01]. Phân cảnh bộ cờ nhỏ được xác định là tại bàn Gryffindor trong Great Hall; bối cảnh common room là lựa chọn sáng tạo của dự án. (https://www.youtube.com/watch?v=nwujZ8M_tDo)
- The Met xác nhận bộ cờ Lewis Chessmen được dùng trong phim; hành động đặc trưng là hậu rời ngai, nắm ngai và đánh vào mã [R02]. Thiết kế bộ cờ khổng lồ cuối phim không phải reference chính.
- Lewis Chessmen là hiện vật điêu khắc trung cổ, có nhiều biến thể [R03]. Dùng hình dáng lịch sử làm nguồn thiết kế; không giả định có một bộ hình học duy nhất.
- Chủ dự án đã cung cấp clip chính thức ở 0:55–1:00. Góc quay và phần bàn tay bị che giới hạn việc xác định quỹ đạo 3D, kích thước đạo cụ và nhịp chính xác của phim. Mẫu M2 dùng clip Blender dài 3,2 giây do dự án dựng theo nhịp tham chiếu. Hậu nắm tựa lưng bằng hai tay, quét theo chiều kim đồng hồ và giữ ngai sau cú đánh. [ADR-010](decisions/baseline.md#adr-010) · [Đối chiếu M1](validation/M1.md)
- Cảnh mẫu được tái hiện bằng một fixture cờ hợp lệ riêng, không tuyên bố là vị trí toàn bàn cờ nguyên bản trong phim.

### 2.2. Yêu cầu mỹ thuật

Đối với lab M2 nội bộ, chủ dự án chọn hai scan Lewis đã cung cấp làm thiết kế đích. Hậu giữ màu ngà nâu và chi tiết chạm gốc. Dùng scan nguyên vẹn để đối chiếu tư thế ngồi, còn chuyển động theo nhịp M2 trong ADR-010. Mẫu sản xuất và quyền phát hành sẽ được duyệt riêng. [ADR-002](decisions/baseline.md#adr-002)

| ID | Priority | Requirement |
|---|---|---|
| VIS-01 | MUST M2 | Hậu và mã phải nhận diện được bằng silhouette Lewis Chessmen, tỷ lệ cách điệu và chi tiết chạm khắc; duyệt nhiều góc nhìn. |
| VIS-02 | MUST M3 | Sáu archetype dễ phân biệt bằng silhouette kể cả ở góc gameplay; hai phe Ivory/Crimson tương ứng white/black logic mặc định. |
| VIS-03 | MUST M2 | PBR material giả chất liệu ngà/đá/đồ chạm cổ, có vết mòn tinh tế; không bóng nhựa hay kim loại toàn thân. |
| VIS-04 | MUST M3 | Vị trí nghỉ tại tâm ô; kích thước và chân đế không che ô lân cận đến mức khó chọn quân. |
| VIS-05 | SHOULD M4 | Bàn gỗ cổ, nến/lò sưởi, phòng sinh hoạt medieval fantasy ấm, tường đá, tông đỏ nâu; bàn cờ là focal point. |
| VIS-06 | MUST M2 | Không dùng clip phim, hình ảnh, nhạc hoặc model trích xuất trái phép làm asset phát hành. Có hồ sơ nguồn và giấy phép. |
| VIS-07 | SHOULD M3 | Material tách bề mặt chạm cổ, phần bên trong mảnh vỡ; đồng nhất tỷ lệ, ánh sáng và chất liệu giữa 6 quân. |

Bảng màu khởi điểm, không phải màu đo từ phim: Ivory `#DCC7A0`, Crimson `#791D26`, Dark Walnut `#352119`, Antique Gold `#AA8C58`. PBR base color không thay thế texture chi tiết. Lighting cinematic có độ tương phản nhưng không làm mất khả năng đọc ô và quân.

### 2.3. Character bible

| Quân | Hình dáng bắt buộc | Idle / di chuyển đề xuất | Capture signature đề xuất |
|---|---|---|---|
| King | Vua ngồi ngai, vương miện, kiếm | Quan sát điềm tĩnh; di chuyển dạng tượng cùng ngai | Đứng lên, vung kiếm, ngồi lại |
| Queen | Hậu ngồi ngai, tay chống má, áo choàng, vương miện | Nhìn quanh, lắc đầu nhẹ; di chuyển cùng ngai | Đứng dậy, nắm ngai, nâng, vung, đặt lại |
| Bishop | Giáo sĩ, mũ mitre, quyền trượng | Bước ngắn có nhịp hoặc chuyển động tượng | Đánh bằng quyền trượng |
| Knight | Hiệp sĩ cưỡi ngựa, khiên/vũ khí | Người/ngựa đồng bộ; nhảy khi cần vượt quân | Lao tới, vung vũ khí hoặc đòn từ ngựa |
| Rook | Warder/berserker, kiếm và khiên, không phải tòa tháp | Bước chắc, chỉnh khiên | Kiếm hoặc húc khiên |
| Pawn | Khối tượng đơn giản, đầu bo hoặc vòm | Nghiêng, bật hoặc trượt có nhịp | Lao/húc bằng thân tượng |

Trong các đòn đặc trưng, cảnh hậu dùng ngai có căn cứ trực tiếp từ phim. Bảng trên đề xuất cách di chuyển và đòn đánh để dựng thử. Chủ dự án duyệt từng động tác theo quân và tình huống. Giữ hình dáng dễ nhận biết ở tư thế nghỉ. Sáu mẫu quân và hai biến thể vật liệu đủ phục vụ bàn cờ 32 quân. Mỗi quân có ID, biến đổi không gian và trạng thái hoạt ảnh riêng. Có thể bổ sung biến thể sau. [Tra chuyển động đã duyệt tại ADR-005](decisions/baseline.md#adr-005)

## 3. Gameplay & UX specification

### 3.1. Functional requirements

| ID | Priority | Hành vi |
|---|---|---|
| GAME-01 | MUST M3 | Khởi tạo bàn 8x8 và 32 quân chuẩn; white (Ivory) đi trước; a1 tối, h1 sáng; queen d1/d8. |
| GAME-02 | MUST M3 | Chọn quân của lượt hiện tại, highlight nước đi hợp lệ, chọn ô đích, hủy chọn. Không cho thực hiện nước bất hợp lệ. |
| GAME-03 | MUST M3 | Luật di chuyển, ăn quân, chiếu, chiếu hết, pat, nhập thành, en passant, phong cấp Q/R/B/N và kiểm tra vua an toàn. Không bao giờ thực hiện capture vua. |
| GAME-04 | MUST M3 | Hòa do vật chất không đủ theo engine, lặp vị trí và quy tắc số nước; hiển thị lý do rõ ràng theo draw policy. |
| GAME-05 | MUST M3 | Hot-seat hai người, lượt hiện tại, lịch sử SAN, trạng thái kết thúc, restart có xác nhận nếu đang chơi. |
| GAME-06 | MUST M3 | Nước hợp lệ được commit đúng một lần; animation không quyết định kết quả; khóa input gameplay trong presentation; skip luôn có thể đưa scene về trạng thái logic chính xác. |
| GAME-07 | MUST M3 | Nhập thành dịch chuyển cả vua và xe; en passant phá quân tại ô capture thực, không phải ô đích; phong cấp lựa chọn trước commit và thay asset đúng loại. |
| GAME-08 | SHOULD M4 | Đấu máy nhiều độ khó, Stockfish WASM/UCI trong Web Worker, xử lý kết quả cũ và worker failure. |
| GAME-09 | SHOULD M4 | Lưu local game bằng initial FEN + lịch sử nước, version, settings; khôi phục lịch sử cho repetition; không persist pose vật lý. |
| GAME-10 | MAY M5 | Online multiplayer với server-authoritative moves, reconnect, clock sync; thiết kế riêng, không dùng pipeline offline trực tiếp làm backend. |
| GAME-11 | MAY M5 | Voice command, replay toàn ván, undo theo mode, đồng hồ thi đấu. |

**Chính sách hòa của MVP M3 đã được chủ dự án duyệt.** Khi thế cờ xuất hiện lần thứ ba hoặc mỗi bên đã đi 50 nước liên tiếp mà không có quân tốt di chuyển và không có quân bị ăn, bộ máy luật tự kết thúc ván hòa. Xử lý pat và thiếu vật chất theo bộ máy luật. Kiểm tra ưu tiên chiếu hết trong `T-11`. Nếu bổ sung chế độ thi đấu, cần đặc tả và kiểm thử riêng cho yêu cầu hòa (kể cả nước dự định), hòa tự động khi lặp năm lần hoặc sau 75 nước của mỗi bên, thế cờ chết và ưu tiên chiếu hết. Chỉ công bố mức tuân thủ luật thi đấu đã được kiểm chứng. [ADR-006](decisions/baseline.md#adr-006)

### 3.2. UX requirements

| ID | Priority | Hành vi |
|---|---|---|
| UX-01 | MUST M1 | Lab có Play/Reset, trạng thái clip, camera orbit, lựa chọn xem từ trên và góc gần; hiển thị lỗi asset. |
| UX-02 | MUST M2 | Play/Pause/Resume/Skip/Reset demo, speed 0.5x/1x/2x (lab), replay không cần tải lại trang. |
| UX-03 | MUST M3 | Gameplay view, tactical overhead, toggle cinematic, speed presets, mute, reduced motion, reset camera. |
| UX-04 | MUST M3 | Hiển thị selected square, valid destinations, last move, check, active turn, promotion chooser và result; không chỉ dựa vào màu. |
| UX-05 | MUST M3 | Trong animation, vẫn truy cập được skip, pause nếu mode offline, camera settings; input nước đi khác bị chặn. |
| UX-06 | SHOULD M4 | Keyboard navigation, accessible labels, hỗ trợ zoom và UI 2D fallback cho điều khiển bàn cờ. |

Tách animation speed khỏi gameplay rules. Không triển khai game clock ở MVP; nếu bổ sung sau, quy định rõ đồng hồ chạy/dừng trong animation và multiplayer. Các preset đề xuất: Cinematic (capture signature ~4 s + approach), Balanced (~1.5–2.5 s nếu có clip rút gọn), Fast (minimal animation ~0.3–0.6 s hoặc skip). Không tăng tốc tùy tiện một clip nặng khiến va chạm giả tạo; dùng short variants/skip nếu cần.

### 3.3. Flow chính

```mermaid
flowchart TD
  A[Input: select piece and target] --> B{Legal move?}
  B -->|No| C[Show feedback; no commit]
  B -->|Yes| D{Promotion choice required?}
  D -->|Yes| E[Choose piece]
  D -->|No| F[Commit move transaction]
  E --> F
  F --> G[Lock gameplay input and build presentation plan]
  G --> H[Animate from pre-move snapshot]
  H --> I[Complete / skip / recover]
  I --> J[Reconcile scene with committed state]
  J --> K{Game ended?}
  K -->|Yes| L[Show result]
  K -->|No| M[Unlock next turn / request AI if applicable]
```

## 4. First vertical slice: Queen vs Knight

### 4.1. Goal and scope

Milestone đầu tiên về chất lượng sản phẩm là một scene 3D thật với hậu đỏ, mã trắng ngà, bàn cờ, ánh sáng, camera và nút Play Capture. M1 dựng proxy để chứng minh kỹ thuật; M2 thay asset đủ chi tiết và hoàn thiện cinematic. Không cần build menu, toàn bộ game, network hay AI opponent trước khi M2 đạt gate.

| ID | Priority | Acceptance |
|---|---|---|
| DEMO-01 | MUST M1 | Queen proxy có cơ thể điều khiển được; throne riêng; hai tay nắm đúng grip; chân bám mặt bàn khi cần; dựng được clip liên tục. |
| DEMO-02 | MUST M1 | Knight proxy có intact mesh và ít nhất một bộ fragment; impact event kích hoạt đúng một lần. |
| DEMO-03 | MUST M1 | GLB chứa skeleton và object animation (hoặc tracks riêng đồng bộ); phát được trong browser, không phụ thuộc Blender mở. |
| DEMO-04 | MUST M2 | Model hậu/mã được duyệt ngoại hình, vật liệu, seated pose và các frame contact; animation có trọng lượng và không có clipping nghiêm trọng. |
| DEMO-05 | MUST M2 | Hậu tiến đến target, đứng, nắm ngai, nhấc, vung, chạm mã, phá mã, đặt ngai xuống, ngồi lại và settle đúng ô đích. |
| DEMO-06 | MUST M2 | Camera, âm thanh, mảnh vỡ và dust đồng bộ impact; người dùng orbit để xác nhận đây là 3D realtime. |
| DEMO-07 | MUST M2 | Reset/skip/pause không để lại fragment, âm thanh hoặc rig pose sai; repeated run không leak event hoặc rigid body. |
| DEMO-08 | MUST M2 | Có video preview, keyframe contact sheet, manifest, validation report và browser demo; chủ dự án duyệt trước khi mở rộng. |

### 4.2. Fixture hợp lệ (không phải vị trí trong phim)

- Bàn 8x8, có 2 vua (logic), hậu đỏ ở d6, mã Ivory ở e5; lượt đỏ tương ứng black.
- Initial FEN: `6k1/8/3q4/4N3/8/8/8/6K1 b - - 0 1`
- UCI: `d6e5`, SAN dự kiến `Qxe5`.
- Expected FEN: `6k1/8/8/4q3/8/8/8/6K1 w - - 0 2`.
- M1 có thể dùng một scene thuần presentation với hai model proxy; khi gắn chess adapter phải test FEN trên chess.js trước khi coi fixture verified. Hai vua có thể biểu diễn bằng proxy đơn giản, nhưng không biến mất khỏi logical state.
- Mã ở e5, hậu tiếp cận điểm attack stance bên cạnh, không đặt chồng hai quân lên nhau trước impact. Sau capture hậu ổn định tại tâm e5.

### 4.3. Cinematic combat timeline

4 giây là độ dài **clip chiến đấu cục bộ**, chưa gồm approach/settle trên bàn. Authoring time 30 FPS, frame 0–120 (120 intervals), `impactFrame = 70`, `impactTime = 70/30 = 2.333333… s`. Runtime đọc marker từ manifest được xuất cùng clip, không dùng timing hardcode rải rác. Mọi timing dưới đây là đề xuất, có thể sửa theo preview.

| Frame | Event / Pose | Tiêu chí |
|---:|---|---|
| 0 | `SeatedIdle` | Ngai nằm trên mặt bàn, thân ngồi ổn định |
| 8 | `Anticipation` | Nghiêng thân, chuẩn bị đứng |
| 20 | `Stand` | Trọng tâm và chân hợp lý |
| 26 | `Reach` | Tay tiếp cận điểm nắm, không xuyên ngai |
| 32 | `GripOn` | Hai điểm nắm khớp; khóa contact |
| 49 | `Lifted` | Nhấc ngai, thân chịu tải, tránh xuyên bàn |
| 61 | `WindUp` | Hông/thân/vài bộ phận lấy đà |
| 70 | `Impact` | Ngai tiếp xúc target; hide intact và spawn fragments, âm thanh |
| 79 | `FollowThrough` | Có quán tính, không dừng cứng |
| 102 | `ThronePlaced` | Ngai tiếp xúc bàn; kết thúc grip hợp lý |
| 120 | `SeatedIdle` | Pose khớp trạng thái nghỉ, không snap |

Nếu cần di chuyển từ stance sang đích trong recovery, root path và prop path phải cùng hệ tọa độ; không kéo một nhân vật đang đặt ngai trên mặt bàn một cách vô lý. Có thể điều chỉnh staging để final seat ở đúng ô đích, hoặc thêm settle clip mang ngai đi cùng. Camera trở về gameplay sau settle.

## 5. Kiến trúc sản phẩm

Chủ dự án đã duyệt Vite, TypeScript, React, Three.js và React Three Fiber cho sản phẩm sau lab. Lab hiện chạy Vite và Three.js bằng JavaScript. Các thư viện bổ sung trong bảng là phương án đề xuất theo từng lớp. [ADR-001](decisions/baseline.md#adr-001)

| Layer | Technology | Responsibility |
|---|---|---|
| UI & build | React, TypeScript, Vite | Controls, HUD, preview, build |
| 3D render | Three.js, React Three Fiber, Drei | Scene, GLTFLoader, camera, frame loop |
| Logic | chess.js | Legal moves, state, SAN/FEN/PGN |
| Session state | Zustand hoặc store nhỏ tương đương | UI/session snapshots, settings; không cập nhật React mỗi frame |
| Animation | AnimationMixer + custom scheduler | Clip playback, blending, time markers, coordination |
| Physics | Rapier JS / React Three Rapier | Debris dynamics, queries, collision groups |
| Audio | Web Audio / Three positional audio hoặc Howler | Impact, ambience, mute, spatialization |
| Post processing | Optional R3F postprocessing | DOF, subtle effects, profile-based quality |
| Asset production | Blender, bpy scripts, GLB/glTF | Rig, bake, fracture, export, validation |
| Công cụ AI | Codex, Meshy và các công cụ tạo ảnh, model hoặc chuyển động phù hợp | Chọn theo chất lượng cần đạt ở từng công đoạn theo ADR-004. |
| Chess AI | Stockfish WASM + UCI worker | Computer moves (M4, không dùng LLM để quyết định legality) |
| Tests | Vitest, Playwright, glTF validator, Blender checks | Unit, integration, browser and asset checks |

Pin compatible versions + lockfiles ở M0. Không mặc định một API/tool capability nếu chưa kiểm chứng ở local environment. GSAP chỉ tùy chọn cho camera/tween; không cần hai clock khác nhau điều phối impact. Không có backend bắt buộc cho MVP offline.

```mermaid
flowchart TD
  UI[UI / Input] --> GC[Game Controller]
  GC --> CE[Chess Engine Adapter]
  CE --> MS[Canonical Game State + History]
  MS --> TX[Move Transaction / Presentation Plan]
  TX --> AD[Animation Director]
  AD --> LOC[Motion Planner]
  AD --> CLIP[Character / Prop Clip Player]
  AD --> EV[Animation Event Scheduler]
  EV --> FX[Physics + VFX]
  EV --> AU[Audio Director]
  AD --> CAM[Camera Director]
  LOC --> SC[Scene Registry / Renderer]
  CLIP --> SC
  FX --> SC
  CAM --> SC
  MS -. reconcile .-> SC
  AI[Stockfish Worker later] --> GC
  AS[Validated GLB + manifests] --> SC
```

### 5.1. Module boundaries

- `ChessEngineAdapter`: wrapper chess.js, pure rule operations; không import Three/Rapier/React. Public operations `legalMoves`, `commit`, `getSnapshot`, `load`, `getStatus`.
- `GameController`: sở hữu session, orchestration, atomic commit, lock, restart, recovery và stale-operation rejection.
- `SceneRegistry`: map stable `pieceId` → instance root, skeleton, material, active props; scene không phải nguồn luật.
- `AnimationDirector`: tạo `PresentationPlan` từ snapshots/transaction; chọn clip, path, stance, camera, impact/recovery.
- `CharacterAnimator`: mỗi instance mixer riêng; action lifecycle, layers, blending, dispose.
- `MotionPlanner`: đường đi, orientation, tốc độ, attack stance, safe clearance.
- `EventScheduler`: timeline tiến theo simulation clock; marker exactly-once, hỗ trợ skip/reset/cancel.
- `DestructionSystem`: map fracture asset, spawn/dispose bodies, impulses, particles, pooling.
- `CameraDirector`, `AudioDirector`: cinematic và sound; không thay đổi chess state.
- `AssetRegistry`: validate/load/cache assets and manifests; report missing dependencies.
- `AIProvider` (M4): UCI bridge, cancel stale search, validate engine move.

### 5.2. Runtime contracts (illustrative TypeScript, not implemented)

```ts
type Side = 'w' | 'b';
type PieceType = 'p' | 'n' | 'b' | 'r' | 'q' | 'k';
type File = 'a'|'b'|'c'|'d'|'e'|'f'|'g'|'h';
type Rank = 1|2|3|4|5|6|7|8;
type Square = `${File}${Rank}`;
type Vec3 = readonly [number, number, number];
interface PieceState {
  id: string; side: Side; type: PieceType; square: Square;
}
interface GameSnapshot {
  gameId: string; revision: number; fen: string;
  turn: Side; pieces: readonly PieceState[];
  status: 'playing' | 'checkmate' | 'draw';
  inCheck: boolean; resultReason?: string;
}
interface MoveTransaction {
  id: string; gameId: string; revision: number;
  before: GameSnapshot; after: GameSnapshot;
  actorId: string; from: Square; to: Square;
  san: string; uci: string;
  capture?: { id: string; type: PieceType; square: Square };
  castle?: { rookId: string; from: Square; to: Square };
  promotion?: Exclude<PieceType, 'p'|'k'>;
  enPassant: boolean;
}
interface MotionPlan {
  actorId: string; waypoints: readonly Vec3[];
  attackStance?: Vec3; finalPosition: Vec3;
  clipId: string; speed: number;
}
```

`revision` tăng một lần/commit; stable IDs không suy ra từ tọa độ vì quân thay ô. Phong cấp giữ stable ID và thay type/asset theo mặc định. History (initial FEN + moves) được lưu riêng với snapshot để repetition chính xác. `MoveTransaction` được tạo atomically bằng kết quả chess engine, không cho renderer tự suy đoán capture flags.

### 5.3. Commit, presentation, recovery

1. Nhận intent và validate gameId/revision, input lock và legal move. Nếu promotion chưa có lựa chọn, chưa commit.
2. Snapshot trước, commit logic đúng một lần, tạo snapshot sau và immutable transaction. History cập nhật cùng transaction.
3. Giữ visual pose từ before; lock gameplay; xây presentation plan từ before/after. Từ đây có thể còn thấy target trước impact dù logic đã bỏ quân.
4. Phát presentation. Capture event hide victim đúng lúc; sau completion reconcile toàn bộ instance với after.
5. Skip, asset lỗi, timeout hoặc hủy: invalidate token, stop mixer/actions/tweens/audio, clear debris, snap về snapshot mới nhất; không rollback nước cờ đã commit vì lỗi mỹ thuật. Báo lỗi có thể quan sát.
6. Restart/load là giao dịch session mới; invalidate gameId/epoch trước khi thay state. Callback cũ không được sửa scene mới. Không nhận next move khi đang reconcile.

## 6. Asset contract & AI production

### 6.1. Spatial conventions (Proposed)

- Runtime right-handed Y-up, meters; X tăng theo file a→h, Z giảm theo rank 1→8; a1 ở x=-3.5s, z=+3.5s, bàn centered tại (0,0,0). `squareCenter(file,rank) = ((fileIndex-3.5)*s, 0, (3.5-rankIndex)*s)` với index bắt đầu 0.
- `s = 0.06 m` khởi điểm, kích thước mặt bàn 0.48 m; board top y=0, chân đế/pivot rest ở y=0. Asset authoring Blender Z-up; export glTF và test conversion, không xoay bù lần hai. Facing canonical runtime +Z; xoay theo side/target khi spawn/animate.
- Root origin ở tâm footprint; visual root tách khỏi skeleton root; uniform scale = 1 sau chuẩn hóa. Không scale animation tùy tiện theo quân đối phương.
- Kích thước đề xuất: footprint rest ≤0.82s, chiều cao archetype khoảng 0.75–1.5s tùy loại. Nếu throne/knight cần ngoại lệ, review silhouette và clearance. Combat có thể vượt footprint tạm thời nhưng tránh xuyên quân khác.

### 6.2. Required asset structure

```text
QueenRoot (scene/motion root)
├── Armature / Root / Pelvis / Spine / Neck / Head
│   ├── UpperArm_L / Forearm_L / Hand_L
│   ├── UpperArm_R / Forearm_R / Hand_R
│   ├── Thigh_L / Shin_L / Foot_L
│   └── Thigh_R / Shin_R / Foot_R
├── CharacterMesh (skinned)
├── Crown (rigid attachment)
├── RobeMesh / optional secondary bones
└── ThroneRoot (independent animated rigid prop)
    ├── ThroneMesh
    ├── Grip_L
    ├── Grip_R
    └── ImpactSocket
```

Blender control rig có thể nhiều controller hơn export rig. Grip points là local transforms trên throne. Hai tay bám grip qua IK trong authoring; throne controller là nguồn điều khiển, không tạo vòng dependency tay→ngai→tay. Baked animation chứa transform bones và throne track. Knight cần tách rider/horse; rig hai chân và bốn chân có thể riêng nhưng root/facing và timing đồng bộ. Pawn có thể rigid object animation, không bắt buộc skeleton humanoid.

### 6.3. Production requirements

| ID | Priority | Requirement |
|---|---|---|
| ASSET-01 | MUST M1 | Versioned source `.blend`, scripts, test GLB; raw input không overwrite. |
| ASSET-02 | MUST M2 | Queen body độc lập, throne độc lập; phần cơ thể bị che trong scan được dựng lại, tay/chân đủ rõ để rig. |
| ASSET-03 | MUST M2 | Crown/weapon/shield/props rigid hoặc controlled weights; vùng khớp không biến dạng cao su. |
| ASSET-04 | MUST M2 | Baked clip có names, duration, pose metadata, marker manifest; glTF playback test. |
| ASSET-05 | MUST M2 | Knight có intact + pre-fractured geometry, material mặt gãy và transform fragment. |
| ASSET-06 | MUST M3 | 6 archetype, 2 material variants, mỗi instance riêng skeleton/playback; reuse texture/geometry/clip nếu an toàn. |
| ASSET-07 | MUST M2 | Validate GLB, no missing textures/bones/required clips, finite transforms, origin/scale, license/provenance. |
| ASSET-08 | SHOULD M4 | LOD variants, compressed textures/geometry khi có benchmark và loader support. |

### 6.4. AI-first workflow

```mermaid
flowchart TD
  R[References + art brief + license check] --> C[Concept image / multi-view review]
  C --> G[Meshy or alternative: image to 3D]
  G --> V{Mesh + silhouette + rig suitability pass?}
  V -->|No| G
  V -->|Yes| B[Blender repair / retopology / separation]
  B --> A[Auto rig or scripted rig]
  A --> M[AI motion drafts / custom keyframes]
  M --> K[Retarget + IK + prop contact + polish]
  K --> X[Bake clips / fracture / export GLB + manifest]
  X --> Q[Automated QA + preview + human approval]
  Q -->|Reject| K
  Q -->|Approve| P[Promote asset to game-ready]
```

- Concept: dùng ảnh lịch sử và multi-view nhất quán; đứng A-pose cho nhân vật, ngai riêng, không thêm fantasy armor; tránh nhiều view tạo độc lập gây mismatch. Cần cả seated target reference và riggable reference.
- Khi dựng model, chọn Meshy hoặc công cụ phù hợp nhất với mẫu cần sản xuất theo [ADR-004](decisions/baseline.md#adr-004). Mục tiêu ban đầu cho bản thử chi tiết là 20–40 nghìn tam giác. Sửa lưới và đánh giá hình dáng, khả năng rig trước khi đưa vào game.
- Rigging: chạy rig compatibility check trước khi dùng paid rig. Meshy có hỗ trợ rig dạng hai chân và một số bốn chân; Text-to-Motion áp dụng cho biped theo docs [R04–R06]. Không giả định rider+horse, áo dài hay seated fused mesh rig tự động thành công. Không dùng motion của humanoid trực tiếp cho pawn/horse.
- Motion: AI sinh idle, walk, sit/stand, heavy lift/swing draft; Blender script/constraints hoàn thiện contact. Nếu AI motion không đủ, dùng pose/keyframe bằng bpy, Cascadeur, video mocap (DeepMotion/Rokoko) hoặc clip licensed. Kling/Seedance chỉ là optional motion reference; MP4 không chứa rig.
- Export: bake evaluated transforms, sampling phù hợp, clip-local time zero; kiểm tra object + skeletal tracks cùng duration. Blender glTF exporter không chuyển toàn bộ constraint/driver thành runtime solver [R08].
- Validation: render front/side/back/3/4, contact sheet và video từ ít nhất hai góc; browser playback; ghi nhận lỗi và sửa. Codex không được tự tuyên bố chất lượng chỉ vì công cụ trả `SUCCEEDED`.

### 6.5. Tool roles & capability checks

| Công cụ | Vai trò | Gate / fallback |
|---|---|---|
| Codex CLI | Orchestrate, code, script, test, report | Verify tools/permissions; mọi output cần evidence |
| ChatGPT Image | Concept, turnaround, reference | Human approve design; không giả định ảnh là 3D |
| Meshy Remote MCP/API | Model/texture/rig/motion khi có | Verify auth, functions, cost, retention; không cấp token vào repo [R07] |
| Blender Python CLI | Reproducible processing, bake/render/export | Verify version/bpy; source of truth là scripts + saved scene |
| Blender MCP (third party) | Interactive inspect/edit scene | Optional; audit addon, localhost, least privilege; fallback Python CLI |
| Tripo/Cascadeur/mocap | Các lựa chọn để dựng model hoặc chuyển động | Chọn theo chất lượng đầu ra và quyền sử dụng theo ADR-004. |

### 6.6. Asset lifecycle and provenance

`requested → generated → downloaded/raw → processed → rigged → animated → validated → approved → game-ready` (hoặc `rejected`). Lưu mã nhà cung cấp và tác vụ, prompt, thiết lập, mã băm hoặc tham chiếu đầu vào, mã băm đầu ra, URL nguồn, giấy phép, ghi công, ngày tạo, chi phí thực tế nếu có số liệu, người duyệt, phiên bản và đường dẫn phụ thuộc. Tải bản gốc trước khi URL hết hạn theo chính sách lưu giữ của nhà cung cấp. Lưu đầu vào và thiết lập để tái lập khâu xử lý bằng script. Nhà cung cấp có thể sinh kết quả khác nhau từ cùng một yêu cầu.

Example manifest (schema draft; paths relative to manifest asset root; actual files not yet created):

```json
{
  "schemaVersion": 1,
  "assetId": "queen",
  "assetVersion": "0.1.0",
  "status": "draft",
  "model": "queen.glb",
  "unit": "m",
  "upAxis": "Y",
  "forwardAxis": "+Z",
  "sourceFps": 30,
  "rigType": "humanoid-prop",
  "nodes": {"root": "QueenRoot", "prop": "ThroneRoot", "gripL": "Grip_L", "gripR": "Grip_R", "impact": "ImpactSocket"},
  "clips": [{
    "id": "Queen_Capture_Throne",
    "durationSeconds": 4,
    "loop": false,
    "rootMotion": "local-baked",
    "startPose": "seated",
    "endPose": "seated",
    "events": [
      {"id": "grip-on", "frame": 32, "type": "PROP_GRABBED"},
      {"id": "lifted", "frame": 49, "type": "PROP_LIFTED"},
      {"id": "impact", "frame": 70, "type": "IMPACT"},
      {"id": "placed", "frame": 102, "type": "PROP_PLACED"},
      {"id": "complete", "frame": 120, "type": "CLIP_COMPLETE"}
    ]
  }],
  "provenanceRef": "provenance.json"
}
```

Event time derive từ frame/sourceFps (không giữ hai giá trị thời gian có thể mâu thuẫn); khi retime/rebake phải regenerate marker metadata. Model fracture manifest ghi poseId, fragment IDs, mesh paths/node names, local transform, collider approximation, mass proxy và material. Kiểm tra reconstruct ở pose phá vỡ.

## 7. Animation system specification

### 7.1. Principles and responsibilities

- Animation authored offline; runtime chọn clip, hướng, tốc độ, đường đi và biến thể. Không yêu cầu inference AI trong mỗi lượt.
- Root chuyển động trong world qua `MotionPlanner`; clip điều khiển skeleton và local props. Với capture local-baked, chỉ một hệ thống sở hữu từng transform, tránh double root motion.
- Rigid sculpture aesthetic: pose rõ, lấy đà trước hành động, gia tốc/giảm tốc, follow-through, trọng tâm phù hợp, chuyển động thứ cấp vừa đủ. Không squash/stretch phóng đại.
- Foot contact: walk loop và world speed phải tương thích; nếu thay tốc độ quá nhiều, chọn variant thay vì tăng timeScale vô hạn.
- Prop interaction: prop-driven hands (hậu), grip targets trên ngai, IK hai tay, foot IK khi cần; bake constraint output vào clip. Runtime chỉ bổ sung IK/target correction nếu được chứng minh cần thiết.
- Gameplay state và animation state tách biệt. Quân gần đó có thể phản ứng bằng look-at/additive clip nhưng không đổi ô, không được tự tấn công, không chặn nước đi.

### 7.2. Required animation capabilities

| ID | Priority | Requirement |
|---|---|---|
| ANIM-01 | MUST M1 | Play/loop/stop/seek thử nghiệm clip; skeleton và prop track đồng bộ, có cleanup. |
| ANIM-02 | MUST M2 | Idle, turn, approach, stand, grip, lift, wind-up, strike, recovery, settle; bake capture liền mạch. |
| ANIM-03 | MUST M3 | Mọi quân có movement signature, capture signature, defeat presentation và idle; cả 2 phe hoạt động. |
| ANIM-04 | MUST M3 | Điều chỉnh quãng đường 1–7 ô (đường chéo đúng metric), turn hướng di chuyển, dừng tại center. |
| ANIM-05 | MUST M3 | Knight nhảy/đi theo cinematic path phù hợp, clearance tránh quân khác; không tạo nước đi trái luật. |
| ANIM-06 | MUST M2 | Grip/foot/contact có QA đo được; không có major clipping hoặc pose jump. |
| ANIM-07 | MUST M2 | Event markers sync đúng playback, đúng một lần khi drop frame/retime; không dùng wall-clock timeout làm trigger impact. |
| ANIM-08 | MUST M3 | Blending giữa trạng thái phù hợp; transition không làm sai contact, finish pose đúng ô. |
| ANIM-09 | SHOULD M3 | Idle variants, reactions theo khoảng cách, look-at có giới hạn góc và cooldown; idle không lấn át gameplay. |
| ANIM-10 | SHOULD M4 | Additive secondary motions, animation LOD, short capture variants, cinematic replay. |
| ANIM-11 | MUST M3 | Fallback move/capture nhanh khi clip hoặc staging không hợp lệ; log nguyên nhân và reconcile; fallback không được coi là đạt art acceptance. |

### 7.3. Animation library

Các ID dưới đây là contract tên logic, có thể map sang clip cụ thể trong GLB. Một capability không nhất thiết là một clip riêng; pawn procedural và shared clips được phép.

| Capability | Queen | King | Bishop | Knight | Rook | Pawn |
|---|---|---|---|---|---|---|
| `Idle_Base` / `Idle_Variant` | Seated | Seated | Stand | Mounted | Stand | Rigid idle |
| `Turn` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `Move_Start/Loop/Stop` | Seated/base | Seated/base | Walk | Mounted | Walk | Tilt/hop |
| `Capture_Primary` | Throne | Sword | Staff | Mounted attack | Sword/shield | Ram |
| `Capture_Secondary` | P1 | P1 | P1 | P1 | P1 | Optional |
| `Hit_Reaction/Defeat` | ✓ | Not a legal capture target | ✓ | ✓ | ✓ | ✓ |
| `Nearby_Reaction` | P1 | P1 | P1 | P1 | P1 | P1 |
| `Jump_Takeoff/Airborne/Landing` | — | — | — | ✓ | — | — |
| `Check/Checkmate/Victory` | Optional | P1 | Optional | Optional | Optional | Optional |

Ước tính thư viện đầy đủ khoảng 50–80 clips, không phải số lượng bắt buộc. Có tối đa 30 tổ hợp attacker × capturable type (6×5); **không cần 30 custom attacks** nếu motion planner, reaction và impact align tái sử dụng được. Ưu tiên 6 capture signatures, 5 defeat assets, test 30 tổ hợp ở nhiều vị trí/hướng. Vua không có gameplay death; checkmate presentation riêng nếu làm.

### 7.4. Animation state machines

Global session: `Loading → Ready → AwaitingPromotion? → Presenting → Reconciling → Ready | GameOver`. Offline pause là trạng thái playback, không đổi game turn. `Error` cho lỗi unrecoverable (ví dụ không tải được chess engine); lỗi mỹ thuật recover về state đã commit.

```mermaid
stateDiagram-v2
  [*] --> Idle
  Idle --> Anticipation: active move
  Anticipation --> Moving
  Moving --> Settle: normal move
  Moving --> Attack: capture
  Attack --> Recovery: impact dispatched
  Recovery --> Settle
  Settle --> Idle
  Idle --> Defeating: captured by another piece
  Defeating --> Removed
  Removed --> [*]
```

Victim có thể đang idle hoặc phản ứng anticipation; tại impact, freeze/capture correct pose, tắt intact, spawn fragment. Skip/reset/error là global cancellation path từ mọi state, không cần ép chạy các state còn lại. Castling có hai actors (parallel hoặc sequential staging); en passant có victim square riêng; promotion thay type sau presentation hoặc theo một promotion sequence riêng, không thay logic lựa chọn.

### 7.5. Locomotion & spatial planning

- `squareCenter` là nguồn transform từ grid. Quãng đường đường chéo = `s*sqrt(dx²+dz²)` (dx/dz theo số ô). Các quân đi thẳng/chéo theo hướng hợp lệ, không đi vòng gây hiểu sai luật; visual staging chỉ trong phạm vi an toàn.
- Với walking humanoid: in-place loop + normalized speed; tốc độ authored = stride distance / cycle duration. `timeScale = worldSpeed / authoredSpeed` trong giới hạn thử nghiệm, dùng stop clip/foot pin cuối bước. Root position correction phải nhỏ và ẩn trong settle, không snap đáng kể.
- Hậu/vua ngồi ngai có thể dịch chuyển cả cụm tượng cùng một micro motion gợi phù phép thay vì bắt buộc đứng đi rồi cầm ngai theo mọi nước. Chốt style sau khi đối chiếu reference và prototype. Không cho bề mặt tiếp xúc ngai trượt một cách vô cớ trong attack contact.
- Knight: trajectory start/end đúng ô, có takeoff/landing pose; độ cao kiểm tra swept bounds với quân ở giữa và target. Có thể dùng `y(t)=4h*t*(1-t)` với t∈[0,1] làm điểm khởi đầu, không dùng làm duy nhất nếu obstacle clearance không đạt. Người cưỡi, ngựa và vũ khí dùng shared motion root, không lệch y/rotation.
- Capture: không đưa actor vào đúng center của victim trước hit. Lập attack stance từ hướng tiếp cận, reach của vũ khí, grip và bbox của victim. Dùng local clip + world transform để target nằm gần impact socket. Đánh giá clearance khỏi neighboring pieces; nếu thất bại, chọn variant, shortened close-range move hoặc fast presentation.
- Edge/corner: camera và staging không yêu cầu đặt actor ngoài bàn; test tất cả 4 cạnh, 4 góc, ô chật, queen vs large/small target. Không scale vật thể/vũ khí bất thường để cố hit.

### 7.6. Runtime time and event synchronization

Dùng **một presentation clock** cho approach, clip, marker, camera và SFX scheduling; cập nhật `AnimationMixer` bằng delta phù hợp. Rapier dùng fixed simulation step (~1/60 s) với accumulator, substep cap và performance instrumentation. Pause đóng băng presentation clock và physics liên quan, audio pause/stop/resume theo policy. Speed thay đổi scale của clock; không chỉ đổi speed clip mà để effects chạy theo thời gian thật khác.

- Mỗi plan có `sessionEpoch`, `transactionId`, `playbackId`. Marker key = playbackId + clip instance + event ID (+ loop iteration nếu marker lặp được định nghĩa). Impact marker không lặp.
- Forward playback dispatch event khi `prevTime < eventTime <= currTime`; event ở frame 0 dispatch lúc enter nếu có. Sort marker theo time và priority; đảm bảo complete sau impact cùng frame. Khi frame nhảy qua marker, xử lý đúng một lần.
- Tại impact, lấy transform đúng event time (sample clip/event pose hoặc substep split) nếu cần vị trí fragment chính xác; không mặc định pose render sau frame drop là pose va chạm.
- Seek/replay là lab mode: scrub chỉ sample pose, không bắn one-shot audio/physics bừa bãi. Muốn xem debris khi scrub, dùng preview baked hoặc replay từ checkpoint. Runtime skip trực tiếp reconcile, không phát loạt âm thanh/fragment bị bỏ qua.
- Crossfade 0.15–0.30 s là điểm bắt đầu; không blend qua thời gian tay bị khóa grip nếu làm sai contact. Dùng compatible boundary poses; animation stop phải release old actions và resources.
- Watchdog có thể dùng wall-clock để phát hiện stall nhưng không làm impact clock. Khi tab hidden/delta lớn, offline pause hoặc controlled fast-forward/reconcile theo policy; test visibility change.

### 7.7. Motion acceptance metrics (initial targets)

| Metric | Gate target | Measurement |
|---|---|---|
| Rest/root square error | ≤ 1% square size | World X/Z vs squareCenter sau reconcile |
| Foot slip during planted interval | ≤ 2% square size peak | Foot socket displacement trong world từ contact start |
| Hand-to-grip error after GripOn | ≤ 3% square size peak | Distance giữa hand/grip, cả hai tay; exclude release frames |
| Major body/prop clipping | 0 frame đã xác nhận | Review multi-view, sampled geometry/contact checks; allow intentional contact |
| Impact alignment | ≤ 5% square size gap tại frame hit | ImpactSocket tới victim target surface/contact region; không đo tới center tùy tiện |
| Impact event timing | ≤ 1 render frame ở steady 60 FPS; đúng marker khi drop | Timestamp log và video frame comparison |
| Duplicate/missing impact event | 0 | Instrumentation repeated runs |
| Pose continuity | Không snap lớn ngoài fallback có chủ đích | Review normal/slow playback, transform deltas |

Các ngưỡng 1–5% chỉ là mục tiêu proxy/engineering khởi điểm, cần calibrate theo kích thước sculpture và hình học thực tế. Định lượng không thay thế đánh giá cảm giác trọng lượng và art fidelity. Không tự làm mềm các ngưỡng để báo pass; nếu cần thay phải ghi ADR.

## 8. Physics, destruction, VFX, audio and camera

### 8.1. Destruction requirements

| ID | Priority | Requirement |
|---|---|---|
| PHYS-01 | MUST M2 | Pre-fractured model + runtime rigid body, không chỉ fade hoặc particle khi capture signature. |
| PHYS-02 | MUST M2 | Vết vỡ đúng pose và world transform tại impact; không đổi model đột ngột do mismatch rest pose. |
| PHYS-03 | MUST M3 | Fragment bodies không dịch chuyển hoặc loại bỏ quân đang sống; physics không thay chess state. |
| PHYS-04 | MUST M2 | Impulse hướng theo strike, có variation theo khối lượng/khoảng cách; trọng lực, friction, restitution được tuning ở scale tabletop. |
| PHYS-05 | MUST M2 | Cleanup theo sleep/TTL, reset/cancel dispose toàn bộ; cap active debris; không che lâu ô cờ. |
| PHYS-06 | SHOULD M4 | GPU particles, collision sound throttling, fragment pooling và reduced motion profile. |

Pre-fracture workflow: duplicate intact mesh → repair/watertight as needed → fracture (Voronoi/Cell Fracture hoặc script) → interior material → per-piece local transform/origin → lightweight convex hull collider → export + reconstruct validation. Với model skinned, fracture asset phải tương ứng với pose impact đã bake, hoặc chuẩn bị pose-specific fracture variants. Không lấy rest mesh fragment rồi gắn vào nhân vật đang pose khác mà không chuyển đổi.

| Body | Runtime policy |
|---|---|
| Board/table | Fixed |
| Living pieces | Visual/kinematic, isolated from dynamic debris forces |
| Throne/weapon | Animation-driven kinematic or visual + query collider |
| Debris | Dynamic, collide board and selected debris, bounded TTL |
| Dust/tiny particles | Visual-only; no rigid body |

Trigger dựa vào marker đã xác nhận contact, physics query là QA/staging hỗ trợ chứ không có quyền hủy capture hợp lệ. Nếu event alignment sai thì log defect, resolve fallback, không chờ collision bất định. Mảnh vỡ lớn rơi/lăn, mảnh nhỏ scatter có hướng; tránh explosion đồng đều. Gợi ý ban đầu: 20–35 fragments, gravity 9.81 m/s², TTL 2–5 s, cap 35–70 active bodies, fixed step 60 Hz. Tuning theo kích thước cm để không tạo chuyển động quá nhanh hoặc bạo lực giả tạo.

### 8.2. VFX and sound

| ID | Priority | Requirement |
|---|---|---|
| FX-01 | MUST M2 | Dust nhỏ, chip/fragment, impact emphasis đồng bộ marker; không dùng phép nổ nhiều màu che hành động. |
| FX-02 | MUST M2 | Audio lift/scrape/swing/impact/crack/debris/settle; impact đúng marker, volume vừa phải. |
| FX-03 | MUST M3 | Mute/volume; audio browser unlock bằng user gesture; không crash khi audio unavailable. |
| FX-04 | SHOULD M4 | Spatial positional sound và pitch variants, ambient fireplace/candle room, collision sounds rate-limited. |

Audio có nguồn hợp lệ; không dùng soundtrack phim. Reduced motion tắt shake/DOF transitions mạnh và hạn chế particles; fast mode không bắt buộc phát đầy đủ sound sequence.

### 8.3. Camera requirements

| ID | Priority | Requirement |
|---|---|---|
| CAM-01 | MUST M1 | Orbit, zoom giới hạn, reset; tactical overhead và default oblique view. |
| CAM-02 | MUST M2 | Battle view tập trung hai quân, camera transition mượt, thấy điểm impact và aftermath. |
| CAM-03 | MUST M3 | Dynamic framing theo world midpoint/actor-target bounds; không hardcode một ô hoặc một hướng. |
| CAM-04 | MUST M3 | Tránh occlusion/near-plane clipping; nếu shot không hợp lệ thì chuyển góc cao hoặc gameplay. |
| CAM-05 | MUST M3 | Toggle cinematic, reduced motion, skip/restore camera đúng trạng thái. |

Initial tuning: gameplay FOV 40–55°, cinematic FOV 28–40°, transition 0.3–0.6 s, shake 0.08–0.2 s, DOF optional. Tách camera mode khỏi chess orientation. Board flipping nếu có không đổi file/rank logic. Camera phải để người chơi thấy thế cờ và không che UI controls.

## 9. AI opponent, persistence and future scope

- M4 Stockfish: chạy WASM UCI trong worker, không block renderer; `uci`, `isready`, `position ...`, `go ...`, `stop` theo integration được chọn. Mỗi request gắn gameId/revision; `bestmove` cũ bị discard; move output luôn validate qua ChessEngineAdapter. Hỗ trợ difficulty bằng budget/strength setting phù hợp engine, không tuyên bố rating nếu chưa đo. Nếu worker fail, báo lỗi và cho restart/đổi hot-seat.
- M4 persistence: lưu game schema version, initial FEN, UCI history, settings; rebuild state và repetition từ history, kiểm tra invalid save. Không persist asset runtime objects, fragments, audio hoặc animation progress; reload reconcile ngay tới last committed move.
- M5 voice: speech recognition → constrained chess command parser → legal move candidates → confirm ambiguity → same controller. Không tự commit command không rõ ràng; xin quyền microphone rõ ràng. English trước là đề xuất, hỗ trợ tiếng Việt TBD.
- M5 online: architecture/security/clock/latency/cheating/reconnect specification riêng. Không dùng animation completion trên client để xác định server turn. LLM không có quyền sửa chess rules.

## 10. Non-functional requirements and budgets

| ID | Priority | Requirement / Target |
|---|---|---|
| NFR-01 | MUST M2 | Actual realtime rendering; không dùng prerecorded attack video làm output thay thế. |
| NFR-02 | MUST M3 | Logic independent from rendering/physics, test được headless. |
| NFR-03 | SHOULD M3 | 60 FPS mục tiêu desktop ở profile đã định nghĩa; 30 FPS fallback; không claim đạt nếu chưa benchmark. |
| NFR-04 | MUST M3 | Không state desync sau skip, asset lỗi, restart, tab switch, hoặc nhiều captures. |
| NFR-05 | MUST M2 | Reproducible processing scripts, manifests, raw preservation; provider credentials không nằm trong repo. |
| NFR-06 | MUST M3 | No AI service calls required during normal offline gameplay after assets load. |
| NFR-07 | MUST M3 | Error UI khi asset/engine fail; fallback có kiểm soát; log không chứa credentials. |
| NFR-08 | MUST M2 | License and source review trước publish; không tự ý dùng IP thương mại. |
| NFR-09 | SHOULD M4 | Accessibility, keyboard navigation, scalable UI, configurable audio/motion, quality tiers. |

Initial rendering budgets (không phải hard guarantees):

| Metric | Target |
|---|---|
| Gameplay mesh | 5k–15k triangles/archetype (điều chỉnh qua benchmark) |
| Cinematic mesh | 20k–50k triangles/archetype |
| Texture | 1K–2K common, 4K only justified close-up |
| Active gameplay instances | 32 max before captures; stable ID |
| Skeleton estimate | Humanoid 20–45; rider+horse ~45–75; pawn 0–8 |
| Fragments | 20–35 per signature capture; global budget cap |
| Authoring sampling | 30 FPS initial; interpolate runtime |
| Physics | Fixed 60 Hz; capped substeps |
| Render | 60 FPS / 16.67 ms nominal; track p50/p95 frame time and worst spikes |
| Thiết bị đo | Xem cấu hình thực đo M0 trong [hồ sơ môi trường](validation/M0.md). Ngưỡng hỗ trợ chính thức chờ phép đo theo ADR-007/008. |

Chia sẻ hình học, texture và clip khi phù hợp. Mỗi quân di chuyển có bộ xương và trạng thái hoạt ảnh riêng. Chỉ sao chép vật liệu khi cần biến thể. Giãn tần suất cập nhật hoạt ảnh nghỉ theo LOD, tái sử dụng mảnh vỡ và hạt, nạp trước tài nguyên cần thiết và giải phóng khi hết tham chiếu. Cập nhật biến đổi trong vòng lặp kết xuất để tránh render lại giao diện React mỗi khung hình. Đo cặp hậu–mã ở M2, sau đó đo toàn bàn 32 quân ở M3. Phép đo bao gồm cảnh ăn quân, tải lại, đặt lại nhiều lần, bật/tắt hậu xử lý và cấu hình chất lượng thấp. Dùng kết quả để chốt dung lượng tải, bộ nhớ và ngưỡng chuyển LOD. [ADR-008](decisions/baseline.md#adr-008)

## 11. Repository and development workflow

Proposed monorepo-style structure; M0 create minimal skeleton only. Avoid empty abstractions and speculative dependencies.

```text
wizard-chess-lab/
├── AGENTS.md
├── README.md
├── docs/
│   ├── SPEC.md
│   ├── decisions/
│   ├── art-bible/
│   └── validation/
├── references/                  # license-controlled, not necessarily public
│   ├── movie/
│   ├── lewis-chessmen/
│   ├── concept-art/
│   └── motion/
├── prompts/
│   ├── image-generation/
│   ├── model-generation/
│   └── motion-generation/
├── assets/
│   ├── raw/
│   ├── processed/
│   ├── rigged/
│   ├── animated/
│   └── game-ready/
├── blender/
│   ├── scenes/
│   └── scripts/
│       ├── build_proxy.py
│       ├── build_rig.py
│       ├── author_motion.py
│       ├── fracture_mesh.py
│       ├── bake_export.py
│       └── validate_assets.py
├── manifests/
├── previews/
│   ├── images/
│   └── videos/
├── validation/
├── web-preview/                 # Vite app; later grows into game or is split via ADR
│   ├── public/assets/           # only promoted runtime files
│   ├── src/
│   │   ├── core/
│   │   ├── chess/
│   │   ├── animation/
│   │   ├── scene/
│   │   ├── physics/
│   │   ├── effects/
│   │   ├── camera/
│   │   ├── audio/
│   │   ├── assets/
│   │   ├── ai/
│   │   └── ui/
│   └── tests/
└── .gitignore
```

Runtime assets are promoted via script from game-ready, not edited manually in public. Store heavy binary assets with Git LFS or external versioned store after size/rights assessment; don't commit unlicensed movie clips or credentials. `.env.example` contains names only. Keep README with setup, tests, rendering and recovery commands. Version scripts and manifest schemas; avoid destructive changes to original assets.

### 11.1. Required AI agent behavior

| ID | Priority | Rule |
|---|---|---|
| PIPE-01 | MUST M0 | Verify local tools, versions, MCP auth/capabilities, Blender Python, Node/Git; report actual evidence. |
| PIPE-02 | MUST M0 | Tại M0 chỉ thực hiện smoke miễn phí. Khi sản xuất trong phạm vi công việc đã giao, áp dụng quyền dùng công cụ, credit và thử lại theo [ADR-004](decisions/baseline.md#adr-004). |
| PIPE-03 | MUST M1 | Every processing operation reproducible from source/scripts as far as tool permits; preserve originals. |
| PIPE-04 | MUST M1 | Produce actual renders/preview and validate GLB before marking asset ready. |
| PIPE-05 | MUST M2 | AI motion is draft until retarget/contact/visual review passes. |
| PIPE-06 | MUST M0 | Use least privileges, local Blender server, audited addon; no arbitrary remote scripts or credential exposure. |
| PIPE-07 | MUST all | Record what was run, what passed, what failed, what was not run; no invented tests, assets or benchmark. |
| PIPE-08 | MUST all | Dừng tại cổng nghiệm thu. Chủ dự án duyệt trước khi mở rộng phạm vi. Quyền dùng credit trong phạm vi đã giao được ghi tại [ADR-004](decisions/baseline.md#adr-004). |
| PIPE-09 | SHOULD M2 | Ghi lỗi cần sửa, so sánh các bản thử và lưu mẫu bị loại nếu giấy phép cho phép. Có thể thử lại theo nhu cầu chất lượng. |

### 11.2. Environment verification at M0

Inventory Windows/local environment (actual shell may differ), `git --version`, `node --version`, `npm --version`, `codex --version`, `codex mcp list`, Blender binary path/version and `bpy` smoke test. Verify `blender --background --python ...` (use actual executable path if not on PATH). Verify Meshy MCP using provider documentation [R07] and actual exposed tools; do not assume paid access, all API methods or login success. Blender MCP community addon is optional; inspect installation instructions and code before enabling; Python CLI is fallback. Run a free local smoke test: create cube, save `.blend`, export `.glb`, load in browser (once scaffold ready). Store command logs, errors and version matrix. No generated asset purchase at M0.

## 12. Verification & acceptance strategy

### 12.1. Test cases (minimum baseline)

| Test ID | Scope | Scenario / expected |
|---|---|---|
| T-01 | M1 | Blender proxy and separate throne; constraints evaluated; export and reload GLB; body+prop motion plays. |
| T-02 | M1 | Grip contact and foot plant measured across frames; no major proxy clipping; frame 0/last pose compatible. |
| T-03 | M1/M2 | Impact marker once at 0.5x, 1x, 2x and simulated dropped delta; no duplicate on reset. |
| T-04 | M2 | Intact victim replaced with correctly aligned fragments at hit; physics debris settle and cleanup. |
| T-05 | M2 | Camera orbit proves real 3D; shot shows contact, no occlusion; mute and pause work. |
| T-06 | M2 | Run demo 20 consecutive times; no stale callbacks, body/scene leak trends, or wrong pose. Record counts/memory where available. |
| T-07 | M3 | Standard start FEN; valid selection; illegal moves rejected; pinned piece and check evade tested. |
| T-08 | M3 | Both castling sides/colors, restrictions when in/through check, rook pose reconciled. |
| T-09 | M3 | En passant capture square different from destination; target removed; expiration handled by engine. |
| T-10 | M3 | Four promotion choices for both sides, capture promotion; cancel selection without commit. |
| T-11 | M3 | Checkmate, stalemate, insufficient material, repetition, 50-move casual draw policy; checkmate precedence. |
| T-12 | M3 | Move/skip/restart during each phase, pause/resume, tab hidden, render failure; exactly-once history, snapshot/scene equality. |
| T-13 | M3 | Six attacker types × five capturable types, short/long path, diagonal, edge/corner, crowding; use legal generated fixtures. |
| T-14 | M3 | Knight blocked intermediate squares can jump with clearance; target square legal, landing exact. |
| T-15 | M3 | Asset loading error/clip missing, deterministic fallback; no invalid move or soft lock. |
| T-16 | M3 | Full board performance, capture stress, repeated load/reset, high/low settings; record environment and metrics. |
| T-17 | M4 | Stockfish worker response late/illegal/error; discard stale and validate moves; UI responsive. |
| T-18 | M4 | Save/reload with repetition history, bad version/corrupt save handling, correct last committed state. |
| T-19 | M2/M4 | Provenance/license audit: required source files, credits/permissions, no unauthorized release assets. |

Chess validation must include unit fixtures and integration tests; use engine as legality oracle, not hand-coded simplified moves. For tests requiring a specific position, use verified FEN fixtures with both kings and a legal move. Check status and scene identity per piece, not just piece count.

### 12.2. Asset quality review rubric

Chủ dự án xem mẫu sản xuất ở tốc độ thường và chậm, từ phía trước, bên cạnh, góc 3/4 và góc chơi. Chấm từ 1 đến 5 cho từng mặt gồm hình dáng và khả năng nhận diện, bề mặt và vật liệu, tư thế và tiếp xúc, sức nặng và nhịp, độ liền mạch, va chạm với mục tiêu và chất lượng điện ảnh tổng thể. Mức tối thiểu 4/5 cho từng mặt là đề xuất. Chủ dự án sẽ chốt ngưỡng sau khi xem mẫu M2. Ghi ảnh hoặc mốc thời gian minh họa từng lỗi. Khi ghi lỗi, phân biệt sai lệch so với nguồn tham chiếu và lỗi triển khai. Điểm nghệ thuật là đánh giá của chủ dự án. Các phép thử `MUST` phải đạt, các lỗi nghiêm trọng hoặc mức cao phải được xử lý trước nghiệm thu. [ADR-002](decisions/baseline.md#adr-002)

Defect levels: Critical = wrong chess state, crash, credential/licensing violation; High = unusable animation, missed/duplicate impact, major clipping, invalid prop/pose, missing required asset; Medium = noticeable but nonblocking visual issue; Low = minor polish. Must fix critical/high before milestone signoff. Medium may be deferred explicitly with reason/owner approval.

### 12.3. Required evidence per milestone

- Actual source files/scripts and runtime artifact hashes/version.
- Test command, status, pass/fail/skipped count, environment; report non-executed tests explicitly.
- Rendered stills, contact frames, short MP4 preview (preview only), browser demo link/path if local.
- Motion metric samples, performance logs and screenshots where relevant.
- Defect log with severity, reproduction, fixed/remaining state.
- Cost/provenance/license summary and owner approval checkpoint.

## 13. Milestones and definition of done

| Milestone | Work scope | Deliverables | Gate |
|---|---|---|---|
| M0 — Foundation | Env verification, SPEC/AGENTS, repo, tool capability/cost check | environment report, ADR baseline, smoke test evidence | Local pipeline feasible; no paid tasks; blockers reported |
| M1 — Technical feasibility | Proxy queen, throne, knight, rig, two-hand IK, contact, baked GLB, runtime markers | `.blend`, scripts, test GLB + manifest, basic web lab, preview/report | DEMO-01–03, ANIM/UX M1, T-01–03 pass; owner approves production |
| M2 — Cinematic vertical slice | AI-generated approved character/prop, retarget, capture, fracture, camera/audio, UX reset | Production-candidate queen and knight, realtime demo, evidence | M2 MUST tests + owner art rubric; no critical/high defects |
| M3 — Playable MVP | Chess engine, 6 archetypes, 32 instances, capture system and special moves | Offline hot-seat game, test suite, assets/manifests | GAME/ANIM/PHYS/UX MUST M3 and T-07–16 pass |
| M4 — Release candidate | Environment, AI opponent, persistence, optimization, accessibility, variants | Build, release checklist, licenses, benchmark | Owner-approved M4 scope and release-quality gates |
| M5 — Extensions | Voice/online/replay/mobile etc | Separate spec and implementation | Separate approval, no implicit commitments |

Lịch thực hiện và dự toán tổng chi phí còn mở. Ước tính 35–84 ngày công cho hoạt ảnh trong trao đổi ban đầu chỉ mang tính minh họa. Độ khó của rig và tương tác đạo cụ phụ thuộc mẫu thực tế. Quyền sử dụng credit trong sản xuất theo ADR-004. Ưu tiên hoàn thành cảnh hậu ăn mã có thể tái lập trước khi nhân rộng sang sáu quân. Nghiệm thu M1/M2 cần kiểm chứng chuyển động thực, đồng thời sản phẩm phải bảo đảm luật cờ.

## 14. Risk register and decision log

| Risk | Likelihood / impact (initial) | Mitigation / trigger |
|---|---|---|
| RISK-01 AI generates fused seated statue | High/High | Independent queen body + throne; A-pose, retopo; reject before paid rig |
| RISK-02 Robe obscures limbs / auto rig fails | High/High | Rig check, scripted/custom rig, separate geometry, pose test |
| RISK-03 Motion lacks contact or weight | High/High | Proxy first, IK, prop controller, keyframe polish, rubric |
| RISK-04 Rider+horse unsupported by one-click pipeline | High/High | Separate rigs, shared root, scripted locomotion; defer complex attacks until proven |
| RISK-05 Blender constraint not exported correctly | Med/High | Bake evaluated transforms, sample in browser; compare contact frames |
| RISK-06 Capture animation intersects neighbors | High/High | Staging queries, reach metadata, alternate capture variants, fallback |
| RISK-07 Fracture geometry doesn't match victim pose | Med/High | Pose-specific fracture, reconstruct test, impact sampling |
| RISK-08 Frame drops or physics desync | Med/High | Fixed step, one clock, marker idempotency, reconcile, perf budget |
| RISK-09 Tốn credit mà mẫu chưa cải thiện hoặc tệp tạm hết hạn | High/Med | So sánh từng lần thử với lỗi cần sửa, ghi chi phí thực tế, tải bản gốc và lưu phiên bản theo ADR-004. |
| RISK-10 Copyright/license restriction | Med/High | Historical-inspired original assets, provenance and release audit |
| RISK-11 MCP addon/security/dependency changes | Med/High | Localhost, permissions, audit, version pins, CLI fallback |
| RISK-12 Scope creep into multiplayer or cinematic environment before core works | High/High | Milestone gates, ADR, defer optional features |

Quyết định của chủ dự án, phạm vi đã duyệt, phần còn mở và bằng chứng nằm tại từng mục trong [sổ ADR](decisions/baseline.md). Dùng mã dưới đây để tra cứu.

| Hồ sơ | Phạm vi quyết định |
| --- | --- |
| [ADR-001](decisions/baseline.md#adr-001) | Nền tảng và công nghệ web |
| [ADR-002](decisions/baseline.md#adr-002) | Hướng mỹ thuật của hậu và mã |
| [ADR-003](decisions/baseline.md#adr-003) | Tên nội bộ, thương hiệu và phát hành |
| [ADR-004](decisions/baseline.md#adr-004) | Công cụ sản xuất, credit và số lần thử |
| [ADR-005](decisions/baseline.md#adr-005) | Phạm vi chuyển động đã duyệt của từng quân |
| [ADR-006](decisions/baseline.md#adr-006) | Chính sách hòa của MVP |
| [ADR-007](decisions/baseline.md#adr-007) | Nền tảng hỗ trợ và ngôn ngữ giao diện |
| [ADR-008](decisions/baseline.md#adr-008) | Ngân sách tải, bộ nhớ và LOD |
| [ADR-009](decisions/baseline.md#adr-009) | Bối cảnh và các chế độ mở rộng |
| [ADR-010](decisions/baseline.md#adr-010) | Tham chiếu và chuyển động hậu dùng ngai |

## 15. Licensing, ethics and security

- Harry Potter, Hogwarts and related film/game artwork are reference context, not licensed assets by default. For public or commercial release use original branding and original/cleared artwork and audio. Historical designs can inspire; individual museum scan/photo files may have separate terms.
- British Museum queen scan example uses CC BY-NC-SA [R12]. Do not treat as commercial-use cleared; check each asset, derivative terms and attribution before using, including AI inputs and outputs. Keep research references out of public runtime/build unless rights allow.
- Stockfish is GPLv3 [R13]; if distributed, meet applicable notices and corresponding source obligations for chosen build. Review integration/distribution terms rather than assuming all dependencies have permissive licenses.
- Provider ToS, commercial rights, generated asset provenance, consent for mocap/reference videos and data transfer should be reviewed before production. Do not use real ivory material; digital visual imitation only.
- Giữ thông tin xác thực trong môi trường cục bộ hoặc cơ chế xác thực của nhà cung cấp. Loại thông tin bí mật khỏi Git và log. MCP dùng quyền tối thiểu, Blender mặc định kết nối cục bộ. Quyền sử dụng công cụ và credit trong sản xuất theo ADR-004.

## 16. Brief khởi tạo M0 (lưu để đối chiếu lịch sử)

Brief ban đầu giới hạn M0 ở việc kiểm kê Git, Node, Blender, Python và MCP, dựng khung repository, lập ADR và kế hoạch thử M1. Nhóm thực hiện chạy smoke cục bộ miễn phí, ghi lệnh, kết quả, lỗi, phần chưa thử và bàn giao cho chủ dự án. M1 kế tiếp chứng minh tương tác hai tay với ngai, hoạt ảnh GLB đã bake, marker va chạm và phát lại trên trình duyệt. [Kết quả M0](validation/M0.md) · [Nghiệm thu M1](validation/M1.md)

## 17. Sources & reference verification

Sources consulted for the spec's reference facts and technical capabilities; not all tools have been run locally. Exact versions and access tiers must be verified at M0.

- [R01] Harry Potter, official clip: *Christmas Preparations at Hogwarts* — https://www.youtube.com/watch?v=nwujZ8M_tDo
- [R02] The Metropolitan Museum of Art, *Under Their Spell* — https://www.metmuseum.org/exhibitions/listings/2011/the-game-of-kings-medieval-ivory-chessmen-from-the-isle-of-lewis/exhibition-blog/game-of-kings/blog/under-their-spell
- [R03] The Met, *The Game of Kings: Medieval Ivory Chessmen from the Isle of Lewis* — https://www.metmuseum.org/exhibitions/listings/2011/the-game-of-kings-medieval-ivory-chessmen-from-the-isle-of-lewis
- [R04] Meshy Rigging API — https://docs.meshy.ai/en/api/rigging
- [R05] Meshy Text to Motion API v2 — https://docs.meshy.ai/en/api/v2/text-to-motion
- [R06] Meshy Animation API v2 — https://docs.meshy.ai/en/api/v2/animation
- [R07] Meshy Remote MCP — https://docs.meshy.ai/en/api/remote-mcp
- [R08] Blender glTF 2.0 export — https://docs.blender.org/manual/en/latest/addons/scene_gltf2.html
- [R09] Three.js Animation System — https://threejs.org/manual/pages/animation-system.html ; AnimationMixer — https://threejs.org/docs/pages/AnimationMixer.html ; SkeletonUtils — https://threejs.org/docs/pages/module-SkeletonUtils.html
- [R10] Rapier Rigid Bodies — https://www.rapier.rs/docs/user_guides/javascript/rigid_bodies/ ; Scene Queries — https://rapier.rs/docs/user_guides/javascript/scene_queries/
- [R11] chess.js — https://github.com/jhlywa/chess.js ; npm docs — https://www.npmjs.com/package/chess.js
- [R12] British Museum queen scan, license example — https://sketchfab.com/3d-models/a-queen-from-the-lewis-chessmen-af096aa7ca934f84b6d64c89a8e312d4
- [R13] Stockfish official repository — https://github.com/official-stockfish/Stockfish
- Additional implementation references (verify availability/version at M0): https://r3f.docs.pmnd.rs/ ; https://github.com/ahujasid/mcp-for-blender ; https://www.blender.org/ ; https://cascadeur.com/ ; https://www.tripo3d.ai/ ; https://www.deepmotion.com/

---

**Kết thúc đặc tả v0.1.1.** M0 và proxy M1 đã được chủ dự án nghiệm thu. Phạm vi M2 đang thực hiện và các quyết định còn mở được ghi trong [sổ ADR](decisions/baseline.md).
