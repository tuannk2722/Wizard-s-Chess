# M3B R5b · Cổ, vai và lưng trên

Chủ dự án yêu cầu chỉnh R5 để hai áo tựa lên R4 và thu gọn áo lễ Tượng. Codex phụ trách kỹ thuật, tạo hình, kiểm thử và tự rà soát từ commit 6459918 trên nhánh fix/r5-shoulders. Phạm vi thuộc SPEC §6.3, §6.6, §11–12 và PIPE-03/07/08. Chưa có đánh giá độc lập. Đang chờ chủ dự án duyệt R5b.

## Phương án

Giữ nguyên thân R4, hai tay Tượng ở dưới áo và hai điều khiển vén thủ công. Tham khảo king.glb do chủ dự án chỉ định và ảnh M3A từ bản quét Tượng Lewis. Dùng các đường vai và độ mở mặt để định hướng. Phần khuất được suy ra từ hình học R4.

Đo mặt ngoài thân và mặt trong áo bằng các tia chéo theo 720 hướng. Điều chỉnh cả hai mặt của áo gốc theo trường khoảng cách này. Đo thêm theo trục Y bên dưới tóc và xử lý cục bộ những điểm quá gần. Ở Vua, khóa đi theo vải và có thể đổi nhẹ hình dáng khi ôm ngực. Điều chỉnh độ dày lưng và độ rủ phía sau do P10 theo Y ban đầu chỉ đạt 0,643 mm. Ở Tượng, thu bề ngang vùng vai, hạ cổ trước và nâng gấu khoảng 7 mm. Giữ một phần bề rộng ở cẳng tay để các ngón có chỗ bên trong. Bản thử đầu bị vướng ống tay khi vén nên đã mở dần vạt từ dưới vùng tỳ.

Đo từng bên vai, gáy, lưng trên, vùng trước ngực và dải rộng sau cổ bằng 600 điểm mỗi vùng. Với mỗi điểm, lấy vị trí trên R4 bằng tia hướng vào trong rồi tính khoảng cách ngắn nhất đến mặt áo. contact.json ghi min, P10, trung vị, P90 và max theo mm. Dùng trung vị để đánh giá mức tỳ điển hình, kèm phân bố để phát hiện ngoại lệ. Mục tiêu 0,05–0,2 mm áp dụng tại điểm tỳ. Nếp tóc và mép gập có thể vượt khoảng này. Chưa thể chứng nhận dung sai ở mọi điểm. Không có ràng buộc xương hay mô phỏng vải.

## Tái lập và kiểm tra

Xem D:\Wizard's Chess\validation\latest\m3b-r5b\README.md. Dùng PowerShell từ nhánh làm việc, cần các đầu vào M3A, M3B, R4 và R5, thư mục nguồn liền kề cùng gói web-preview đã cài.

```powershell
.\blender\scripts\m3b\mantles\reproduce.ps1 -Repo "D:\Wizard's Chess" -RunName m3b-r5b-repeat
```

Dùng Blender 5.3.0 bản 02f0899d78e3 chạy nền với --factory-startup --disable-autoexec --python-exit-code 1. Python 3.14.2, NumPy 2.4.4, SciPy 1.17.1, Pillow 12.2, Node 24.22.3, Chrome, Three.js và glTF Validator cục bộ. Các bước được chạy riêng. Đã tái sử dụng dữ liệu hình học R4 và trường hình dạng ban đầu của R5, chạy lại riêng Vua sau chỉnh độ dày. Chưa chạy toàn chuỗi bằng một lệnh. Cảnh báo Material.use_nodes liên quan Blender 6.0 trong bước xuất GLB xem thử. Không thay tài nguyên runtime, không chạy kiểm thử trò chơi, không phát sinh phí.

Kiểm SHA-256, mở lại Blender so đỉnh, mặt, UV của R4 và mặt, UV áo gốc, kiểm giao cắt, tia che tay, bề dày lưng và đường quét mẫu 5° đến 60°. Thử GLB hình học trong Chrome, so tam giác và hai điều khiển vén. Kiểm cú pháp Python, PowerShell và diff. Tạo hình chờ duyệt gồm cổ, đường vai, tỷ lệ áo Tượng, khóa áo Vua và các nếp vén.
