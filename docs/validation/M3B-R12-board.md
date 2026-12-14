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

## Góc nhìn người chơi trong cùng R12-board

Mở player.html ngoại tuyến, kéo vạch giữa, chọn Chỉ trái hoặc Chỉ phải để xem trọn bàn. player-sizes.jpg so cỡ ô lúc khai cuộc. player-angles.jpg so góc nâng sau 1.e4 e5 2.Nf3 Nc6 3.Bc4 Bc5 4.c3 Nf6 5.d3 d6 6.O-O O-O 7.Re1 a6 8.Bb3 Ba7. Góc nhìn từ phía Trắng. Bốn cách đặt gồm ô 60, 60 với Mã xoay chéo, 70 và 72 mm. Hai thế × bốn cách × bốn góc = 32 khung 1920 × 1080 trong player/. Vị trí camera theo mét trong player/cameras.json.

Dùng trường nhìn dọc 34° như web-preview/src/lab.js nhưng thay vị trí đặc tả cảnh bắt quân bằng góc toàn bàn. Góc tính từ mặt phẳng bàn. Căn theo cùng hộp 8 × 8 × 1,65 ô ở từng góc, không đổi kích thước vật thể. Khi chuyển từ 60 sang 72 mm, tỷ lệ quân so với cạnh ô giảm 16,7%. Từ 70 sang 72 giảm 2,8%. Hình chiếu thực còn phụ thuộc độ sâu. Ở 44° hàng sau che một phần Tốt. 60° cân bằng nhận diện và khoảng trống. 72° tách hàng tốt hơn nhưng khó đọc chi tiết thân. 90° là phối cảnh thẳng xuống. Đề xuất thử 72 mm và 60°, có thể đổi sang 72° để chọn ô đông quân. Cần lưu ý hàng gần thấy lưng ngai, Tốt scan ít chi tiết và Tượng với Mã dễ lẫn hơn khi chỉ thấy đỉnh đầu. Chưa kiểm thử với người chơi.

Ảnh Blender Workbench tĩnh, chưa tích hợp runtime, UI hay animation. Ở ô 72 mm góc 90°, camera cao 1,121 m để giữ lề. Nếu áp dụng vào lab cần điều chỉnh giới hạn orbit 1,1 m hoặc căn lại lề. Chrome 158.0.8127.108 mở trang, giải mã 32 ảnh, thử chọn, chia và đặt lại. Xem player-browser.png và logs/page.log. Chạy sau phần trên bằng các lệnh sau.

~~~powershell
& $bl -b --factory-startup --disable-autoexec --python-exit-code 1 -P "$s/board_player.py" -- $b
python "$s/board_player_page.py" $b
node "$b/logs/check.cjs" "D:\Wizard's Chess" $b
~~~
