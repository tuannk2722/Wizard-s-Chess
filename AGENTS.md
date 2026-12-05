# Làm việc trong Wizard Chess Lab

Đọc toàn bộ [docs/SPEC.md](docs/SPEC.md) trước khi triển khai. Tài liệu này quy định hành vi sản phẩm, hợp đồng kỹ thuật (technical contracts), quy trình sản xuất tài nguyên (asset), hồ sơ bằng chứng và tiêu chí nghiệm thu. Kiểm tra cây thư mục làm việc (worktree) và các hướng dẫn cục bộ trước khi chỉnh sửa mã nguồn.

Chỉ thực hiện công việc trong phạm vi milestone đã được chủ dự án cấp phép. Các yêu cầu `P0` áp dụng tại đúng milestone được chỉ định. Giữ nguyên mức ưu tiên đã công bố đối với `P1`, `P2`, các quyết định đề xuất (`Proposed`) và các mục chưa chốt (`TBD`). Mọi thay đổi về phạm vi, công nghệ lõi, chính sách chi phí, giấy phép hoặc tiêu chí nghiệm thu phải được ghi nhận trong một hồ sơ ADR và được chủ dự án phê duyệt. Dừng lại tại mỗi cổng nghiệm thu (gate).

Giữ cho luật cờ vua luôn có thẩm quyền cao hơn phần trình diễn (presentation). Đối với tài nguyên, phải bảo toàn tệp gốc, ghi nhận hồ sơ nguồn gốc (provenance), kiểm tra trực tiếp các bản xem trước thực tế và đẩy (promote) các tệp xuất đã xác thực sang thư mục dùng cho runtime bằng script. Giữ các tư liệu nghiên cứu và thông tin xác thực bí mật (credentials) nằm ngoài bản build và Git. Sử dụng các script Blender CLI cục bộ với chế độ tắt tự động thực thi (`--disable-autoexec`). Kiểm toán kỹ mọi add-on tùy chọn trước khi bật trên máy cục bộ. Trong phạm vi công việc đã giao, chủ dự án cho phép Codex chọn công cụ theo chất lượng, sử dụng credit và thử lại theo nhu cầu. Quyền này bao gồm kiểm tra tương thích có phí. Ghi nhận sử dụng thực tế theo [ADR-004](docs/decisions/baseline.md#adr-004).

Giữ các thay đổi tập trung đúng trọng tâm. Kiểm tra kỹ diff và chạy các bài kiểm thử liên quan đã được tài liệu hóa. Ghi chép đầy đủ lệnh đã chạy, phiên bản, lỗi phát sinh, các bước kiểm tra bị bỏ qua, mã băm (hash) của tạo tác và kết quả thực tế. Bước rà soát và phê duyệt của chủ dự án là một bước tách biệt.

## Phân vai và bàn giao task

Áp dụng [quy trình làm việc](docs/workflow.md) cho mỗi task. Gắn brief với mục SPEC và milestone, chỉ định rõ người hoặc agent phụ trách yêu cầu, kỹ thuật, thực hiện, QA và review. Một người có thể kiêm vai. Ghi đúng ai đã thực hiện từng bước và ai còn chờ rà soát.

Dùng skill dự án [chess-task](.agents/skills/chess-task/SKILL.md) khi chuẩn bị, thực hiện hoặc bàn giao task. Làm việc trên nhánh ngắn hạn, kiểm tra diff so với nhánh gốc, rồi liên kết bằng chứng với PR. Dùng plugin GitHub cho issue, PR và trạng thái CI trong phạm vi được giao. Khi cần review độc lập bằng Codex, có thể giao diff cho vai trò `chess_reviewer`. Chủ dự án quyết định nghiệm thu milestone và thay đổi chính sách chi phí.

## Quy tắc ngôn ngữ tài liệu hệ thống

Tất cả tài liệu hệ thống (`README.md`, `AGENTS.md`, `docs/SPEC.md`, các hồ sơ ADR trong `docs/decisions/`, các báo cáo và kế hoạch kiểm thử trong `docs/validation/`) phải được viết và cập nhật bằng tiếng Việt. Giữ nguyên bằng tiếng Anh đối với các định danh kỹ thuật (identifiers), tên tệp/đường dẫn, lệnh CLI, mã yêu cầu/bài thử (`GAME-01`, `PIPE-01`, `T-01`, `ADR-001`...), từ khóa mức độ ưu tiên (`MUST`, `SHOULD`, `MAY`, `P0`, `P1`, `P2`, `TBD`), hợp đồng dữ liệu (TypeScript/JSON schema) và giá trị kỹ thuật (FEN, UCI, SAN, SHA-256).
