---
name: chess-task
description: Lập brief và bàn giao task Wizard Chess từ yêu cầu hoặc GitHub issue sang nhánh, kiểm thử và PR có bằng chứng. Dùng khi triển khai hoặc chuẩn bị review một thay đổi trong repo này.
---

Đọc AGENTS.md và [quy trình dự án](../../../docs/workflow.md). Khi bắt đầu, lấy milestone, mục SPEC, vai trò thực tế và tiêu chí nghiệm thu từ issue hoặc yêu cầu trực tiếp. Nếu đã có brief, chỉ bổ sung phần còn thiếu. Với lỗi, tái hiện hành vi trước khi sửa nếu có thể.

Chọn bằng chứng theo đối tượng thay đổi. Với web, chạy các lệnh của README trong `web-preview`. Với Blender, xuất sang `validation/latest`, đối chiếu scene và GLB rồi mở bản xuất trong trình duyệt. Với tài liệu hoặc cấu hình, kiểm tra liên kết, cú pháp và đường sử dụng thực tế. Nhật ký QA ghi rõ đầu ra nào do người hoặc công cụ nào kiểm tra.

Khi bàn giao, dùng các mục trong [.github/pull_request_template.md](../../../.github/pull_request_template.md). Ghi commit đã kiểm tra, lệnh và kết quả, đường dẫn bằng chứng còn truy cập được và quyết định cần chủ dự án. Khi chỉ có một agent, ghi rõ tự rà soát. Chỉ ghi nhận review độc lập khi có phản hồi thực tế của người hoặc phiên review riêng.
