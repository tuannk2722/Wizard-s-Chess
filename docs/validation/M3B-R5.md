# M3B R5 · Áo choàng Vua và áo lễ Tượng

Chủ dự án duyệt R4 và chọn giữ tay Tượng dưới áo khi nghỉ, chỉ vén vạt khi đưa tay ra. Codex phụ trách phương án kỹ thuật, thực hiện, QA và tự rà soát trên nhánh `feat/m3b-mantles` từ `ddd1873`. Phạm vi gồm K01, B01 của M3A, SPEC §6.3, §6.6, §11–12 và PIPE-03/07/08. Đang chờ chủ dự án duyệt hình dáng R5. Chưa có đánh giá độc lập.

## Duyệt hình

Mở `D:\Wizard's Chess\validation\latest\m3b-r5\review.png` và `README.md`. Hai tệp `king_cloak.blend` và `bishop_cope.blend` là bản thử áo trên các bản sao đứng trung tính R4. Để thử từng vạt, chọn `bishop_cope` rồi vào Object Data Properties → Shape Keys. Đặt Value của `Lift.L` hoặc `Lift.R` từ 0 đến 1 theo bên trái hoặc phải của nhân vật. Cả hai bằng 0 khi mở tệp. Vén trước khi đưa tay ra, thu tay trước khi hạ vạt. Chỉ có điều khiển vạt thủ công.

Cả hai áo có sẵn mặt trong và ngoài. Kế thừa hệ số M3B so với M2 là 1,00 cho Vua và 1,04 cho Tượng. Đặt áo chưa chỉnh ở độ dời XYZ lần lượt `(0, 4, 94.8)` và `(0, 4.5, 73.6)` mm. Dùng các tiết diện elip thay đổi theo chiều cao, nội suy PCHIP để điều chỉnh cả hai mặt vải. Hạ mép cổ phía trước và nới vai. Ở Vua, đưa vạt về sau tay và dịch chuyển lõi bốn khóa áo để bảo toàn hình khắc. Ở Tượng, dành chỗ cho bàn tay bên trong, không xẻ vạt. Tạo hai biến thể hình dạng cộng độc lập. Vùng nếp tự cắt được làm mượt cục bộ ở 80 đỉnh không gian của Vua và 27 đỉnh của Tượng. Độ dịch lớn nhất riêng bước làm mượt lần lượt 0,284 và 0,050 mm khi làm tròn lên.

## Kiểm chứng

Mở lại cảnh bằng Blender, kiểm tra bmesh, so chính xác đỉnh, tam giác và UV đang dùng của bốn lưới R4 trên mỗi quân. Mặt và UV của áo được giữ nguyên. Áo Tượng vốn chưa có UV. 153.962 cạnh biên theo chỉ số trên áo Vua vẫn trùng thành cặp trong không gian. Chỉ ghép tọa độ khi phân tích. Hai áo không có cạnh lẻ sau phép đối chiếu này. Hình học thay đổi có thể làm họa tiết co giãn dù giữ nguyên tọa độ UV. Chưa nghiệm thu chất liệu.

BVH phát hiện 24.589 cặp tam giác giao nhau giữa áo và R4 ở Vua, 30.924 ở Tượng khi chỉ đặt áo theo mốc. Sau chỉnh, kết quả là 0 ở tư thế nghỉ và các trạng thái Tượng vén trái, phải, cả hai nửa mức và cả hai toàn phần. Kiểm tra tự cắt giữa các tam giác không chung đỉnh cho kết quả 0 khi nghỉ và khi vén đồng thời theo bước 25%. Khoảng hở nhỏ nhất trong mẫu ở vai là 0,594 mm và 0,703 mm. Các con số này chỉ áp dụng cho mẫu đã đo.

Đo tia trước mặt cho thấy hai tay Vua để hở và cả 545 điểm trên mỗi bàn tay Tượng đều được che khi nghỉ. Vén một bên để lộ đúng cả 545 điểm bên đó. Quét các mẫu bàn tay và ống tay quanh khuỷu theo đoạn 5° đến 60° cho thấy cần mở vạt tương ứng trước. Chưa kiểm chứng chuyển động liên tục, mô phỏng vải, ngồi hoặc tương tác đạo cụ. Chưa làm rig, hoạt ảnh, lắp ráp cuối hoặc thay master.

## Tái lập

Chạy từ thư mục gốc của nhánh. Dự án chính cần có dữ liệu M3A, M3B, M3B R4, thư mục nguồn liền kề và các gói web-preview đã cài. Dùng tên thư mục mới cho mỗi lượt. Xem [quy trình tái lập](../../blender/scripts/m3b/mantles/reproduce.ps1).

```powershell
.\blender\scripts\m3b\mantles\reproduce.ps1 -Repo "D:\Wizard's Chess" -RunName m3b-r5-repeat
```

Đã chạy các bước riêng, kiểm tra cú pháp Python, PowerShell, Node và diff. Chưa chạy liền mạch bằng lệnh bao trên. Blender 5.3.0 bản 02f0899d78e3 chạy nền với `--factory-startup --disable-autoexec --python-exit-code 1`. Dùng Python 3.14.2, NumPy 2.4.4, SciPy 1.17.1, Pillow 12.2.0, Node 24.22.3, Chrome, Three.js và glTF Validator 2.0.0-dev.3.10 cục bộ. Không phát sinh phí. SHA-256 của 1.968 đầu vào, hai áo gốc M3B và 156 tệp R4 đều khớp. Tệp SHA256SUMS.txt trong bộ bằng chứng ghi mã băm đầu ra.

Ở lượt đầu, khóa áo bị kéo dãn, cổ Tượng cao và một vài nếp tự cắt. Đã hiệu chỉnh và đo lại. Khi Chrome đóng trang lúc tải GLB lớn, đã làm mượt pháp tuyến áo Tượng chỉ trong bản GLB và chia dữ liệu thành phần 8 MiB khi tải để kiểm tra. Cả hai bản đều qua kiểm tra, số tam giác khớp với Blender, hai điều khiển vén được giữ. GLB kiểm hình học dùng vật liệu trung tính, bỏ ảnh, UV và hoạt ảnh. Cảnh báo Material.use_nodes liên quan Blender 6.0 khi xuất bản xem thử. Không chạy kiểm thử trò chơi vì không thay runtime.

Chủ dự án cần xem độ mở vai, đường rủ sau cánh tay và bốn khóa áo Vua, độ cao cổ cùng nếp vén từng vạt Tượng. Dừng tại R5.
