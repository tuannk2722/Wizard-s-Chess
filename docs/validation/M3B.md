# M3B · Đợt 1–2 · Mẫu hình học chức năng

## Phạm vi và bàn giao

Chủ dự án duyệt kế hoạch M3A qua yêu cầu trực tiếp. Phạm vi tới lần duyệt hình đầu tiên gồm 20 bản rest theo tỷ lệ đã duyệt, một chân Hậu và đoạn miệng bao Vua trong scene cờ. Căn cứ SPEC §6.3, §6.6, §11–12 và PIPE-03/07/08. Codex thiết kế, triển khai, QA và tự rà soát. Chủ dự án quyết định duyệt hình. Không dùng credit dịch vụ tạo tài nguyên, không tái tạo asset, giữ nguyên nguồn và quyền sử dụng.

## Bằng chứng

Mở `D:\Wizard's Chess\validation\latest\m3b\README.md` trên máy dự án. Hai bảng ảnh kèm ảnh cắt, scene Blender, số đo, GLB tạm, báo cáo trình duyệt, SHA-256 và nhật ký nằm cùng thư mục. [Script tái lập](../../blender/scripts/m3b/reproduce.ps1) nhận đường dẫn repo chính, thư mục đầu ra mới và Blender 5.3.0. Dùng NumPy và Pillow ngoài Blender cho báo cáo, các gói đã cài của web-preview cho smoke test nội bộ.

Cả hai mẫu qua phép kiểm cục bộ. Mẫu Hậu có một chân liền từ giày tới hông, khe đo nhỏ nhất 0,496 mm. Mẫu Vua có đoạn thử 8,60 mm, kiểm cữ đến 8,00 mm. Kiểm tra lại mesh, UV, ảnh nhúng của 20 bản rest và 1.968 tệp đầu vào. Không xuất sang thư mục runtime.

## Điểm chờ duyệt

Theo đợt 2 của kế hoạch, cần chủ dự án xem đáy, sườn và đường gấu Hậu, cùng lòng và vỏ ngoài của mẫu Vua trước khi mở rộng. Chưa kiểm tra hai chân kết hợp, dáng ngồi hoặc toàn bộ đường lắp. Đợt 3–6 chưa thực hiện.
