# M3B R3 · Tỷ lệ từ eo đến đùi

Chủ dự án yêu cầu rút ngắn phần hông và háng đang quá dài dưới đai của năm nhân vật. Codex thiết kế, thực hiện, kiểm thử và tự rà soát trên nhánh `feat/m3b-waist-fit` từ R2 `339d720`. Chủ dự án duyệt tạo hình riêng. Phạm vi thuộc SPEC §6.3, §6.6, §11–12 và PIPE-03/07/08. Không thay đổi hợp đồng runtime, không phát sinh chi phí hoặc dùng dịch vụ tạo tài nguyên.

## Cách chỉnh

Dùng mép nối vạt bên dưới đai làm mốc. Với Hậu và Xe, đường đai khó phân biệt với nếp áo nên dùng đường nối eo của R2. Mỗi nhân vật có mục tiêu riêng về chiều cao từ eo đến điểm tách đùi, độ rộng hông, độ cong phía sau và độ đầy mặt trong đùi. Tỷ lệ dưới áo là lựa chọn tạo hình suy ra từ thân và chân hiện có. Hình quét tượng không cung cấp số đo bên trong.

[Script tạo dáng](../../blender/scripts/m3b/garments/pelvis.py) chỉ chia nhỏ cạnh trong vùng quần cần chỉnh, nội suy cao độ đơn điệu, làm mượt đường bao từ đỉnh hông xuống đùi rồi cố định phần còn lại. Bảo toàn eo, vạt, đầu gối, giày và tư thế đứng của R2. Các mặt quần dựng lại chưa có UV sản xuất. Không sửa lớp UV hiện hữu.

## Chạy lại và kiểm tra

Dùng PowerShell từ thư mục gốc của nhánh này, có sẵn bản R2 bên cạnh thư mục kết quả và các gói của web-preview ở dự án chính. Thay tên thư mục đầu ra khi chạy lại để giữ bằng chứng. Môi trường thực tế dùng Blender 5.3.0 bản 02f0899d78e3, Python 3.14.2, NumPy 2.4.4, SciPy 1.17.1, Pillow 12.2.0, Node 24.22.3 và Chrome cục bộ.

```powershell
$repo = "D:\Wizard's Chess"
$bl = "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$a = "$repo\validation\latest\m3a"
$o = "$repo\validation\latest\m3b-r3-repeat"
$s = (Resolve-Path blender/scripts/m3b/garments).Path
New-Item -ItemType Directory -Path "$o\logs" -ErrorAction Stop
python blender/scripts/m3a/hash_inputs.py $repo "$repo Assets" "$repo 3d" $o
python "$s/pelvis.py" $o
& $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/waist_scene.py" -- $a $o
& $bl --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/waist_check.py" -- $a $o
node "$s/../browser.mjs" $repo $o --waist
python blender/scripts/m3a/hash_inputs.py $repo "$repo Assets" "$repo 3d" $o --after
python "$s/waist_report.py" $o --verify
python -m compileall -q $s
node --check "$s/../browser.mjs"
git diff --check 339d720...HEAD
git diff --check origin/main...HEAD
```

Xem `D:\Wizard's Chess\validation\latest\m3b-r3\README.md` và `review.png` để đối chiếu năm cặp ảnh. Thư mục có các tệp Blender, ảnh nhiều hướng, số đo, GLB kiểm tra, nhật ký và SHA-256. Bản GLB tạm chỉ dùng để kiểm tra hình học trên WebGL. Lần đầu, Chrome bỏ qua giày ngoài khung ảnh cận nên đếm thiếu 4.736 tam giác của Hậu. Chế độ `--waist` giữ cả lưới ngoài khung để đối chiếu số lượng sau khi ẩn vạt. Blender báo thuộc tính `Material.use_nodes` sẽ ngừng hỗ trợ ở 6.0 khi xuất bản tạm. Bản lưu Blender vẫn dùng vật liệu R2.

## Điểm chờ duyệt

Xem độ cao háng, đường chuyển hông xuống đùi và độ đầy phía sau của từng quân. Kiểm tra hình học ở tư thế đứng chỉ xác nhận khoảng hở tĩnh. Chưa chạy rig, bước đi, ngồi hoặc cưỡi ngựa. Chưa có đánh giá độc lập hoặc nghiệm thu của chủ dự án.
