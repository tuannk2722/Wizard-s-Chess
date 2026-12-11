# M3A · Khớp kích thước và khảo sát hình học chức năng

Task do chủ dự án giao trực tiếp theo SPEC §6.3, §6.6, §11–12 và PIPE‑03/07/08. Codex phụ trách phép đo, tài liệu, QA và tự rà soát. Chủ dự án duyệt các đề xuất scale và vùng tái dựng trước khi mở M3B.

Bộ bàn giao cục bộ nằm trong `D:\Wizard's Chess\validation\latest\m3a\README.md`. Hồ sơ có báo cáo tỷ lệ, manifest scale, ma trận giao diện, kiểm kê khoang, kế hoạch và đặc tả, ảnh chú thích, hai bộ log Blender và 20 scene baseline. Dữ liệu có scan nghiên cứu cùng các file mesh dung lượng lớn, lưu theo quy ước thư mục scratch của dự án.

Hai thư mục nguồn đi kèm là `D:\Wizard's Chess Assets` gồm 30 nguồn RAW, các master rest và scene lắp thử, cùng `D:\Wizard's Chess 3d` chứa sáu scan Lewis địa phương. Các master đọc là Blender 503.31. Dùng 5.3.0 để lưu baseline và đo, kiểm chéo với 4.5.9 LTS trên mẫu chỉ đọc. Tốt theo hiện vật 59 mm làm mốc tuyệt đối. Kết quả ghi scale riêng, giữ rest geometry trong các scene baseline.

[Script chạy lại](../../blender/scripts/m3a/reproduce.ps1) sử dụng PowerShell, Blender headless, NumPy và Pillow. Chạy từ thư mục dự án chính với các tham số chỉ đường dẫn nguồn và thư mục đầu ra mới dưới `validation/latest/`.

Ghi công, giới hạn hình học và SHA‑256 của dữ liệu đầu vào được lưu cùng hồ sơ cục bộ. Cổng M3A dừng ở báo cáo, ảnh, scene baseline và đề xuất tái dựng. Nghiệm thu phương án chức năng và nghệ thuật chờ chủ dự án.
