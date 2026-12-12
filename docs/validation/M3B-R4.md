# M3B R4 · Vai, nách, ống tay và bàn tay

Chủ dự án duyệt tạo hình R3 và giao trực tiếp R4. Codex thực hiện thiết kế, dựng hình, kiểm thử và tự rà soát trên nhánh `feat/m3b-arms` từ `f82d59c`. Phạm vi thuộc SPEC §6.3, §6.6, §11–12 và PIPE-03/07/08. Chưa có đánh giá độc lập hoặc nghiệm thu R4 của chủ dự án.

## Kết quả và giới hạn

Dựng năm bản .blend trung tính từ bản sao R3. Mỗi bản có thân và hai tay liên tục, hai ống tay áo độc lập, vạt R2 giữ nguyên. Dùng mặt vải hai phía, mép cổ tay gập vào trong và đường nối trùng tọa độ với thân tại bắp tay. Phần áo sát vai vẫn thuộc thân. Đường nối cần được ràng buộc khi làm rig. Hậu giữ nguyên khe nách có sẵn. Bốn quân còn lại được nâng nếp nách cục bộ với giới hạn phía trên đai.

Do các ngón dính khác nhau, tái dựng cục bộ cả hai bàn tay của từng nhân vật từ cổ tay, kể cả những ngón đã tách một phần. Các số đo ngoài và mốc M3A định hướng vị trí. Dùng cùng một mẫu cấu trúc, điều chỉnh bề ngang, chiều dài, góc bàn tay, độ cong ngón và khoảng mở ngón cái theo quân. Hai bên có cùng tỷ lệ nội tại. Các đốt, khối cơ và vùng khuất là tạo hình suy ra. Vùng mới dùng vật liệu xem thử, chưa có UV sản xuất. Giữ UV gốc trên mặt còn nguyên, nội suy UV ở mép cắt. Không thay tài nguyên runtime hoặc dùng dịch vụ phát sinh phí.

## Tái lập và bằng chứng

Mở `D:\Wizard's Chess\validation\latest\m3b-r4\README.md` và `review.png`. Tệp Blend giữ vật liệu làm việc. GLB phục vụ kiểm tra hình học trong Chrome, không xuất ảnh, UV hoặc hoạt ảnh.

Dùng PowerShell từ thư mục gốc của nhánh với các thư mục m3a, m3b-r2 và m3b-r3 trong validation/latest. Cần bộ nguồn cùng gói web-preview cài sẵn trong dự án chính. [Script chạy lại](../../blender/scripts/m3b/arms/reproduce.ps1) dùng tên thư mục mới để bảo toàn bằng chứng.

```powershell
.\blender\scripts\m3b\arms\reproduce.ps1 -Repo "D:\Wizard's Chess" -RunName m3b-r4-repeat
```

Đã chạy từng bước của script, kiểm tra cú pháp PowerShell, Python, Node và diff. Chưa chạy lại toàn chuỗi qua một lệnh wrapper. Blender 5.3.0 bản 02f0899d78e3 chạy nền với `--disable-autoexec`. Dùng Python 3.14.2, NumPy 2.4.4, SciPy 1.17.1, scikit-image 0.26.0, Pillow 12.2.0, Node 24.22.3, Chrome và glTF Validator cục bộ. Không chạy bộ kiểm thử web runtime vì chỉ xuất bản kiểm tra trong thư mục scratch.

Kiểm đối chiếu R2 và R3 bằng SHA-256, mở lại bản lưu, so mặt và đỉnh, biên mở, chiều mặt, giao cắt BVH, UV và các lát cắt. Đối chiếu số tam giác trong trình duyệt khi hiện đầy đủ và khi ẩn cả vạt lẫn hai ống tay. Đo khe ở tư thế đứng và quét điểm theo cung quay xấp xỉ bằng các đoạn 5°. Phép thử khớp dùng cữ cứng ngoài vùng gập. Không thể suy ra biên độ hoạt động an toàn của rig hoặc khả năng nắm đạo cụ từ các mẫu rời.

Kết quả có năm vòng ngón riêng trên mỗi bàn tay, khe tay–áo tối thiểu theo mẫu 0,35 mm. Cữ quay cứng của Kỵ sĩ cho thấy vật liệu ống tay chạm vùng bắp tay trong đoạn 45–50° bên phải và 55–60° bên trái. Phép thử bổ sung uốn cả tay và vải quanh một cung phân bố trên đoạn 5,2 mm không phát hiện giao cắt ở 30°, 45°, 50°, 55° và 60°. Đây là phương án cho bước biến dạng sau này. Chỉ các bản sao số trong bộ nhớ được uốn.

Các lần thử đầu phát hiện nếp lõm ở đường nối, một chỗ tự cắt trên nách Tượng, phạm vi nâng nách lan tới eo, độ chính xác UV khác nhau giữa NumPy và Blender, cùng số tam giác bị loại ngoài khung WebGL. Đã sửa và đo lại. GLB tạm dùng Material.use_nodes trên Blender 5.3.0 nên có cảnh báo tương thích Blender 6.0. Chrome dùng vật liệu trung tính ở ảnh cận để dễ xem hình.

## Điểm chờ duyệt

Chủ dự án xem độ đầy của bắp tay, nếp nách, độ mở ống tay, chiều dài và độ cong từng ngón. Đặc biệt chú ý nách Tượng, tay áo rộng của Hậu và khuỷu Kỵ sĩ. Chưa làm R5, lắp ráp, tạo rig, mô phỏng vải hoặc thay thế master.
