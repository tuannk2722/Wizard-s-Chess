# Wizard Chess Lab

Bộ mô hình hiện tại gồm sáu loại quân trên bàn 60 mm. Xem [hướng dẫn và kết quả M3B](docs/validation/M3B.md). Bộ nguồn cục bộ nằm tại `assets/processed/m3b-final/`, ngoài Git. Mở `board-player/player.html` trong thư mục đó để xem bàn, hoặc mở một tệp trong `centered/` để xem điểm xoay.

- [Đặc tả sản phẩm](docs/SPEC.md) và [quyết định kỹ thuật](docs/decisions/baseline.md)
- [Quy trình làm việc](docs/workflow.md)
- [Kiểm thử hồi quy M0–M2](docs/validation/Lab.md)

## Xem và kiểm tra lab M1

Để xem cảnh ở góc quay của M2, chọn **Giao đấu** trong menu **Góc nhìn**. Camera chuyển tới góc chéo ngang bàn trong 0,45 giây. Kéo chuột để tự xoay hoặc nhấn **Đặt lại camera** để trở về góc nghiêng. [Góc máy CAM-02](docs/validation/Lab.md#m2)

Trong `web-preview/`, chạy `npm ci --ignore-scripts --no-fund`, `npm run build` và `npm run dev`. Mở `/lab.html` trên URL loopback của Vite. Nhấn **Phát** để xem hậu rời ngai ở d6. **Tạm dừng** giữ tư thế hiện tại, **Tiếp tục** phát tiếp từ đó. **Bỏ qua** đưa hậu đến tư thế nghỉ tại e5 và dọn mảnh vỡ. **Phát lại** bắt đầu lượt mới, còn **Đặt lại** khôi phục thế ban đầu. Kéo thanh khung hình tới 32 để kiểm tra điểm nắm hoặc 70 để xem tiếp xúc. Kéo chuột trên bàn để xoay, dùng con lăn để thu phóng.

Chạy `npm run smoke:m1` sau build để đối chiếu 121 tư thế trong Chrome, kiểm tra điều khiển và ghi ảnh/video vào `validation/latest/m1/`. Để dựng lại nguồn bằng Blender CLI, dùng lệnh PowerShell ở phần dưới và thay `blender/scripts/smoke_cube.py` bằng `blender/scripts/m1_proxy.py`. Script ghi scene, GLB, manifest và mẫu đo vào thư mục đích. [Hồ sơ nghiệm thu M1](docs/validation/Lab.md#m1)

## Chạy mẫu thử nghiệm M0

Từ thư mục gốc của kho lưu trữ (repository) trong PowerShell, sử dụng Node 24.22.3, npm 11.19.1, trình duyệt Chrome đã cài đặt và FFmpeg có trong `PATH`. Tệp scene nguồn kích thước nhỏ và tệp GLB đã qua xác thực đều được đóng gói sẵn. Trình duyệt tải toàn bộ các tệp thực thi (runtime) ở chế độ cục bộ.

```powershell
cd web-preview
npm ci --ignore-scripts --no-fund
npm run build
npm run smoke
npm run dev
```

Mở URL loopback do Vite in ra màn hình. Dừng máy chủ phát triển (dev server) bằng tổ hợp phím `Ctrl+C`. Lệnh `smoke` phục vụ bản build sản phẩm (production) trên một cổng loopback tạm thời, khởi chạy trình duyệt Chrome không giao diện (headless) ở chế độ cô lập, lưu ảnh tĩnh và video MP4 vào thư mục `validation/latest/`, kiểm tra phản hồi HTTP 404 rồi đóng cả máy chủ lẫn trình duyệt. Thiết lập biến `$env:CHROME_PATH` trỏ tới tệp thực thi Chrome đã cài đặt nếu đường dẫn khác mặc định. Bài kiểm thử trình duyệt yêu cầu bản dựng FFmpeg có hỗ trợ `libx264` để mã hóa MP4.

## Dựng lại mẫu thử nghiệm nguồn

Sử dụng Blender 4.5.9 LTS, bao gồm Python đi kèm và bộ xuất glTF tích hợp sẵn. Trên máy chủ đã được kiểm toán, bản dựng di động (portable) nằm trong thư mục `.local-tools`. Trên một máy mới, hãy giải nén tệp ZIP Windows x64 chính thức vào thư mục này sau khi đối chiếu mã SHA-256 với bản kê của nhà phát hành. Mã băm của tệp ZIP đã xác minh là `41da973b9bf95bb312cbeff4d1982feb13259b43c821686b9bafea4dfe5477cf`. [Kho lưu trữ phát hành Blender](https://download.blender.org/release/Blender4.5/)

Chạy lệnh từ thư mục gốc của kho lưu trữ. Sử dụng một thư mục đầu ra tạm (scratch output root) để giữ nguyên vẹn các bằng chứng đã được rà soát.

```powershell
$blenderExe = '.\.local-tools\blender-4.5.9-windows-x64\blender.exe'
& $blenderExe --background --factory-startup --disable-autoexec --python-exit-code 1 --python blender/scripts/smoke_cube.py -- validation/latest
Get-FileHash validation/latest/assets/game-ready/m0-smoke/cube.glb
```

Tham số cuối cùng là thư mục gốc đích. Dùng `.` để dựng lại mẫu thử nghiệm của kho lưu trữ trong `blender/scenes/` và `assets/game-ready/m0-smoke/`. Kịch bản (script) bắt đầu từ một scene trống, lưu và mở lại tệp `.blend`, sau đó xuất mesh ra định dạng GLB. Cả hai lệnh `npm run build` và `npm run dev` đều xác thực tệp GLB nguồn và đẩy (promote) tệp đó sang thư mục `public` được sinh tự động. Để khôi phục bản sao bị thiếu trong `public`, hãy chạy lại một trong hai lệnh trên. Nếu bước xác thực nguồn thất bại, cần sửa chữa hoặc tạo lại tệp nguồn. Luôn bảo toàn các tạo tác (artifact) đã rà soát trước đó trước khi thay thế chúng.

Xem cách dựng hậu và mã Lewis từ hai bản quét, mở lab M2 và đối chiếu mẫu ở [hồ sơ M2](docs/validation/Lab.md#m2).
