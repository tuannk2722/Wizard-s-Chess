# M3B R11b — Tư thế ngồi và ngai thu gọn

## Phạm vi và bàn giao

Chủ dự án yêu cầu hiệu chỉnh R10–R11 và chọn thu gọn theo thân người. SPEC §6.3, §6.6, §11–12, PIPE-03/07/08. Nhánh feat/r11b từ 90b1077. Codex thiết kế, thực hiện, kiểm thử và tự rà soát. Chưa có review độc lập. Không dùng credit, chưa đưa vào runtime. Giữ bản đứng R4, R9e, ngai R8 và bản R11 riêng. Dùng 90b1077 khi cần tái lập R11.

Thư mục D:\Wizard's Chess\validation\latest\m3b-r11b gồm king.blend, queen.blend, king_sheathed.blend, hai GLB hình khối, compare.png, sections.png, review.png và ornament.png. Xem thêm views/drape.png và views/*-back.png.

## Số đo từ cảnh mở lại

Đơn vị mm, X ngang, Y sâu, Z cao. Kích thước toàn quân bao gồm cả áo và đạo cụ trong tư thế này. Chưa chốt kích thước ô hoặc lề di chuyển.

| Quân | Ngai R11 | Ngai R11b | Toàn quân R11b |
|---|---|---|---|
| Vua | 59,10 × 50,37 | 42,62 × 30,44 | 44,45 × 48,08 × 95,25 |
| Hậu | 53,83 × 37,85 | 37,90 × 27,75 | 44,58 × 45,35 × 83,12 |

Thu gọn thành, thu chiều sâu và đẩy mặt đáy vào trong để chừa vành tiếp đất. Giữ lưới chạm ngoài, tỷ lệ hoa văn thay đổi theo bề mặt. Đo cục bộ bằng giao tuyến tam giác trong walls.json. Tại các đường lấy mẫu, thành bên Vua từ 9,79–9,82 còn 4,93–4,95, Hậu từ 8,65–8,68 còn 3,69–3,70. Lưng ngai Vua từ 5,48 còn 2,92, Hậu từ 4,30 còn 2,23. Từ mặt ngồi đến đáy trong tại X 0,21 và Y −2,17 còn 4,69 và 3,49. Có gợn nhẹ trên thành khoang khi nhìn từ dưới.

Hậu xoay vai, khuỷu và cổ tay, gom phần vải dư, giữ nguyên hình hai bàn tay. Thân trên nâng 3,6 so với R11 trước khi ngả. Đỉnh đùi trong vùng trước đo ở Z 29,33, vạt ở 33,18, phần váy nhô 16,90 so với điểm trước nhất của ngai. Hai bàn tay cách vạt 0,09 và 0,16. Khe tựa lưng dưới và trên 0,28 và 0,22. Khe váy với mặt ngồi 0,14.

Vua tựa cẳng tay phải lên tay vịn, giữ dáng cầm, tay trái trên đùi. Khe tại ống tay phải 0,16, tay trái tới vạt 0,12. Áo choàng rộng 38,69 và cao theo hình chiếu 66,75, đi qua lưng, mặt ghế và phía trước đế. Khe áo choàng với mặt ghế 0,23, với vạt trong dưới hông 0,21. Khe tựa dưới và trên 0,24 và 0,61. Vỏ trang trí chỉ dùng một vật liệu trung tính, hoa văn nổi trực tiếp trên lưới.

## Bằng chứng kiểm thử

Các khe là khoảng cách nhỏ nhất lấy mẫu tới bề mặt BVH trong vùng đo, không biểu diễn lực tì. Xem *-dimensions.json, *-contacts.json và *-layers.json. Không phát hiện giao cắt giữa các phần đã thử với ngai, giữa áo choàng và vạt trong, hoặc giữa chân dưới đai và vải. Còn chồng mặt ở đường ráp eo có từ bản đứng. Chưa kiểm toàn bộ tự giao, mô phỏng vải, rig hoặc chuyển động.

Các lần thử có va chạm tay áo, vạt, lưng ngai và góc tà. Sửa biến k ngoài phạm vi trong d6 và đường dẫn tay áo Vua khi đo thử. Bản hạ cẳng tay đầu tiên làm lệch bàn tay phải Vua tới 0,57. Đã tách biến đổi bàn tay khỏi phần chuyển tiếp. Sau căn chỉnh cứng, sai lệch lớn nhất trên bàn tay phải Vua và hai tay Hậu đều dưới 0,00002. Xem logs/rigid.log, logs/wrists.log, logs/disk.log và logs/rigid_browser.log. Cả hai GLB đã mở trong Chrome không lỗi hay cảnh báo. SHA256SUMS.txt chứa mã băm các tệp xuất.

### Lệnh tái lập

Blender 5.3.0 (02f0899d78e3), Python với NumPy và Pillow, Node và Chrome cục bộ. Chạy ở worktree với đầu ra có logs và views, cùng cấp R4, R8, R9e và R10–R11.

```powershell
$repo="D:\Wizard's Chess"
$o="$repo/validation/latest/m3b-r11b"
$d="blender/scripts/m3b"
$s="$d/poses"
$bl="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
& $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/royal.py" -- $o queen king --save
& $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/royal_check.py" -- $o both
python "$s/royal_sections.py" $o
python "$s/royal_walls.py" $o
node "$d/browser.mjs" $repo $o --poses
python "$s/royal_report.py" $o
python -m compileall -q "$s"
node --check "$d/browser.mjs"
git diff --cached --check
```

## Cần chủ dự án duyệt

Đường bao, tư thế, độ rủ và phù điêu đơn sắc. Dừng tại R11b.
