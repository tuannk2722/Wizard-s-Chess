# M3B R11c — Ngai đặc, gấu áo và cánh tay Vua

## Phạm vi và bàn giao

Theo yêu cầu trực tiếp sau R11b, SPEC §6.3, §6.6, §11–12, PIPE-03/07/08. Nhánh feat/r11c từ f6e5189. Chủ dự án giao yêu cầu, Codex thiết kế và thực hiện, xem kết quả, kiểm tra số liệu và tự rà soát. Chưa có người rà soát độc lập. Không dùng credit, không đổi ADR, không đưa vào runtime. Giữ riêng R8, R9e, R11b. Mã ở f6e5189 tái lập bản trước.

Thư mục bằng chứng D:\Wizard's Chess\validation\latest\m3b-r11c gồm king.blend, queen.blend, king_sheathed.blend, hai GLB xem hình khối, ảnh, log, JSON và SHA256SUMS.txt. Đối chiếu compare.png, thrones.png, sections.png, arms.png, views/drape.png và review.png.

## Hình học

- Bỏ phép khoét đáy R11b. Dùng lại khối R8 và căn phần nền phía sau ngai Vua theo một mặt chung. Bỏ phần lệch ở hai mép và bồi chân bệ, giữ chênh lệch cục bộ tạo hoa văn. Hai tựa kết thúc ở cao độ vai của từng mẫu ngồi. Thay đổi chiều cao cũng làm thay đổi tỷ lệ dọc của họa tiết.
- Giữ X, đưa mặt bệ tiến về −Y. Biên dạng mặt trước đổi theo cao độ và lớp gần nhất. Ở Vua, tà áo nằm giữa bệ và chân phía trên cổ chân. Để tà xuôi thẳng, bỏ hệ số mở ngang ở gấu và đưa phần dưới qua mép trước. Khe vẫn để hở một lượng nhỏ tránh xuyên.
- Cánh tay Vua dùng 58 vòng tiết diện của mỗi bên trên R4. Đặt các vòng theo tiếp tuyến đường cong khuỷu, xoay vải theo cùng đường cong rồi nối dần về đường may vai và cổ tay R11b. Giữ bàn tay và dáng cầm. Lượt chỉnh trực tiếp R11c lấy đỉnh vai áo làm mốc, kéo dài và hạ tay vịn tới cạnh trước bệ, căn hai má ngoài và giữ phù điêu.

## Bằng chứng kiểm thử

Đơn vị mm. Kích thước ngai ghi ngang × sâu × cao theo trục X, Y, Z. walls.json đo bề dày ở đường thẳng X 0,21 và Y −2,17. Đây là một lát qua đế. Kích thước toàn quân gồm vạt và đạo cụ, không phải kích thước ô tối thiểu khi quân xoay.

| Mẫu | Ngai R11b | Ngai R11c | Toàn quân R11c | Khoảng gần nhất theo dải |
|---|---|---|---|---|
| Vua | 42,62 × 30,44 × 83,49 | 42,62 × 33,33 × 68,50 | 44,26 × 47,00 × 95,25 | 0,175–0,258 |
| Hậu | 37,90 × 27,75 × 63,60 | 37,90 × 30,69 × 53,20 | 44,58 × 45,35 × 83,12 | 0,163–0,268 |

Lát qua đế Vua đo 28,30 và Hậu 20,80. Hai mặt trước tiến thêm 3,97 và 2,94 dọc −Y theo đỉnh xa nhất. Số đo khe ống tay 0,204 thuộc lần xuất trước khi hạ tay vịn. Ảnh trình duyệt và phép thử trình duyệt thuộc lần xuất trước. Sau khi mở lại, arms.json không ghi nhận cặp tự giao ở hai cánh tay và tay áo, cũng không thấy xuyên thân ở vùng đã kiểm. BLEND và GLB giữ riêng.

Các dải cao 3 mm từ Z 0 đến 28,5 với Vua và 20,75 với Hậu, dải cuối ngắn hơn. front_bands trong *-dimensions.json ghi khoảng cách gần nhất giữa đỉnh lưới của từng lớp phía trước và tam giác bệ qua BVH. Dùng lớp tiếp giáp bệ để báo cáo cho mỗi dải. Đây không phải khe đồng đều trên mọi điểm của bắp chân và vải. *-contacts.json đo giao cắt theo từng cặp, *-layers.json tách phần ghép sẵn ở eo. Các lớp tại eo còn chồng nhau như ở bản đứng. Không đánh giá chuyển động, sức tì hay mọi khả năng tự giao trên toàn tượng.

Bản thử ban đầu còn giao cắt áo choàng với vạt trong, rồi với khuỷu và có nếp tự giao trên tay áo phải. Đã sửa đường cong và kiểm tra lại. Nhật ký initial.log ghi lần chạy thiếu đường dẫn import scene, đã sửa qua capture. Lần thử đo tay ngoài Blender thiếu mathutils, sau đó dùng SciPy để ước lượng trước khi đo lại bằng Blender. Log build.log, adjusted.log, disk.log, armtest.log và final_browser.log ghi các lượt xuất, mở tệp và đối chiếu cuối. Các tệp trong logs là tư liệu thử, không dùng thay lệnh tái lập.

### Tái lập

Blender 5.3.0 (02f0899d78e3), Python với NumPy, Pillow, Node và Chrome cục bộ. Chạy trong worktree, tạo trước thư mục đầu ra có logs và views, cạnh các bản nguồn.

```powershell
$repo="D:\Wizard's Chess"
$o="$repo/validation/latest/m3b-r11c"
$d="blender/scripts/m3b"
$s="$d/poses"
$bl="C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
& $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/royal.py" -- $o queen king --save
& $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/royal_check.py" -- $o both
& $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/arm_view.py" -- $o m3b-r11b m3b-r11c
python "$s/royal_sections.py" $o
python "$s/royal_walls.py" $o
node "$d/browser.mjs" $repo $o --poses
python "$s/royal_report.py" $o
python -m compileall -q "$s"
node --check "$d/browser.mjs"
git diff --cached --check
```

## Cần chủ dự án duyệt

Độ cao và mặt sau của tựa, khối bệ trước, dáng khuỷu tay cùng gấu áo. Dừng ở R11c.
