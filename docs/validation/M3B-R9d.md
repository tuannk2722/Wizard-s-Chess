# M3B R9d · Hai khiên, chuôi trên tượng Vua và tư thế Mã

## Phạm vi và bàn giao

Yêu cầu trực tiếp sau R9c, theo SPEC §6.3, §6.6, §11–12 và PIPE-03/07/08. Chủ dự án xác định ba thay đổi. Codex thiết kế, thực hiện, kiểm thử và tự rà soát trên feat/r9d-fit từ ad4c837. Chưa có review độc lập. Chờ duyệt hình dáng trước khi chuyển bước. Không phát sinh phí dịch vụ.

Thư mục `D:\Wizard's Chess\validation\latest\m3b-r9d` bổ sung cho R9c. Dùng masters/rook_shield.blend, knight_shield.blend, king_sword.blend và horse.blend trong bản này. horse.blend gồm cả hai bàn đạp và dây ở vị trí mới. Tiếp tục dùng R9c cho các phần còn lại. Các cảnh có người đặt tại thư mục gốc, xem review.png, shields.png, sections.png và mounted.png. Không ghi đè R9c hay đưa vào runtime.

## Bằng chứng kiểm thử

- Quai lớn trước đây có chỗ sát nhưng phần trên và dưới để trống. Đo tia trong 28 lát cắt, mỗi lát lấy 87 hướng trên cung phía quai. Trung vị khoảng hở từ tay áo đến mặt trong quai của Xe giảm từ 1,319 xuống 0,170 mm, của Mã từ 1,937 xuống 0,172 mm. Phân vị 95 lần lượt là 0,189 và 0,186 mm. Các mốc là min, trung vị, phân vị 95 và max trong *-gaps.json. Vùng nối vào mặt khiên nằm ngoài cung đo.
- Quai nhỏ thu theo biên bàn tay, giữ nguyên hình ngón. fit.json ghi khoảng cách nhỏ nhất của mẫu đỉnh ở vùng dưới, trên và giữa. Xe thay đổi từ 0,459 / 0,899 / 0,041 thành 0,207 / 0,487 / 0,041 mm. Mã từ 0,135 / 0,600 / 0,067 thành 0,135 / 0,448 / 0,067 mm. Không suy rộng các khoảng cách này cho cả bề mặt. Hai góc cô lập cánh tay dùng tọa độ cảnh gốc.
- Vua giữ nguyên hình bàn tay và phần phía trên. Rút riêng đoạn dưới tay 1,48 mm. Tổng chiều dài đạo cụ trên tượng còn 52,58 mm.
- Khoảng cách hai tâm gối giảm từ 27,70 còn 24,10 mm, giữ trục hông – gối dài 14,02 mm. Điểm gần yên nhất của hai đùi từ 1,227 / 1,211 xuống 0,239 / 0,223 mm, bắp chân từ 1,788 / 1,776 xuống 0,853 / 0,844 mm. Khoảng cách ở đầu gối khoảng 1,09–1,11 mm, còn chỗ cho dây. seat-gap.json dùng các vùng chọn theo chiều cao bản đứng. Tịnh tiến phần ủng dưới mốc 4,4 mm và bàn đạp cùng nhau, chỉnh đường dây. Không đổi thân trên, ngựa, yên hoặc vạt áo.
- Lượt đầu cấn yên, dây và bắp chân. Các phiên bản đầu của quai bị gấp ở tam giác mảnh. Đã sửa và chạy lại, xem logs/ride1.log, fold1.log đến fold5.log, ride_final.log, folds_final.log, local1.log, check.log và king1.log. Các tệp *-hits.npy trong logs là dữ liệu lỗi cũ. Kiểm tra cuối gồm 32 phép kiểm ba tư thế, 29 phép kiểm cưỡi, 7 phép kiểm bổ sung và tự giao vùng chỉnh trên ba đạo cụ. Các cặp đã thử không còn giao xuyên. Phép kiểm vạt dưới eo bỏ đường may chung như R9c. Kiểm tra vùng bất biến dùng dung sai 1e-10 mm do sai số số thực ở tám đỉnh đường eo.
- Đã mở lại bốn tệp chuẩn và ba cảnh Blender, đối chiếu lưới với dữ liệu đặt tư thế. Đã xem ảnh thực tế và ba GLB trong Chrome. glTF Validator không báo lỗi hoặc cảnh báo, số tam giác khớp. Chỉ đánh giá hình học tĩnh, chưa kiểm chuyển động, lực nắm hoặc UV. So SHA-256 của 1.968 tệp trong hash_inputs.py không phát hiện thay đổi. SHA256SUMS.txt dành cho thư mục bàn giao.

## Tái lập

Blender 5.3.0 02f0899d78e3, bpy, mathutils BVH, Python 3.14.2, SciPy, NumPy, Pillow, Node 24.22.3 và Chrome. Các bước đã chạy theo nhóm, chưa chạy lại nguyên khối từ thư mục trống. Cần dữ liệu R9c và các mốc trước trong validation/latest.

```powershell
$repo = "D:\Wizard's Chess"
$o = "$repo/validation/latest/m3b-r9d-repeat"
$d = "blender/scripts/m3b"
$s = "$d/poses"
$bl = "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
New-Item -ItemType Directory -Path "$o/views","$o/logs","$o/masters" -ErrorAction Stop
function Invoke-FitStudy($task,$names) {
  & $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/$task.py" -- $o @names
  if ($LASTEXITCODE) { throw $task }
}
python "$d/../m3a/hash_inputs.py" $repo "$repo Assets" "$repo 3d" $o
python "$s/revision.py" $o prepare king legs
Invoke-FitStudy contour @('rook','knight')
Invoke-FitStudy inspect_fit @('all')
Invoke-FitStudy leg_check @('knight')
Invoke-FitStudy local_check @('knight')
Invoke-FitStudy ride_check @('knight')
Invoke-FitStudy test @('king','rook','knight')
Invoke-FitStudy study @('king','rook','knight')
Invoke-FitStudy study @('rook','knight','--detail')
Invoke-FitStudy study @('king_sword','horse','rook_shield','knight_shield','--masters')
python "$s/compare_fit.py" $o
python "$s/fit_sections.py" $o
Invoke-FitStudy verify @('--fit')
node "$d/browser.mjs" $repo $o --poses
python "$d/../m3a/hash_inputs.py" $repo "$repo Assets" "$repo 3d" $o --after
python "$s/check_revision.py" $o
```

## Điểm cần người duyệt quyết định

Xem độ ôm ở hai loại quai, độ dài chuôi trên tượng Vua và độ khép hai chân khi cưỡi. Chưa chuyển sang Đợt 6.
