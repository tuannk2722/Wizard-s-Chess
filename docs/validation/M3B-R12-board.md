# R12 — Kiểm tra kích thước bàn trước retopology

Theo yêu cầu chủ dự án, SPEC §6.3, §6.6, §11–12. Codex thực hiện, QA, xem ảnh và tự rà soát trên feat/r12-board-fit từ e623e95. Chủ dự án chưa chốt cỡ ô. Chỉ thử tĩnh, không tạo tài nguyên bàn sản xuất, không thay đổi R12 hoặc runtime. Không dùng credit. Chưa review độc lập, chưa mở PR.

## Kết luận

M1 (assets/lab/m1/manifest.json) và M2 (blender/scripts/m2_lewis.py) dùng 0,06 m. Mỗi quân đặt tâm hộp bao XY ở tâm ô như R12. Bàn 60 mm xếp đủ 32 quân. Giữa 496 cặp, cận dưới khoảng cách hai hộp bao là 10,606 mm. Mã dài 68,354 mm vượt mỗi mép 4,177 mm, kể cả ra ngoài vùng chơi ở hàng biên. Chân ngựa vẫn trên bàn. Cần xét viền riêng nếu có gờ cao.

Ở hướng thẳng và ngược trục, tổng hai nửa chiều rộng hoặc chiều sâu mọi cặp khác loại đều nhỏ hơn 60 mm. Chỉ hai Mã cùng cột ở hai ô liền kề cần kiểm tra hình học bổ sung. BVH trên ngựa đủ chi tiết cho thấy giao ở 60 mm cả ba hướng đối đầu, nối đuôi và quay lưng. 67 mm còn giao đối đầu, 68 mm không giao trong ba mẫu nhưng vẫn vượt ô. Các lớp khác của Mã không tới vùng chồng hộp ở những hướng đó. Xem fit.json, đơn vị mm, kết quả hit chứa số cặp tam giác và hộp bao tam giác bên thứ nhất. Không suy diễn số cặp thành độ xuyên.

- Ô 60 mm, vùng chơi 480 mm. Giữ Mã ở ±45° khi nghỉ, hướng vào giữa bàn ở khai cuộc. Đo trên toàn bộ đỉnh R12, khoảng từ Mã tới biên ô nhỏ nhất 3,073 mm theo yaw.json. Năm mẫu khác giữ thẳng. Không đảm bảo lúc xoay về hướng thẳng.
- Ô 70 mm, vùng chơi 560 mm. Bán kính bao cực đại của sáu mẫu R12 là 34,266 mm. Mọi góc xoay quanh tâm còn tối thiểu 0,734 mm tới mép ô.
- Ô 72 mm, vùng chơi 576 mm. Dư 1,734 mm mỗi bên khi xoay, 1,823 mm khi Mã thẳng. Đề xuất nếu muốn tự do đổi hướng và giữ kích thước quân. Không bao gồm viền, thay đổi dáng, nhấc quân, chuyển động qua ô hoặc hoạt cảnh.

## Bằng chứng

validation/latest/m3b-r12-board gồm compare.png, top-*, angle-*, pair-*, fit.json, yaw.json và nhật ký. Blender 5.3.0, Python 3.14.2, NumPy 2.4.4, Pillow 12.2.0. Đo lưới đầy đủ và render bằng preview.blend của R12. Màu phân biệt hai bên chỉ dùng cho ảnh. Đã căn lại camera và hướng Mã ở lượt final.log. Không xuất GLB mới nên bỏ kiểm tra Chrome. Lệnh tái lập trong worktree sau khi có R12.

~~~powershell
$b="D:\Wizard's Chess\validation\latest\m3b-r12-board"
$s="blender/scripts/m3b/poses"
$bl="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
New-Item -ItemType Directory -Force $b
foreach ($task in 'fit','view') { & $bl -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$s/board_$task.py" -- $b }
python "$s/board_plate.py" $b
python -m compileall -q $s
git diff --cached --check
~~~
