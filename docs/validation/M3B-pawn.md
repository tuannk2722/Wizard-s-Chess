# M3B · Sửa Tốt sau R12

Chủ dự án giao sửa riêng Tốt theo SPEC §6.1, §6.3, §6.6, §11–12. Codex thực hiện kỹ thuật, QA và tự rà soát trên nhánh `fix/m3b-pawn` từ `7d8a3ac`. Chờ chủ dự án duyệt ngoại hình. Không phát sinh credit.

## Kết quả

Hai phần trong [R12](M3B-R12.md) ghép thành một vỏ khi hàn đúng các đỉnh trùng vị trí. 1.853 cặp của phép so hai phần có cả tiếp giáp đường nối. Sau hàn, BVH tự đối chiếu còn 48 kết quả hai chiều (24 cặp). Giữ 90.002 đỉnh, 180.000 tam giác, UV và ảnh nhúng. Làm phẳng dưới 0,42 mm, chuyển tiếp tới 0,87 mm, làm mượt cục bộ các mặt gập. Lần thử làm mượt trước khi chỉnh đáy còn 6 kết quả. Đổi thứ tự và kiểm tra chiều mặt đáy.

Mở lại BLEND và nhập lại GLB, hàn vị trí trùng do đường UV khi đo GLB. Cả hai cùng một khối kín, hướng mặt nhất quán, 0 cặp tự giao theo BVH, kích thước 33,96 × 23,51 × 59,00 mm. Tổng diện tích mặt nằm ngang ở Z=0 là 320,25 mm². Trong 642 tia chạm quân theo lưới 1 mm, số tia cách bàn tối đa 0,2 mm tăng từ 77 lên 575, 340 tia sát mặt bàn dưới 0,0001 mm. Chrome hiển thị đủ số tam giác, WebGL và validator không lỗi, không cảnh báo. Codex xem ảnh trước, cạnh, sau, đáy và góc 3/4. Giữ vết sẫm phía sau đỉnh và số 126 ở đáy theo ảnh gốc.

## Tái lập

Blender 5.3.0, Python máy 3.14.2, Node 24.22.3. Lần dò đầu đọc nhầm camera, đã chọn riêng hai mesh. Chạy từ gốc dự án.

~~~powershell
& "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --disable-autoexec --python-exit-code 1 -P blender/scripts/m3b/pawn.py
node blender/scripts/m3b/browser.mjs . validation/latest/m3b-pawn
python -m compileall -q blender/scripts
npm.cmd --prefix web-preview run build
git diff --cached --check
~~~

Trong `validation/latest/m3b-pawn/`, xem `pawn-views.png`, `browser.json`, `report.json`, `pawn.glb` và `pawn_body.blend`. Khi đối chiếu bộ cục bộ `assets/processed/m3b-final/`, đã sao lưu bản gốc vào `originals/`, thay bản trong `rest-masters/` và cập nhật bảng SHA-256. Bộ ảnh bàn và cảnh tổng hợp cũ vẫn là bằng chứng R12. Có 101/102 mục khớp, riêng `board-player/README.md` lệch mã băm ngoài phạm vi sửa. Bước đọc bảng ban đầu giả định đủ cột nguồn, đã kiểm lại cả dòng thiếu cột. Build web thành công với cảnh báo chunk trên 500 kB. Chưa dựng lại cảnh tổng hợp, chạy smoke toàn lab, rig hay đưa Tốt vào runtime.

| Tệp | SHA-256 |
|---|---|
| Gốc | b4b3c1cf8825dc3e8a04e51277f83374d10218c5ca07ad35a35cc9c7b84384e1 |
| BLEND | 9d237fb26e10d758a7fee9c3d39e77790409d4f7cd757517f25ef3038474adbd |
| GLB | 4ac623bd5ea95b7a14d4f52cba4c79ff87131eeca31ff679e73793e398f8b9f8 |
