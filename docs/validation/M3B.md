# M3B · Bộ nguồn sáu quân ngày 18/12/2026

Chủ dự án duyệt chốt bộ nguồn trước retopology. Codex thực hiện kỹ thuật, kiểm thử và tự rà soát trên nhánh `chore/m3b-final` từ `ba0310f`, theo [SPEC](../SPEC.md) §6, §11–12. Không phát sinh credit. Chưa triển khai retopology, rig, hoạt ảnh hay tích hợp runtime. Chủ dự án quyết định mở giai đoạn tiếp.

## Mở đúng tệp

Bộ nguồn nằm ngoài Git ở `assets/processed/m3b-final/`. Khi chuyển máy, sao chép cả thư mục kèm `CONSOLIDATED-SHA256SUMS.txt`. SHA-256 của bảng kê là `7f6a25357390bc5a2bb7ad9c2aad29019532c00f5d911a12a82ca264533ca018`. Đã kiểm tra đủ 55/55 tệp.

| Thư mục | Cách dùng |
|---|---|
| `rest-masters/` | 16 tệp gồm thân nghỉ, áo, ngựa và đạo cụ. Lấy thân đứng để dựng lưới biến dạng. Dùng Tốt đã hàn kín. |
| `posed-targets/` | 7 cảnh đích. Lấy ngai từ Vua và Hậu, bao kiếm từ Vua. Giữ Tượng phép thuật và kiếm trong bao làm tư thế bổ sung. |
| `centered/` | Sáu cảnh đích trên bàn. Di chuyển cả cụm qua nút Root của từng quân. Tâm XY tính theo hộp bao của tư thế đã chốt, đáy Z = 0, đơn vị mét. Giữ tâm đó xuyên suốt chuyển động. |
| `lineup/` | Mở `lineup.png`, `footprint.png`, `sections.png` hoặc `lineup.blend` để so hình. Cảnh tĩnh dùng màu phân lớp. `preview.glb` là bản xem nhẹ. `manifest.json` ghi số đo, độ dịch và mã băm. |
| `board-player/` | Mở `player.html` ngoại tuyến, so hai góc nhìn trên bàn 60 mm ở khai cuộc và sau 9…Ba7. |
| `pawn/`, `originals/` | GLB Tốt đủ chi tiết, ảnh năm góc, kết quả đo và đầu vào dành cho `pawn.py`. |

## Kết quả

| Quân | Ngang × sâu × cao (mm) | Dư tới mép ô khi xoay (mm) | Lưu ý trước rig |
|---|---|---|---|
| Vua | 44,26 × 47,00 × 95,25 | 0,366 | Cho ống tay đi cùng khuỷu. Dùng trục riêng của cụm kiếm và bao. |
| Hậu | 44,58 × 45,35 × 83,12 | 2,434 | Nâng thân thẳng 3 mm chạm mép ngai. Phối hợp hông, gối và vạt áo. |
| Tượng | 54,21 × 40,66 × 97,00 | 1,830 | Mở ngón trước khi tách sách, kiểm tra hai vạt áo lễ. |
| Xe | 51,21 × 43,68 × 94,00 | 0,209 | Khiên dịch riêng 1 mm theo −Y chạm tay. Kiểm tra quai và cổ tay. |
| Mã | 39,97 × 55,00 × 87,02 | 2,311 | Ngựa đã thu gọn. Nâng riêng kỵ sĩ 1 mm chạm hai bàn đạp. Tách điều khiển chân, khung và dây. |
| Tốt | 33,96 × 23,51 × 59,00 | 12,460 | Một khối kín, 180.000 tam giác, đáy phẳng 320,25 mm². Giữ UV, texture cổ và số 126. Có thể chuyển động như vật rắn. |

Mở lại sáu bản có Root, kiểm tra chỉ số tam giác, số lớp UV, số nhóm đỉnh và từng tọa độ sau dịch. Sai số tối đa 0,000004 mm. Cảnh tổng hợp có 39 mesh và 25.287.080 tam giác, sai số tọa độ tối đa 0,000021 mm. 28 mesh chưa có UV. Kiểm tra 496 cặp hộp bao ở khai cuộc cho khoảng cách tối thiểu 10,606 mm. Trong 47 cặp BVH ở tư thế gốc, 42 cặp không giao, 5 cặp thân và vạt gặp nhau tại eo. Tốt có 575/642 tia cách bàn tối đa 0,2 mm. Chưa kiểm tra đường đi liên tục, biến dạng khớp và tự giao toàn bộ năm mẫu còn lại.

Chrome 159.0.8154.60 hiển thị 2.728.493 tam giác xem nhẹ, validator không lỗi hoặc cảnh báo. Codex xem ảnh Blender, ảnh Chrome và hai thế cờ. Playwright giải mã tám ảnh 1920 × 1080 và kiểm tra đặt lại. Build Vite có cảnh báo chunk trên 500 kB. Smoke M0 và M1 đạt. Chưa chạy lại lab Lewis. Dữ liệu kiểm thử M1 nằm ở [fixture](../../web-preview/tests/fixtures/blender-samples.json).

## Dựng lại để kiểm tra

Chạy từ thư mục dự án bằng PowerShell với Blender 5.3.0, Python 3.14.2, NumPy, Pillow và Node 24.22.3. Cài gói web theo [README](../../README.md). Các lệnh tạo bản kiểm tra trong thư mục tạm, giữ nguyên bộ nguồn. Tùy chọn chạy `pawn.py` để tái lập Tốt từ bản gốc, độc lập với sáu cảnh.

~~~powershell
$bl = 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe'
$s = 'blender/scripts/m3b/poses'
$base = Join-Path $PWD 'validation/latest/m3b-final'
$o = Join-Path $base 'lineup'
$b = Join-Path $base 'board-player'
New-Item -ItemType Directory -Force $o,$b
function Invoke-M3BScene($script, $folder, $mode) {
    & $bl -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$s/$script.py" -- $folder $mode
    if ($LASTEXITCODE) { throw $script }
}
Invoke-M3BScene lineup_capture $o
Invoke-M3BScene lineup $o --full
Invoke-M3BScene lineup $o --preview
python "$s/lineup_report.py" $o
node blender/scripts/m3b/browser.mjs . $o --poses
Invoke-M3BScene board_player $b
python "$s/board_player_page.py" $b
Invoke-M3BScene lineup_verify $o
Invoke-M3BScene lineup_contacts $o
npm.cmd --prefix web-preview run build
npm.cmd --prefix web-preview run smoke
npm.cmd --prefix web-preview run smoke:m1
~~~
