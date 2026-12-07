# M2 · Duyệt dáng ngồi và hai tay Hậu Lewis

## Phạm vi và trách nhiệm

Lượt duyệt mỹ thuật của [PR #7](https://github.com/tuannk2722/Wizard-s-Chess/pull/7) áp dụng [VIS-01, VIS-03, DEMO-04, ASSET-02/03/07 và PIPE-08](../SPEC.md). Chủ dự án yêu cầu dáng ngồi theo đúng scan, màu ngà nâu, hai tay có bàn tay và có thể duỗi khi với. Codex phụ trách kỹ thuật, điêu khắc bằng Blender, QA và tự rà soát. Chủ dự án duyệt hình trước khi làm chuyển động lấy ngai trên mesh này.

## Mẫu và cách dựng

Bản quét *A queen from the Lewis chessmen* của The British Museum cung cấp hình dáng, da mặt, vương miện, nếp áo, ngai, chi tiết ngón và albedo. Tệp nguồn có SHA-256 `1519c5c94de8d4a53726e5b9b426b7352198b098fb4a7713befa33610c758826`. Giấy phép của scan và bản chuyển thể là CC BY-NC-SA 4.0. Chi phí dịch vụ tạo model là 0 credit. [Hồ sơ nguồn](https://sketchfab.com/3d-models/a-queen-from-the-lewis-chessmen-af096aa7ca934f84b6d64c89a8e312d4)

Các mẫu tại 56,3–56,8 giây cho thấy cổ tay đi về phía ngai khi vai xoay. Khoảng 58,6–59,0 giây cho thấy tay đỡ phần ngai sau cú quét. Bộ ảnh cận tay–má và tay–cổ áo trong reference pack quyết định chi tiết bề mặt nhìn thấy khi ngồi. Lòng bàn tay, khoảng giữa các ngón, má sau lòng tay và lớp áo dưới tay áo là phần phục dựng. [Clip tham chiếu](https://www.youtube.com/watch?v=nwujZ8M_tDo&t=56s)

`QueenUnified` dùng cùng một mesh ở tư thế ngồi và duỗi tay. `ThroneUnified` là một khối độc lập. Cả hai giữ UV ngoài và màu scan. Bề mặt khuất có màu lấy mẫu từ ảnh scan. Khi mở tay, shape key `ReleaseArms` phục hồi thể tích má và vải trong khi xương vai, khuỷu và cổ tay điều khiển tay. Clip chẩn đoán `Arm_Range_Of_Motion` đi từ khung 0 đến 24 ở 30 fps. Các ngón theo xương bàn tay. Thao tác khép các ngón quanh thành ngai thuộc lượt duyệt động tác nắm.

## Mở bằng chứng trên máy dự án

Thư mục `validation/latest/m2-seated-rig/` chứa các tạo tác sau.

| Tệp | Nội dung |
|---|---|
| `01-tu-the-ngoi.jpg` | Scan và mesh có rig ở chính diện, mặt bên và góc ¾, cùng máy và tỷ lệ, kèm vùng chồng đường bao |
| `02-ban-tay-va-khuyu.jpg` | Tư thế tay áp má, duỗi hai khuỷu, lòng tay và mu tay của cả hai bên |
| `03-thu-duoi-tay.mp4` | Phát chậm bài thử từ GLB trong Chrome, có dừng ở hai đầu |
| `lewis-seated.blend`, `lewis-seated.glb` | Master và bản xuất có rig và bài thử biên độ |
| `seated-mesh.json`, `silhouette.json`, `arm-test.json`, `glb-validation.json`, `browser-seated.json` | Hash, topology, số pixel, giao cắt, góc khuỷu và số đo từ trình duyệt |

## Tái lập

Chạy trong worktree chứa các script của lượt duyệt. Đặt `$blender` tới Blender 4.5.9 LTS cục bộ. Python ngoài Blender cần Pillow và NumPy cho bước ghép bảng ảnh.

```powershell
$queen = "D:\Wizard's Chess Assets\a_queen_from_the_lewis_chessmen_reference_pack\00_source\a_queen_from_the_lewis_chessmen.glb"
$out = "D:\Wizard's Chess\validation\latest\m2-seated-rig"
& $blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python blender/scripts/lewis_seated_master.py -- $queen $out
& $blender -b --factory-startup --disable-autoexec "$out/lewis-seated.blend" --python-exit-code 1 --python blender/scripts/review_lewis_seated.py -- $queen $out
python blender/scripts/sheet_lewis_seated.py $out
Push-Location web-preview
npm ci --ignore-scripts --no-fund
npm run build
npm run smoke
npm run smoke:m1
node scripts/check-seated.mjs $out
Pop-Location
```

## Kết quả tự rà soát

Blender 4.5.9 LTS ghi nhận Hậu và Ngai mỗi bên một vỏ kín. Hai mesh có 0 giao cắt ở tư thế ngồi. Trong 25 khung kiểm tra, các mặt thuộc bàn tay theo xương có trọng số lớn nhất không xuyên vùng đầu và cổ. Hai khuỷu duỗi đến 165,9°. Đường bao trùng 99,999% ở chính diện, 99,674% ở mặt bên và 99,999% ở góc ¾. Các chỉ số chỉ đo hình chiếu. Chrome 158 phát và tua lại GLB. Validator có 0 lỗi và một cảnh báo NODE_SKINNED_MESH_NON_ROOT. Build, smoke M0 và smoke M1 đều đạt. Đã sửa lỗi ngón bị mắc vào má khi rời mặt, mặt khuất xuất nhầm vật liệu và sai chuyển đổi màu sRGB. Bài thử dừng ở biên độ tay, còn động tác chịu tải khi nắm ngai chờ lượt sau.

SHA-256 GLB là 4a204a3927eabf54d99fbb1d0a8874ae1a7d0d11ef5d02f63ffe283389f07b66. SHA-256 Blender là 5c47ef1528161a0327534761a31015c87620869484175bd4c5fc1ce8eedf060e.
