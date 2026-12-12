# M3B R5c và mẫu R6 · Gấu áo, yên và bàn đạp

Chủ dự án duyệt R5b và cho phép nối gấu rồi chuyển ngay sang hạng mục kế tiếp. Codex thiết kế, thực hiện, kiểm thử và tự rà soát trên nhánh feat/m3b-hem-saddle từ 2929250, theo SPEC §6.3, §6.6, §11–12, PIPE-03/07/08. Chưa có rà soát độc lập. Chờ chủ dự án duyệt mẫu R6 theo N01–N03 và đặc tả M3A. Chưa thay runtime, chưa tạo rig hoặc đặt Kỵ sĩ lên ngựa.

## Bằng chứng

Mở README.md và review.png trong D:\Wizard's Chess\validation\latest\m3b-r5c và m3b-r6. Mỗi thư mục có SHA256SUMS.txt, source-integrity.json và logs/audit.log. Mẫu R6 có thêm sections.png, boots.json và fit.json. So sánh 1.968 đầu vào trước và sau cả hai lượt, dùng chung mốc đầu. Không có thay đổi. Đối chiếu thêm bản nghỉ ngựa, lưới giày R4 và đầu vào áo R5b. Chỉ lưu các tệp làm việc ngoài Git.

Gấu ngoài thấp hơn mép thấp nhất áo trong 0,60 mm. So tọa độ vùng trên với R5b và mở lại cảnh kiểm tra lưới R4. Một nếp Vua tự cắt được sửa cục bộ. Các phép thử vén và quét tay đạt ở bên vén hết. Chưa đánh giá giãn họa tiết gấu. GLB áo chỉ kiểm hình học, dùng pháp tuyến mượt cho áo Tượng, bỏ ảnh và UV.

Mẫu ngựa dùng đường tách suy ra. Đã sửa lỗi giao ở mặt dưới bằng tìm nghiệm trên từng cạnh và điều chỉnh đầu dây tránh xuyên vai yên. Khe theo Z ở tâm khoảng 0,1 mm. Còn các cặp tiếp xúc tại viền chung. Mặt dưới mới và độ nổi trang trí cần xem xét. Vòng bàn đạp rời, giày R4 qua 22 vị trí mỗi bên. Đầu dây còn khe nhỏ, chưa gắn cơ học. Chưa tách yếm, chưa thử động học chân ngựa hoặc xác nhận độ dài dây theo tư thế cưỡi. Hai khiên và các nhóm về sau nằm ngoài mẫu này.

## Tái lập

PowerShell từ gốc nhánh, dùng dữ liệu M3A, M3B, R4, R5b, các thư mục nguồn và web-preview đã cài. Chọn tên đầu ra mới.

```powershell
.\blender\scripts\m3b\repeat_geometry.ps1 -Repo "D:\Wizard's Chess" -Task hem -RunName m3b-r5c-repeat
.\blender\scripts\m3b\repeat_geometry.ps1 -Repo "D:\Wizard's Chess" -Task saddle -RunName m3b-r6-repeat
```

Đã chạy các bước riêng. Chưa chạy lại bằng hai lệnh bao. Kiểm cú pháp PowerShell, Python, Node, diff và liên kết bằng chứng. Blender 5.3.0 bản 02f0899d78e3 chạy nền với --disable-autoexec. Dùng Python 3.14.2, NumPy 2.4.4, Pillow 12.2.0, Node 24.22.3, Chrome, Three.js và glTF Validator cục bộ. Cảnh báo Material.use_nodes khi xuất GLB áo liên quan Blender 6.0. Không phát sinh phí. Không chạy bộ kiểm thử trò chơi vì không thay đổi trò chơi.
