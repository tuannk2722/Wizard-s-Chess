# M3B R9b · Bàn tay, vật cầm và tư thế cưỡi

## Phạm vi

Yêu cầu trực tiếp sau R9, theo SPEC §6.3, §6.6, §11–12 và PIPE-03/07/08. Xem review.png, hands.png và saddle.png trong `D:\Wizard's Chess\validation\latest\m3b-r9b`. Mỗi tên dưới đây có một cảnh Blender và một GLB hình học để kiểm tra. Mở .blend để xem vật liệu phân vùng. Các quân Hậu và Tốt không có vật cầm được giao ở lượt này.

| Cảnh | Tư thế | Khoảng cách nhỏ nhất lấy mẫu, mm |
|---|---|---|
| king | Tay phải khép ngón, tay trái nghỉ, vén cục bộ áo choàng | 0,087 |
| bishop | Bàn tay trái đỡ cạnh dưới sách, ngón cái và bốn ngón ở hai mặt bìa | Sách 0,097 · trượng 0,069 |
| magic | Ngửa tay, sách xoay lệch với tâm xoay nằm giữa sách | Sách 4,667 · trượng 0,094 |
| rook | Tay trái ở mặt trong khiên, tay phải cầm vật | Quai nhỏ 0,041 · tay phải 0,099 |
| knight | Ngồi trên yên, hai chân tách hai bên thân ngựa | Quai nhỏ 0,119 · tay phải 0,071 |

Hai cảnh Tượng dùng chung hình dạng quyền trượng, dịch dọc 19,75 mm. Chín mẫu ở đoạn giữa có khoảng hở 0,069–0,099 mm và không ghi nhận giao với tay. Hai đầu trang trí nằm ngoài dải thử. Đã kiểm cả người và trang phục ở hai mốc đầu cuối. Cảnh phép thuật tĩnh, có thể xoay sách thủ công quanh Z.

Bố cục hai quai dựa trên [Pitt Rivers Museum](https://kent.prm.ox.ac.uk/shieweap/shgenex3.html). Xem views/rook-loops.png và views/knight-inner.png. Các ảnh này ẩn thân người để thấy cẳng tay và hai quai, giữ nguyên tọa độ cảnh. Khoảng cách gần nhất từ phần tay áo lấy mẫu đến khiên lần lượt là 0,409 và 0,345 mm.

Mã dùng hình ngựa và yên có vải phủ R6d. Điều chỉnh hông, hướng đùi và cẳng chân, vạt trước cùng đường dây bàn đạp trên bản sao. Giữ hình dạng ủng. Vùng ngồi cách yên tối thiểu 0,175 mm, mỗi ủng cách khung bàn đạp 0,050 mm. Đây là các khoảng hở hình học, chưa mô phỏng lực tì, tải hoặc ma sát.

## Bàn giao giữa các vai trò

Chủ dự án xác định yêu cầu. Codex thiết kế, dựng hình, kiểm tra và tự rà soát trên feat/r9b-poses từ 80e64dd. Chưa có review độc lập. Dữ liệu đi từ m3b/rest, R2–R4, R5c, R6d, R7 và R9. Áp dụng thay đổi trên bản sao tư thế, giữ bản nghỉ, không cập nhật runtime. Không phát sinh phí dịch vụ.

## Bằng chứng kiểm thử

Dùng Blender 5.3.0 02f0899d78e3, bpy, mathutils BVH, Python ngoài 3.14.2, NumPy 2.4.4, SciPy 1.17.1, scikit-image 0.26.0, Pillow 12.2.0, Node 24.22.3 và Chrome 158.0.8127.108. Kiểm SHA-256 trước và sau trên 1.968 tệp nguồn trong phạm vi hash_inputs.py, không có thay đổi. SHA256SUMS.txt ghi các tệp kết quả.

Các lượt đầu ghi nhận cấn lòng bàn tay, tay áo, vạt áo với cổ ngựa và dây với bắp chân. Xem logs/test2.log, test3.log, ride.log và ride3.log. Đã sửa tiết diện theo bàn tay, biên áo và đường dây. Các kết quả cuối ở *-check.json, *-contact.json, ride.json và browser.json. 64 phép kiểm theo tư thế và 29 phép kiểm cưỡi không phát hiện cặp tam giác xuyên nhau. Vùng may chung ở eo tách khỏi phép kiểm váy với thân dưới 48,5 mm. Kiểm tra tự giao chỉ tính các tam giác nằm trọn trên bàn tay, bỏ các mặt chung đỉnh. Khoảng cách đo từ đỉnh lấy mẫu tới tam giác gần nhất. Không suy rộng thành chứng nhận toàn bộ lưới hay mọi tư thế chuyển động.

Đã mở lại từng .blend, đối chiếu tọa độ thân, đếm tam giác với GLB và xem ảnh dựng. Chrome hiển thị cả 5 cảnh. glTF Validator không báo lỗi hoặc cảnh báo. GLB dùng cho QA hình học, lược vật liệu, UV và pháp tuyến. Chưa làm rig, hoạt ảnh, tái tạo UV hoặc thử chuyển động liên tục.

### Tái lập

Các bước dưới đây được chạy theo từng nhóm trong quá trình sửa. Dùng thư mục mới khi chạy lại, cần các kết quả gốc ở validation/latest. Chưa chạy lại nguyên khối từ đầu.

```powershell
$repo = "D:\Wizard's Chess"
$o = "$repo/validation/latest/m3b-r9b-repeat"
$d = "blender/scripts/m3b"
$s = "$d/poses"
$bl = "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
New-Item -ItemType Directory -Path "$o/views","$o/logs" -ErrorAction Stop
function Invoke-PoseStudy($task, $names) {
  & $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/$task.py" -- $o @names
  if ($LASTEXITCODE) { throw $task }
}
python "$d/../m3a/hash_inputs.py" $repo "$repo Assets" "$repo 3d" $o
Invoke-PoseStudy collect @()
$names = @('king','bishop','magic','rook','knight')
python "$s/hands.py" $o @names
python "$s/pose.py" $o @names
Invoke-PoseStudy test $names
Invoke-PoseStudy ride_check @('knight')
Invoke-PoseStudy contact $names
Invoke-PoseStudy study $names
Invoke-PoseStudy study @('rook','knight','--detail')
python "$s/review.py" $o
node "$d/browser.mjs" $repo $o --poses
python "$d/../m3a/hash_inputs.py" $repo "$repo Assets" "$repo 3d" $o --after
python "$s/audit.py" $o
```

## Điểm cần người duyệt quyết định

Xem độ khép ngón, vị trí sách và trượng, khoảng rộng hai quai, dáng ngồi và vị trí chân. Chờ chủ dự án duyệt R9b trước khi chuyển bước.
