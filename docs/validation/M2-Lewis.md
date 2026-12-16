# M2 · Hậu và mã từ bản quét Lewis

Lượt duyệt dáng ngồi và bàn tay trên master dựng từ scan được ghi ở [hồ sơ dáng ngồi M2](M2-dang-ngoi.md).

## Phạm vi và nguồn

Chủ dự án yêu cầu dùng đúng hai scan, giữ màu ngà nâu của hậu và dựng lại nhịp từ đoạn phim tham chiếu. Codex phụ trách phân tích, dựng, kiểm thử và tự rà soát trên nhánh xuất phát từ `9c04f6e`. Chủ dự án duyệt ngoại hình và chuyển động. Không dùng dịch vụ tạo model. Chi phí nhà cung cấp 0 credit.

| Tác phẩm của The British Museum | SHA-256 của GLB đầu vào | Cách sử dụng |
| --- | --- | --- |
| [A queen from the Lewis chessmen](https://sketchfab.com/3d-models/a-queen-from-the-lewis-chessmen-af096aa7ca934f84b6d64c89a8e312d4) | `1519c5c94de8d4a53726e5b9b426b7352198b098fb4a7713befa33610c758826` | Giữ scan đối chứng. Dựng một tượng hậu có khuôn mặt được phục hồi và áo chuông liên tục, cùng một ngai đặc có phù điêu. Bản chuyển động dùng hai mesh này trong suốt clip. |
| [A knight from the Lewis chessmen](https://sketchfab.com/3d-models/a-knight-from-the-lewis-chessmen-4fc9d8d3be2d4284bcf64411891c1f2d) | `f8e9f737547de339f722e4de717185bff95661a445860eceae0b76499121d7e4` | Giữ ngựa và kỵ sĩ nguyên tư thế. Chia bản sao theo ô Voronoi, lấy mặt trong làm vật liệu đá mới lộ khi vỡ. |

Giấy phép ghi trong cả hai GLB là **CC BY-NC-SA 4.0**. Các bản chuyển thể của hai scan trong lab dùng cùng giấy phép. Bộ ảnh sản xuất và các GLB chuyển thể được dựng cục bộ. Quyền phát hành hoặc thương mại hóa còn mở theo ADR-003. [Điều khoản giấy phép](https://creativecommons.org/licenses/by-nc-sa/4.0/)

## Đối chiếu chuyển động

Codex xem 50 mẫu trong trình phát Chrome, từ 54,8 đến 59,7 giây, cách nhau 0,1 giây, rồi xem cận vùng hậu và ngai. Các thời điểm là mốc trên trình phát. Sai số lấy mẫu ít nhất một khung của nguồn. [Clip chính thức, từ giây 55](https://www.youtube.com/watch?v=nwujZ8M_tDo&t=55s)

| Thời gian | Điều nhìn thấy và hệ quả khi dựng |
| --- | --- |
| 54,8–55,7 s | Mã sáng ở tiền cảnh trái. Hậu tiến tới khi còn ngồi. Hai quân có kích thước nhỏ so với bàn tay người ở hậu cảnh. |
| 55,8–56,3 s | Hậu nhô lên, ngai lộ ra sau lưng. Vạt dài phủ sát bàn. Giữ một lớp váy liên tục quanh các khớp chân. |
| 56,4–57,2 s | Hậu nghiêng, đưa tay ra trước rồi xoay lưng về máy. Ngai nghiêng ra ngoài thân. Bàn tay phía xa bị che một phần. |
| 57,3–57,8 s | Thân quay qua trước mã, đầu ngai tạm khuất. Hình đầu và đường vai vẫn đọc được qua góc nghiêng. |
| 57,9–58,4 s | Cắt sang góc gần từ sau mã. Ngai đi ngang ở 58,1–58,2 s. Mã nghiêng/vỡ rõ ở 58,3–58,4 s. Bản lab dùng hai bố cục, đổi góc khi Hậu bắt đầu vung. |
| 58,5–59,1 s | Hậu giữ ngai bên kia thân, đầu ngai hạ nhẹ; phim cắt sang người chơi. Bản 0.3.0 giữ tư thế sau khi ghìm ngai. |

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
& $blender --background --factory-startup --disable-autoexec --python-exit-code 1 --python blender/scripts/m2_lewis.py -- $queen $knight "$master/queen_step1.blend" $lab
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

## Chuyển động và va chạm 0.3.0

Ở bản 0.2.0, shape key kéo phần trước của váy ra xa trong khi hạ thân gần như đồng đều. Điểm lắp của ngai phụ thuộc vào tư thế khởi tạo proxy. Thay đổi nhịp mà giữ hai điều kiện này sẽ tiếp tục kéo tà vào mặt ghế khi ngồi và chặn vai khi đứng. Bản 0.3.0 dùng tọa độ của ngai để gập váy qua cạnh trước và thu lưng dưới. Hậu và ngai dùng cùng một đường trượt 24 khung. Hậu dịch ra phía trước trước khi xoay, trong khi gấu váy vẫn sát bàn. Hai cánh tay dùng bài toán IK hai đoạn với hướng gập khuỷu tay định trước và nắm mép trên của tựa. Đầu và ngực xoay trễ hơn hông lần lượt ba và hai khung.

| Khung tại 30 FPS | Động tác |
| --- | --- |
| 0–24 | Trượt tới trong tư thế ngồi, biên độ nhích nhỏ dần khi dừng. |
| 24–45 | Thân nhô lên khỏi ghế, xoay và đưa hai tay tới mép trên tựa. |
| 45–63 | Nâng ngai sang bên, nghiêng về trước để thân và váy tách khỏi cạnh ghế. |
| 63–72 | Cung quét ngang dùng hàm S bậc năm, lấy mẫu vào GLB ở 30 FPS. Impact ở khung 68, gần đỉnh tốc độ. |
| 72–96 | Quét qua đích, hạ đầu ngai và ghìm lại ở tư thế đứng cầm ngai. |

Các cell lớn phân bố qua thân ngựa và kỵ sĩ, các cell nhỏ tập trung gần vùng va chạm. Phù điêu ngoài dùng UV gốc. Mặt gãy có vật liệu riêng và nhiễu nhẹ trong tam giác, giữ mép ngoài. Runtime chạy Rapier 0.19.3 theo bước 1/60 s, chuẩn hóa đơn vị theo độ rộng ô cờ. Mặt bàn có ma sát 0,78 và độ nảy 0,18. Xung lực lấy từ hướng chuyển động của ImpactSocket, theo khoảng cách đến điểm chạm và khối lượng từng mảnh. Tại lần lấy mẫu Impact đầu tiên, lab mô phỏng phần còn lại của clip và giữ dãy transform. Tua ngược, đổi tốc độ và pause dùng cùng dãy mẫu. Mỗi world Rapier được giải phóng sau khi chạy xong. Reset và skip xóa bộ đệm, và lượt phát mới dùng lại điểm xuất phát. FX gồm 44 hạt bụi có kích cỡ khác nhau và đèn chớp ngắn ở điểm chạm.

Giữ bản quét đứng yên đối chứng trong `intact-reference.blend`. Nhịp và tư thế kết thúc dựa trên phần nhìn thấy trong ảnh phim 0:55–1:00. Khuôn mặt dưới bàn tay và mặt trong ngai vẫn là vùng tái dựng bằng Blender. Chi phí nhà cung cấp 0 credit.

## Kết quả kiểm thử bản 0.3.0

| Phạm vi | Kết quả đã đo |
| --- | --- |
| Hình học tư thế ngồi và đứng dậy | Blender 4.5.9 LTS kiểm tra giao nhau giữa bề mặt Hậu và Ngai ở toàn bộ 97 khung, từ 0 đến 96. Không phát hiện cặp tam giác giao nhau giữa hai mesh. Gấu váy sát mặt bàn trong các tư thế lấy mẫu. |
| Chuyển động | Ngai chạm Mã lần đầu tại khung 68 (2,267 s). Tốc độ socket đo từ khung trước là 0,831 m/s. Mép thấp nhất của ngai ở khung 63 cách bàn 19,6 mm, khoảng 22% chiều cao ngồi. Sai lệch tay nắm lớn nhất 0,113 mm trong cả Blender và Chrome. |
| PHYS-01/02/04/05 | 22 mảnh, khối lượng từ 0,29 đến 6,00 g. Sai lệch vị trí tại Impact so với transform ghép gốc dưới 0,01 mm. Kiểm tra tua ngược rồi phát lại cho cùng transform ở thời điểm đã lấy mẫu. Chrome 158.0.8127.108 chạy 21 vòng có bước thời gian lớn ở 0,5×, 1× và 2×, một Impact mỗi vòng, reset và skip dọn mảnh. Thêm một lượt phát qua nút Play trên tab. |
| ASSET-07 | GLB 26.812.564 byte, 0 lỗi xác thực, 1 cảnh báo `NODE_SKINNED_MESH_NON_ROOT`. SHA-256 `1319f9f62f3fcd482812a878befacb1c8a980a240846afe1069f6ce5647162f0`. Scene lab SHA-256 `a7c087d06b468b937e75d74ed4a9fa7a71fa07787ec69c2953abdcc718b7e8fd`. |
| Hồi quy | `npm ci`, build Vite, smoke M0 và smoke M1 đạt trên Windows. Lượt tạo bằng chứng thực chạy ở cả góc phim và góc nghiêng. |

Các phép đo giao nhau tính ở các khung nguyên của clip, phép đo độ cao báo theo các tư thế đã lấy mẫu. Cổng này còn cần chủ dự án đánh giá dáng Hậu và thời điểm đánh bằng mắt từ video và lab.
