# M3B R9c · Tỷ lệ bàn tay, đạo cụ và người cưỡi

## Phạm vi

Yêu cầu trực tiếp sửa R9b trước Đợt 6, theo SPEC §6.3, §6.6, §11–12 và PIPE-03/07/08. Thư mục bàn giao là `D:\Wizard's Chess\validation\latest\m3b-r9c`. Xem compare.png, review.png, hands.png và saddle.png. Trong compare.png, hai ảnh ngang dùng cùng khung 114 mm. Các ảnh đứng dùng khung riêng cho từng quân để kiểm tra chiều cao khiên so với cơ thể.

## Bàn giao giữa các vai trò

Chủ dự án chốt yêu cầu. Codex thiết kế, thực hiện, QA và tự rà soát trên feat/r9c-proportions từ b1c9b03. Chưa có review độc lập. Dùng b1c9b03 để tái lập R9b. Giữ nguyên các mốc trước, chưa cập nhật runtime, chưa bắt đầu rig và chưa phát sinh phí dịch vụ.

## Bản chuẩn M3B

Dùng masters/ của R9c cho các tài sản thay đổi. Các tệp NPZ cùng tên cung cấp lưới cho script, masters/dimensions.json ghi kích thước trước và sau. Khi so sánh khiên cần lưu ý hai trục ngang đổi chỗ do xoay. Các cảnh ngoài masters/ là bản đặt tư thế. Không sử dụng cảnh đã đặt tư thế làm đầu vào cho bản nghỉ.

- masters/knight_rider.blend, bishop_body.blend và rook_body.blend là các bản đứng. Vua giữ bản nghỉ R4, riêng áo choàng khi đưa tay ra có biến đổi tư thế. Hậu, Tốt và các phần không liên quan giữ nguyên.
- masters/horse.blend chứa ngựa, yên kèm vải phủ, hai khung bàn đạp và hai dây tách biệt. Các đạo cụ có tệp riêng. Cảnh chỉ xoay và dịch đạo cụ từ lưới chuẩn. metrics.json lưu phép biến đổi, verified.json lưu đối chiếu sau mở lại.
- Sách giữ kích thước R9. Quyền trượng 89,09 mm với thân dưới thu gọn, tiết diện biến thiên, gờ và rãnh. Hai cảnh dùng cùng lưới. Đã kiểm 9 cao độ trên đoạn 19,75 mm. Các đoạn trang trí ngoài dải này chưa kiểm. Sách cách tay gần nhất 0,092 mm ở bản cầm và 4,667 mm ở bản phép thuật.
- Hai đạo cụ của Vua và Xe trở lại tổng chiều dài 54,06 và 50,60 mm. Đường nét cục bộ thay đổi trong bản chuẩn. Đạo cụ của Mã thu cùng người cưỡi. Khiên Xe 51,00 mm và Mã 38,13 mm theo khoảng từ cằm đến bắp chân ước lượng ở tư thế đứng. Khoảng cách gần nhất đo được giữa ống tay và khiên là 0,332 và 0,229 mm. Đây là số đo cục bộ, không phải độ hở đều toàn vòng.

## Bằng chứng kiểm thử

Tái hiện sai lệch từ paths ở R9b, đặc biệt ngón út phải Vua 8,424 mm so với 5,103 mm bên trái. Lấy chiều dài từng đoạn từ R4 sau hiệu chuẩn ba trục. Với Tượng và Mã, đổi bộ chiều dài áp út và trỏ cho nhau ở cả hai tay vì thứ tự gốc ngược yêu cầu. Đổi góc gập và giữ chiều dài đoạn khi tạo dáng. Bảng dưới là chiều dài đường gấp khúc qua các khớp ở tỷ lệ đã đặt, đơn vị mm. Xem *-world-joints.json để kiểm các đường này và *-joints.json của thân để xem hệ trước thu tỷ lệ. Sai số từng đoạn trái/phải và sau đặt nhỏ hơn 0,000001 mm.

| Quân | Út | Áp út | Giữa | Trỏ | Cái |
|---|---:|---:|---:|---:|---:|
| Vua | 5,10 | 5,97 | 6,47 | 6,14 | 6,02 |
| Tượng | 5,22 | 5,80 | 6,30 | 5,99 | 5,68 |
| Xe | 5,84 | 6,73 | 7,25 | 7,06 | 6,77 |
| Mã | 3,30 | 3,97 | 4,28 | 4,00 | 3,92 |

Kỵ sĩ thu đều còn 82%, cao 70,54 mm khi đứng. Khi cưỡi, đỉnh mũ ở 87,02 mm so với 96,03 mm của R9b và khoảng 84 mm của mẫu Lewis. Chọn giữ khoảng cách yên và hình dạng chi thay vì ép chiều cao về mẫu. Ngựa từ 17,74 × 50,12 × 54,38 thành 19,21 × 68,35 × 56,01 mm gồm đầu và đuôi. Trục hông – gối bảo toàn chiều dài 14,02 mm, chuyển tiếp mềm ở hông và gối. Đối chiếu 93.847 đỉnh dưới mốc 15,6 mm của thân gốc, bao gồm ủng, cho thấy chỉ có thu đều và dịch. Khung bàn đạp từ 11,72 × 7,52 × 8,75 còn 5,92 × 4,21 × 4,73 mm. Khoảng hở lấy mẫu người – yên 0,157 mm, hai ủng – khung 0,063 và 0,071 mm.

64 kiểm tra theo tư thế, 29 kiểm tra cưỡi và 7 kiểm tra bổ sung đều không phát hiện giao xuyên trong phạm vi đo. local.json gồm tự giao chân dưới 48,5 mm và vạt, khung với ngựa và yên, ngựa với yên. ride.json kiểm vạt với thân dưới 47,98 mm để tách đường may eo. Đo khoảng cách từ đỉnh tới tam giác và BVH trên lưới tĩnh. Chưa thử liên tục, tải, ma sát, biến dạng khi đi bộ hay chất lượng UV sau chỉnh hình. Bản GLB chỉ kiểm hình học, bỏ vật liệu, UV và pháp tuyến.

Đã mở lại 11 tệp chuẩn, 5 cảnh tư thế, kiểm chiều cao thân và so vị trí các đỉnh đạo cụ, ngựa và yên với bản chuẩn trong sai số 0,000012 mm. Năm GLB khớp số mặt trong Chrome, không có lỗi hay cảnh báo glTF Validator. SHA-256 của 1.968 tệp trong phạm vi hash_inputs.py giữ nguyên. SHA256SUMS.txt ghi kết quả cục bộ.

Lượt đầu cấn vạt, chỏm yên, khung và khiên. Lượt sau hạ chỏm yên riêng làm yên xuyên vào ngựa, đã áp dụng biến đổi chung cho hai bề mặt. Đã sửa kích thước mảng góc xoay SciPy và đường dẫn import riding. Không dùng ride2 để kết luận do bước đặt tay bị lỗi. Xem logs/ride1.log, checks.log, checks2.log, ride6.log, test1.log cho các quân ngoài Mã, test5.log cho Mã, contact5.log, verified.log và browser.log.

### Tái lập

Blender 5.3.0 02f0899d78e3, bpy, mathutils BVH, Python ngoài 3.14.2, NumPy 2.4.4, SciPy 1.17.1, scikit-image 0.26.0, Pillow 12.2.0, Node 24.22.3 và Chrome 158.0.8127.108. Các bước đã chạy theo nhóm, chưa chạy lại nguyên khối từ thư mục trống.


```powershell
$repo = "D:\Wizard's Chess"
$o = "$repo/validation/latest/m3b-r9c-repeat"
$d = "blender/scripts/m3b"
$s = "$d/poses"
$bl = "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe"
New-Item -ItemType Directory -Path "$o/views","$o/logs","$o/masters" -ErrorAction Stop
function Invoke-PoseStudy($task, $names) {
  & $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/$task.py" -- $o @names
  if ($LASTEXITCODE) { throw $task }
}
python "$d/../m3a/hash_inputs.py" $repo "$repo Assets" "$repo 3d" $o
Invoke-PoseStudy collect @()
$names = @('king','bishop','magic','rook','knight')
python "$s/hands.py" $o @names
python "$s/hands.py" $o knight-rest bishop-rest
python "$s/masters.py" $o
python "$s/pose.py" $o @names
python "$s/metrics.py" $o
Invoke-PoseStudy local_check @('knight')
Invoke-PoseStudy test $names
Invoke-PoseStudy ride_check @('knight')
Invoke-PoseStudy contact $names
Invoke-PoseStudy study $names
Invoke-PoseStudy study @('rook','knight','--detail')
Invoke-PoseStudy study @('horse','bishop_book','bishop_crozier','king_sword','rook_sword','rook_shield','knight_shield','knight_spear','--masters')
Invoke-PoseStudy study @('knight','bishop','rook','--rest')
Invoke-PoseStudy verify @('all')
python "$s/review.py" $o
node "$d/browser.mjs" $repo $o --poses
python "$d/../m3a/hash_inputs.py" $repo "$repo Assets" "$repo 3d" $o --after
python "$s/audit.py" $o
```

## Điểm cần người duyệt quyết định

Duyệt tỷ lệ mới, độ tự nhiên của bàn tay, hình dáng trượng, vị trí khiên và tư thế cưỡi trước khi chuyển Đợt 6.
