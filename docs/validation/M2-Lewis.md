# M2 · Hậu và mã từ bản quét Lewis

## Phạm vi và nguồn

Chủ dự án yêu cầu dùng đúng hai scan, giữ màu ngà nâu của hậu và kế thừa động tác đã duyệt ở M1. Codex phụ trách phân tích, dựng, kiểm thử và tự rà soát trên nhánh xuất phát từ `9c04f6e`. Chủ dự án duyệt ngoại hình và chuyển động. Không dùng dịch vụ tạo model. Chi phí nhà cung cấp 0 credit.

| Tác phẩm của The British Museum | SHA-256 của GLB đầu vào | Cách sử dụng |
| --- | --- | --- |
| [A queen from the Lewis chessmen](https://sketchfab.com/3d-models/a-queen-from-the-lewis-chessmen-af096aa7ca934f84b6d64c89a8e312d4) | `1519c5c94de8d4a53726e5b9b426b7352198b098fb4a7713befa33610c758826` | Giữ scan đối chứng. Dựng một tượng hậu có khuôn mặt được phục hồi và áo chuông liên tục, cùng một ngai đặc có phù điêu. Bản chuyển động dùng hai mesh này trong suốt clip. |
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

## Bản điêu khắc sau phản hồi PR #7

Chủ dự án yêu cầu sửa gốc hình học. Codex tiếp tục từ scene và script điêu khắc sơ bộ của dự án, thực hiện bằng Blender 4.5.9 LTS, kiểm tra hình học, xem ảnh cận và tự rà soát. Cổng mỹ thuật còn chờ chủ dự án.

Hậu dùng nửa má lộ rõ của scan làm đối chứng cho vùng bị bàn tay che. Vương miện và phần đầu trên giữ trọng số cứng. Áo choàng mới gồm cầu vai phủ ngực, khóa áo nổi, hai vạt có nẹp, nếp dọc và gấu áo chạm bàn. Khi ngồi xuống, shape key `SeatedDrape` thay đổi độ rủ trên cùng bề mặt. Hai tay có chuỗi xương tới cổ tay và bàn tay. Bone Heat trên lưới đơn giản hóa cung cấp trọng số cho vùng chuyển tiếp, sau đó áp mặt nạ để tay áo và thân váy có thể cử động độc lập.

Lưng ngoài và hoa bốn cánh hai bên ngai lấy mẫu từ scan. Hai xoắn ốc mặt trong, các đầu cuộn trên hai thành và dải chạm đan ở mặt trước là phần phục dựng. Bản dựng thử đầu lộ một gờ ngang ở cổ áo và mép răng cưa ở lưng ngai. Bản đã kiểm tra thu cổ áo dưới khăn trùm và lấy mẫu phù điêu theo hướng pháp tuyến trên khối đã đóng kín. Ở lượt đối chiếu sau, đã khôi phục phần khăn sau gáy bị cắt theo chiều sâu, kéo mép khăn xuống áo choàng và chụp riêng lưng hậu để xem chỗ tiếp giáp.

## Tái lập trên Windows

```powershell
$blender = '.\.local-tools\blender-4.5.9-windows-x64\blender.exe'
$queen = "D:\Wizard's Chess Assets\a_queen_from_the_lewis_chessmen_reference_pack\00_source\a_queen_from_the_lewis_chessmen.glb"
$knight = "D:\Wizard's Chess 3d\a_knight_from_the_lewis_chessmen.glb"
$master = 'validation/latest/m2-sculpt-master'
$lab = 'validation/latest/m2-sculpt-lab'
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python blender/scripts/m2_step1_sculpt.py -- $queen $master
& $blender --background --factory-startup --disable-autoexec blender/scenes/m1-proxy.blend --python-exit-code 1 --python blender/scripts/m2_lewis.py -- $queen $knight "$master/queen_step1.blend" $lab
& $blender --background --factory-startup --disable-autoexec "$lab/lewis.blend" --python-exit-code 1 --python blender/scripts/check_lewis_sculpt.py --python blender/scripts/check_lewis_contact.py
cd web-preview
npm.cmd ci --ignore-scripts --no-fund
npm.cmd run build
npm.cmd run smoke
npm.cmd run smoke:m1
node scripts/promote-lewis.mjs
node scripts/lewis-smoke.mjs
npm.cmd exec -- vite preview --host 127.0.0.1 --outDir ../validation/latest/lewis-web
```

Mở `/lab.html?asset=lewis`. Thư mục master chứa scene, GLB hai tượng và ảnh cận `08_face.png`, `09_mantle.png`, `10_throne_inner.png`, `11_throne_back.png`, `12_throne_side.png`. Thư mục lab chứa `intact-reference.blend` đối chứng, scene hoạt ảnh, bảng ảnh `poses.jpg`, video `film.mp4` (1×), `side.mp4` (0,5×) và `browser.json`. Ảnh và bản chuyển thể chỉ được xuất cục bộ.

## Kiểm thử bản điêu khắc 0.2.0

| Hạng mục | Kết quả |
| --- | --- |
| VIS-01/03, ASSET-02/03 | Hậu 64.996 đỉnh, ngai 48.002 đỉnh. Mỗi mesh có một thành phần liên thông, mọi cạnh có hai mặt và thể tích có dấu dương. Trên mesh ở tư thế gốc, kiểm tra BVH toàn bộ tam giác không tìm thấy cặp mặt không chung đỉnh nào xuyên nhau sau ba lượt làm trơn cục bộ trên hậu. 44.766 đỉnh nhận trọng số Bone Heat qua mặt nạ. Đầu và vương miện cứng trong kiểm tra trọng số. |
| ASSET-04/05 | Sai lệch lớn nhất giữa đầu bàn tay và điểm nắm là 0,0034 mm trong Blender, đo từng khung 32–102. Ngai chạm mã lần đầu ở khung 70. Chrome phát một sự kiện và hiển thị tám mảnh. |
| VIS-06, ASSET-07 | GLB lab 25.665.028 byte, SHA-256 `f38d8ead7dee6f9deb08e0bc1d07f496ff09625d9a09e7f73bb6cc0678250dc7`. Validator có 0 lỗi, 1 cảnh báo `NODE_SKINNED_MESH_NON_ROOT`. Script promote kiểm tra hai albedo đã bake và texture gốc của mã. Chi phí dịch vụ 0 credit. |
| Tạo tác gốc đã kiểm tra | Scene điêu khắc SHA-256 `6e591a5dc934bab951d73d1f188b891f04d48d8186926faea205c93263debd2e`. GLB đôi SHA-256 `51f06be5d3863c08a2ae710012ff08e79ac3aeca7abec14e833bc12330c3ee77`. |
| Hồi quy | Build Vite, smoke M0 và smoke M1 đạt trên Windows. Kiểm tra M2 dùng GLB thật và trình duyệt Chrome. |

Vùng má dưới bàn tay và mặt trong ngai không có đủ dữ liệu quan sát để xác nhận trùng bản gốc. Khi duyệt, xem đường viền má ở góc ba phần tư, độ rủ của vạt áo khi ngồi và độ sắc của các đầu cuộn quanh hoa bốn cánh.
