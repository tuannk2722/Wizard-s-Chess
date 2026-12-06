# M2 · Hậu và mã từ bản quét Lewis

## Phạm vi và nguồn

Chủ dự án yêu cầu dùng đúng hai scan, giữ màu ngà nâu của hậu và kế thừa động tác đã duyệt ở M1. Codex phụ trách phân tích, dựng, kiểm thử và tự rà soát trên nhánh xuất phát từ `9c04f6e`. Chủ dự án duyệt ngoại hình và chuyển động. Không dùng dịch vụ tạo model. Chi phí nhà cung cấp 0 credit.

| Tác phẩm của The British Museum | SHA-256 của GLB đầu vào | Cách sử dụng |
| --- | --- | --- |
| [A queen from the Lewis chessmen](https://sketchfab.com/3d-models/a-queen-from-the-lewis-chessmen-af096aa7ca934f84b6d64c89a8e312d4) | `1519c5c94de8d4a53726e5b9b426b7352198b098fb4a7713befa33610c758826` | Giữ bản ngồi nguyên khối. Bản chuyển động tách ngai, giữ vương miện cứng, gắn rig và bổ sung bề mặt áo, chân, tay bị khuất. |
| [A knight from the Lewis chessmen](https://sketchfab.com/3d-models/a-knight-from-the-lewis-chessmen-4fc9d8d3be2d4284bcf64411891c1f2d) | `f8e9f737547de339f722e4de717185bff95661a445860eceae0b76499121d7e4` | Giữ ngựa và kỵ sĩ nguyên tư thế. Cắt bản sao thành các mảnh có mặt trong riêng cho cú va chạm. |

Giấy phép ghi trong cả hai GLB là **CC BY-NC-SA 4.0**. Các bản chuyển thể của hai scan trong lab dùng cùng giấy phép. Bộ ảnh sản xuất và các GLB chuyển thể được dựng cục bộ. Quyền phát hành hoặc thương mại hóa còn mở theo ADR-003. [Điều khoản giấy phép](https://creativecommons.org/licenses/by-nc-sa/4.0/)

## Đối chiếu chuyển động

Codex xem 50 mẫu trong trình phát Chrome, từ 54,8 đến 59,7 giây, cách nhau 0,1 giây, rồi xem cận vùng hậu và ngai. Các thời điểm là mốc trên trình phát. Sai số lấy mẫu ít nhất một khung của nguồn. [Clip chính thức, từ giây 55](https://www.youtube.com/watch?v=nwujZ8M_tDo&t=55s)

| Thời gian | Điều nhìn thấy và hệ quả khi dựng |
| --- | --- |
| 54,8–55,7 s | Mã sáng ở tiền cảnh trái. Hậu tiến tới khi còn ngồi. Hai quân có kích thước nhỏ so với bàn tay người ở hậu cảnh. |
| 55,8–56,3 s | Hậu nhô lên, ngai lộ ra sau lưng. Vạt dài phủ sát bàn. Giữ một lớp váy liên tục quanh các khớp chân. |
| 56,4–57,2 s | Hậu nghiêng, đưa tay ra trước rồi xoay lưng về máy. Ngai nghiêng ra ngoài thân. Bàn tay phía xa bị che một phần. |
| 57,3–57,8 s | Thân quay qua trước mã, đầu ngai tạm khuất. Hình đầu và đường vai vẫn đọc được qua góc nghiêng. |
| 57,9–58,4 s | Cắt sang góc gần từ sau mã. Ngai đi ngang ở 58,1–58,2 s. Mã nghiêng/vỡ rõ ở 58,3–58,4 s. Bản lab lấy hai bố cục làm góc đối chiếu, giữ marker M1 ở khung 70. |
| 58,5–59,1 s | Hậu giữ ngai bên kia thân, đầu ngai hạ nhẹ; phim cắt sang người chơi. Đặt ngai và ngồi lại tại e5 là phần hồi phục của lab. |

## Tái lập trên Windows

Từ gốc repo, dùng Blender CLI 4.5.9 LTS. Các đầu ra cục bộ nằm dưới `validation/latest/m2-scan/`. Tệp `intact-reference.blend` giữ hai scan nguyên hình học để so sánh. Tệp `lewis.blend` chứa rig chuyển động và ngai đã tách. Bản M1 tiếp tục dùng đường dẫn lab mặc định.

```powershell
$blender = '.\.local-tools\blender-4.5.9-windows-x64\blender.exe'
$queen = "D:\Wizard's Chess Assets\a_queen_from_the_lewis_chessmen_reference_pack\00_source\a_queen_from_the_lewis_chessmen.glb"
$knight = "D:\Wizard's Chess 3d\a_knight_from_the_lewis_chessmen.glb"
& $blender --background --factory-startup --disable-autoexec blender/scenes/m1-proxy.blend --python-exit-code 1 --python blender/scripts/m2_lewis.py -- $queen $knight validation/latest/m2-scan
& $blender --background --factory-startup --disable-autoexec validation/latest/m2-scan/lewis.blend --python-exit-code 1 --python blender/scripts/check_lewis_contact.py
cd web-preview
npm.cmd ci --ignore-scripts --no-fund
npm.cmd run build
npm.cmd run smoke
npm.cmd run smoke:m1
node scripts/promote-lewis.mjs
node scripts/lewis-smoke.mjs
npm.cmd exec -- vite preview --host 127.0.0.1 --outDir ../validation/latest/lewis-web
```

Mở `/lab.html?asset=lewis` ở địa chỉ loopback do Vite in ra. Script xác thực GLB và mã băm trước khi sao chép sang bản xem cục bộ. Bảng ảnh `poses.jpg`, video `film.mp4` ở tốc độ thường, `side.mp4` ở 0,5× và `browser.json` nằm cạnh scene. Đường cắt ở vạt áo và tay là các điểm cần xem khi chấm tư thế đứng; màu hậu ngà nâu khác màu đỏ của phim theo lựa chọn của chủ dự án.

## Kết quả trên bản xuất đã xem

| Phạm vi | Kết quả |
| --- | --- |
| VIS-01, VIS-03, ASSET-02, ASSET-03 | Đã xem tám tư thế từ bốn góc trong Chrome. Bản ngồi dùng hình học nguyên khối ở khung 0 và 120. Bản đứng vẫn lộ ranh giới ở tay áo và vạt áo. Các bề mặt bị khuất trong cả phim và scan là phần tái dựng. Còn chờ duyệt mỹ thuật. |
| ASSET-04, ASSET-05 | Chrome 158.0.8127.108 phát clip `Queen_Capture_Throne` dài 4 giây, một sự kiện Impact, tám mảnh. Blender 4.5.9 xác nhận lần giao nhau đầu tiên giữa ngai và mã ở khung 70 sau khi kiểm tra mọi khung từ 0. |
| VIS-06, ASSET-07 | GLB 50.408.556 byte, SHA-256 `3010755f91259f11591f99e694de21d13cf08075dd35b3342f47f88733e8fca1`. SHA-256 của hai ảnh nhúng khớp texture nguồn. Validator ghi 0 lỗi và 5 cảnh báo `NODE_SKINNED_MESH_NON_ROOT` về transform cha của mesh có skin. Đã kiểm tra playback trên Chrome. |
| Hồi quy | Build Vite thành công. Smoke M0 render và trả 404 đúng khi thiếu asset. Smoke M1 đạt T-01, kiểm tra số T-02, T-03 và điều khiển lab. |
| Scene tái dựng | SHA-256 của `lewis.blend` đã mở lại là `bdda32e82641f7efde8054cb4322b112e212110b9d8db2ea7b2bf1fdcaf43fb4`. |

Bản thử tách cứng làm lộ đường cắt lớn khi vung. Bản hiện tại bổ sung hình học bên trong, vạt váy liền và dùng scan ngồi nguyên khối ở hai đầu clip. Góc phim đã được lùi ra sau khi bảng ảnh đầu tiên cho thấy vương miện bị cắt. Mức khớp 1:1 khi chuyển động vẫn chưa được xác nhận.
