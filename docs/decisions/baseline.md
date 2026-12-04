# Cơ sở quyết định tại M0 (Decision Baseline)

Cả mười quyết định sản phẩm trong SPEC §14 hiện đều đang chờ chủ dự án rà soát. Thử nghiệm tại M0 chỉ vận dụng phần nhỏ nhất của `ADR-001` cần thiết để kiểm tra khả năng truyền tải tài nguyên (asset transport). Thử nghiệm này không xác lập bất kỳ phê duyệt nào về thương mại, bộ công nghệ sản xuất (production stack) hay mỹ thuật.

| Hồ sơ | Đề xuất và lý do | Quyết định vẫn cần chốt |
| --- | --- | --- |
| ADR-001 | Web desktop, React/TypeScript, R3F/Three và Vite. Đối với M0, Vite và `GLTFLoader` của Three kiểm thử trực tiếp tệp xuất thực tế với ít phụ thuộc nhất. Các script Blender chạy nền giúp tránh phải dựng một máy chủ tương tác. | Chủ dự án lựa chọn nền tảng và engine. Đánh giá tích hợp React/R3F trong phòng lab thử nghiệm proxy. |
| ADR-002 | Tượng điêu khắc để bàn kích thước nhỏ nguyên tác lấy cảm hứng từ bộ cờ Lewis. Ưu tiên cảnh hậu dùng ngai tấn công. | Phê duyệt cách diễn giải thị giác và các sai lệch chấp nhận được trong tiếp xúc (contact) và hồi phục tư thế (recovery). |
| ADR-003 | Sử dụng `Wizard Chess Lab` làm tên gọi nội bộ trong quá trình phát triển. | Quyết định thương hiệu công khai, định hướng phát hành và quyền sở hữu trí tuệ trước khi phân phối. |
| ADR-004 | Kiểm thử các mô hình proxy bằng `bpy` cục bộ. Meshy là nhà cung cấp sản xuất đầu tiên được đề xuất. | Phê duyệt nhà cung cấp, quyền sử dụng, dữ liệu đầu vào, tác vụ, hạn mức tín dụng (credit) và số lần thử lại cho phép trước khi gửi bất kỳ yêu cầu có tính phí nào. |
| ADR-005 | Kiểm thử cơ chế di chuyển giữ nguyên tư thế ngồi cho vua/hậu và kiểu di chuyển đặc trưng riêng cho các nguyên mẫu quân cờ khác. | Chọn phong cách di chuyển sau khi rà soát tiếp xúc, hình khối bóng (silhouette) và khoảng hở an toàn (clearance) trên proxy. |
| ADR-006 | Đề xuất áp dụng luật hòa tự động khi lặp lại thế cờ và luật 50 nước ở mức phổ thông (casual) cho M3. | Phê duyệt chính sách xử lý hòa trước khi triển khai các bài kiểm thử kết thúc ván đấu. |
| ADR-007 | Sử dụng máy chủ Windows/Chrome đã đo đạc thực tế để ghi nhận bằng chứng M0. Tiếng Anh và tiếng Việt là hai ngôn ngữ giao diện (UI) được đề xuất. | Xác định danh sách thiết bị, trình duyệt, độ phân giải và ngôn ngữ được hỗ trợ. |
| ADR-008 | Chia sẻ hình học (geometry) và vân bề mặt (texture), đồng thời cô lập hoạt ảnh thực thi (runtime animation) cho từng quân cờ. | Quyết định ngưỡng LOD và ngân sách tải tài nguyên sau khi có số liệu đo đạc từ M2/M3. |
| ADR-009 | Đề xuất bối cảnh phòng sinh hoạt chung trung cổ nguyên tác cho M4. Tài liệu tham chiếu trên bàn ăn trong phim nằm tại Đại Sảnh Đường (Great Hall). | Phê duyệt bối cảnh môi trường và các chế độ bổ sung ở giai đoạn sau một cách tách biệt. |
| ADR-010 | Cảnh dùng ngai tấn công đã được ghi nhận làm cơ sở cho đòn đánh đặc trưng. Quỹ đạo tay chính xác, nhịp khung hình (frame timing) và vị trí trên bàn cờ hiện chưa rõ. | Cung cấp tài liệu tham chiếu có mốc thời gian hợp pháp về mặt bản quyền nếu muốn đạt độ bám sát cao hơn. |

Bộ công cụ M0 chỉ ghim đúng các gói phụ thuộc mà nó sử dụng trong tệp khóa `npm` (lockfile). Điều này giúp duy trì một bản nền hoạt động ổn định để kiểm tra mà chưa cần chốt các tích hợp về logic cờ vua, vật lý hay nhà cung cấp AI cho các giai đoạn sau. Khối hình học cơ bản (primitive) không sử dụng dữ liệu mỹ thuật đầu vào từ bên ngoài. Gói lưu trữ Blender di động vẫn nằm ngoài phạm vi kiểm soát phiên bản (Git).
