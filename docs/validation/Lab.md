# Kiểm thử lab M0–M2

M0 và M1 đã được chủ dự án nghiệm thu. Các fixture này phục vụ kiểm thử hồi quy. [Bộ mô hình hiện hành](M3B.md) dùng riêng cho khâu chuẩn bị sản xuất.

## M0

Máy đo ban đầu dùng Core i7-1255U, RAM 8 GB, Intel UHD Graphics, màn hình 1920 × 1080. Xem [README](../../README.md) để dựng lại khối lập phương và chạy smoke trong Chrome. Bài thử kiểm tra tải GLB, kết xuất, camera và thông báo HTTP 404 khi thiếu model.

## M1

Proxy 0.2.1 dùng ô 60 mm, hậu từ d6 ăn mã tại e5, 30 FPS, khung 0–120. [Manifest](../../assets/lab/m1/manifest.json) và [mẫu Blender](../../web-preview/tests/fixtures/blender-samples.json) là dữ liệu kiểm thử. Chạy `npm run smoke:m1` sau build trong `web-preview`.

| Bài thử | Đối chiếu |
|---|---|
| T-01 | Tải đúng clip và đối chiếu 121 tư thế Blender với Chrome. |
| T-02 | Giữ chân trụ trong 2% cạnh ô, tay nắm trong 3%, kiểm tra tiếp xúc khung 70 và tư thế cuối. |
| T-03 | Mỗi lượt có đúng một Impact ở 0,5×, 1× và 2×, kể cả bước thời gian lớn. Kiểm tra dừng, tua, phát lại và đặt lại. |

## M2

Trên proxy, UX-02 cho phép bỏ qua và phát lại. CAM-02 có góc Giao đấu. FX-01 phát bụi tại điểm va chạm và tắt khi giảm chuyển động. Các bài thử tạo ảnh và video cục bộ trong `validation/latest/`.

Lab Lewis 0.3.0 dùng Hậu và Mã riêng. Kết quả đã đo cho clip 3,2 giây là va chạm tại khung 68, 22 mảnh và sai số tay tối đa 0,113 mm. Các số này chỉ áp dụng cho mẫu Lewis. M2 còn chờ nghiệm thu mỹ thuật theo [ADR-010](../decisions/baseline.md#adr-010).

### Dựng lại lab Lewis với hai tệp GLB nguồn

Đặt biến môi trường `QUEEN_GLB` và `KNIGHT_GLB` trỏ đến hai bản quét, rồi chạy từ gốc dự án.

```powershell
$blender = '.\.local-tools\blender-4.5.9-windows-x64\blender.exe'
$queen = $env:QUEEN_GLB
$knight = $env:KNIGHT_GLB
$master = 'validation/latest/m2-sculpt-master'
$lab = 'validation/latest/m2-sculpt-lab'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python blender/scripts/m2_step1_sculpt.py -- $queen $master
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python blender/scripts/m2_lewis.py -- $queen $knight "$master/queen_step1.blend" $lab
& $blender --background --factory-startup --disable-autoexec "$lab/lewis.blend" --python-exit-code 1 --python blender/scripts/check_lewis_sculpt.py --python blender/scripts/check_lewis_contact.py
cd web-preview
npm.cmd ci --ignore-scripts --no-fund
npm.cmd run build
npm.cmd run smoke
npm.cmd run smoke:m1
node scripts/promote-lewis.mjs
node scripts/lewis-smoke.mjs
npm.cmd exec -- vite preview --host 127.0.0.1 --outDir ../validation/latest/lewis-web
```

Mở `/lab.html?asset=lewis` trên máy chủ cục bộ.
