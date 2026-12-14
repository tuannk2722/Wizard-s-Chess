# M3B-R9e — Quai khiên, tay Vua, thân giáo và dây bàn đạp

> Cập nhật trực tiếp R9e theo yêu cầu chủ dự án. Khiên Xe rộng hơn với mép trên cong, mũi giáo Mã nhỏ và nhọn hơn. Xem views/rook-face.png và views/knight-tip.png. Các số liệu QA, ảnh đối chiếu và SHA256SUMS.txt bên dưới thuộc lần xuất trước hai thay đổi này. Không chạy lại bộ kiểm thử.

## Phạm vi

Yêu cầu trực tiếp của chủ dự án trên nền R9d, nhánh `feat/r9e-contact` từ `22f793b`. Theo [SPEC](../SPEC.md) §6.3, §6.6, §11–12, PIPE-03/07/08. Bằng chứng tại `D:\Wizard's Chess\validation\latest\m3b-r9e`. Các tệp king, rook, knight có cả BLEND và GLB. Năm BLEND trong masters chứa thay đổi chuẩn của đợt này, gồm bộ ngựa với hai dây mới. Giữ bản cũ riêng.

## Bàn giao giữa các vai trò

Chủ dự án xác định bốn chỉnh sửa. Codex thiết kế, triển khai, kiểm thử, xem ảnh Blender và ảnh trình duyệt, tự rà soát diff. Chưa có review độc lập hay phê duyệt R9e. Không phát sinh credit, không đổi ADR, chưa đưa vào runtime.

## Bằng chứng kiểm thử

Đơn vị mm. Đối chiếu shields.png với sections.png và views/*-rear.png. Hai chân trên và dưới của từng quai cùng dịch vào. Chỉnh cả phần mặt khiên đi theo quai để giảm khoảng trống với tay áo. Đo độ chênh theo trục dọc giữa hai đỉnh lưới nổi trên vùng đính, dùng cùng chỉ số đỉnh trước và sau trong masters/dimensions.json. Đây là mốc bề mặt, không phải tâm hình học của đinh.

| Quân | Quai nhỏ trước → sau | Quai lớn trước → sau | Khe ống tay trung vị trước → sau | Khoảng đo sau |
|---|---|---|---|---|
| Xe | 16,69 → 12,69 | 17,24 → 12,63 | 2,220 → 0,197 | 0,184–0,430 |
| Mã | 12,07 → 8,23 | 12,29 → 8,15 | 2,457 → 0,216 | 0,144–0,346 |

Khe là giá trị nhỏ nhất mỗi lát giữa ống tay và mặt trong, dùng 43 tia BVH tại mỗi trong 36 lát. Nếp gấp nhỏ khi dịch chân quai gây tự giao ở bản thử. Đã làm mượt cục bộ 7 đỉnh Mã và 50 đỉnh Xe. Kiểm tra lại sáu vùng lưới đã sửa đều có self_pairs bằng 0. Một số đường gợn nông và đinh hơi bầu dục còn thấy khi phóng lớn.

Trong review.png, tay phải Vua dịch lên 1,22, giữ hình bàn tay và điều chỉnh chuyển tiếp ống tay. Rút phần chuôi, chiều dài tổng 52,58 → 49,84, giữ nguyên lưỡi. Thân giáo Mã đều ở 37 dải mẫu ngang, khoảng 1,756 × 1,587 với biến thiên mỗi chiều dưới 0,001. Đã sửa cả chỗ phình sát đáy. Lưới người Xe và Mã giữ nguyên.

Dây thẳng tuyệt đối ở bản thử chạm chân. Giữ độ cong nhẹ để tránh bắp chân. Góc gãy lớn nhất giữa các đoạn đường tâm từ 61,19° còn 7,75°. Tỷ số chiều dài đường tâm trên dây cung từ 1,103 còn 1,021 ở cả hai bên. Khoảng cách lấy mẫu tại đầu nối từ 0,001 đến 0,00114. Xem tension.json và views/new-leather.png. Giữ nguyên ngựa, yên, khung bàn đạp và dáng cưỡi.

Các nhóm kiểm tra Vua 8, Xe 12, Mã 12, cưỡi 29 đều trả về 0 giao cắt. Mở lại 5 bản chuẩn và 3 cảnh, sai lệch tọa độ đạo cụ dưới 0,000008 sau biến đổi cứng. GLB trong Chrome đúng 4.092.665 / 4.287.363 / 5.583.482 tam giác tương ứng Vua / Xe / Mã, không lỗi hoặc cảnh báo. Xem verified.json, browser.json và *-browser.png. SHA-256 của 1.968 tệp nguồn không đổi theo source-integrity.json. SHA256SUMS.txt liệt kê các tệp bàn giao trừ chính nó. logs lưu cả lần thử và kết quả cuối, gồm relax, surfaces4, straps_final, staff_end, end_check, end_ride, verified và browser.

### Tái lập

Blender 5.3.0 (02f0899d78e3), Python 3.14.2, NumPy 2.4.4, SciPy 1.17.1, Pillow 12.2.0, Node 24.22.3. Chạy trong worktree với thư mục đầu ra mới cùng cấp R9d, đã tạo masters, logs và views. Các lệnh tương đương được gom theo bước.

```powershell
$repo="D:\Wizard's Chess"
$o="$repo/validation/latest/m3b-r9e"
$d="blender/scripts/m3b"
$s="$d/poses"
function RunStudy($task,$names) {
  & "C:/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --factory-startup --disable-autoexec --python-exit-code 1 --python "$s/$task.py" -- $o $names.Split(' ')
  if ($LASTEXITCODE) { throw $task }
}
python "$d/../m3a/hash_inputs.py" $repo "$repo Assets" "$repo 3d" $o
python "$s/refine.py" $o prepare king staff straps rook knight
RunStudy relax 'knight rook'
RunStudy surface_check 'knight_shield rook_shield king_sword knight_spear strapL strapR'
RunStudy tension knight
RunStudy test 'king rook knight'
RunStudy ride_check knight
RunStudy study 'king_sword knight_spear horse rook_shield knight_shield --masters'
RunStudy study 'king rook knight'
RunStudy study 'rook knight --detail'
RunStudy study 'rook knight --relief'
RunStudy study 'horse --tack'
RunStudy study 'knight --ratio'
python "$s/fit_sections.py" $o
python "$s/delivery.py" $o
RunStudy verify '--fit'
node "$d/browser.mjs" $repo $o --poses
python "$d/../m3a/hash_inputs.py" $repo "$repo Assets" "$repo 3d" $o --after
python "$s/check_refined.py" $o
python -m compileall -q "$s"
node --check "$d/browser.mjs"
git diff --cached --check
```

## Điểm cần người duyệt quyết định

Duyệt hình dáng hai quai, tay Vua và chi tiết Mã ở tư thế tĩnh. Chưa kiểm tra lực căng vật lý, chuyển động, rig hoặc tư thế khác. Dừng tại R9e.
