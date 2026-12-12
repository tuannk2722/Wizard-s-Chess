# M3B R6c và R7 · Bụng ngựa và quai khiên

Chủ dự án duyệt dáng R6b, yêu cầu tăng nhẹ độ tròn hai hông bụng và triển khai ngay hạng mục kế tiếp. Theo nhóm 4 của kế hoạch M3A, sau yên và bàn đạp là các quai sau khiên Xe và Kỵ sĩ. Liên quan SPEC §6.3, §6.6, §11–12, PIPE-03/07/08. Codex thực hiện, kiểm thử và tự rà soát trên nhánh feat/r6c-r7 từ da068d5. Chờ chủ dự án duyệt hình dáng. Chưa có đánh giá độc lập.

## Kết quả

- D:\Wizard's Chess\validation\latest\m3b-r6c chứa knight_horse.blend, review.png và README.md. Tăng bề ngang bụng tại dải đo từ 13,39 lên 14,43 mm bằng trường dịch chuyển X giảm dần về biên. Mỗi bên tăng tối đa 0,52 mm, vạt yên theo tối đa 0,19 mm. Giữ Y, Z và đối chiếu toàn bộ lưới với R6b. Sáu lưới kín, không phát hiện tự cắt hay xuyên yên. Lặp lại kiểm tra bàn đạp và giày R4.
- D:\Wizard's Chess\validation\latest\m3b-r7 chứa rook_shield.blend, knight_shield.blend, review.png, sections.png và README.md. Nới riêng hai vòm của từng bản sao. Ban đầu cữ của Xe còn gặp mép dưới và trên. Chỉnh độ cong và góc cữ để kiểm đủ 55 mốc từ 0 đến 27 mm, bước 0,5 mm. Mỗi quân đạt cả 55 mốc và 3.600 tia kiểm thêm trên tiết diện elip. Khe theo đỉnh cữ tại mốc cuối 0,434 mm với Xe và 0,172 mm với Kỵ sĩ. Một mặt gấp ngược trên mỗi bản nghỉ gây tổng cộng ba cặp tự cắt trùng chỉ số với bản thử. Chỉnh ba đỉnh trên mỗi bản sao, giữ nguyên chiều sâu nổi của vùng sửa. Bản cuối không phát hiện cặp tự cắt. Xem thông số, giới hạn và danh sách duyệt trong README.md mỗi thư mục.

Giữ các bản trước. Hai bộ có logs, SHA256SUMS.txt, GLB xem thử và JSON. Đối chiếu 1.968 tệp trước và sau, không thay nguồn. Kiểm SHA-256 riêng cho các đầu vào dẫn xuất. Không đổi runtime, UV, texture hoặc rig. Chưa kiểm tư thế cưỡi, độ tì khi khép ngón hay động học. Chưa chuyển sang nhóm 5.

## Tái lập

Chạy từ thư mục gốc nhánh trên Windows. Cần dữ liệu M3B, R4, R6, R6b, các kho nguồn liền kề và gói web-preview cục bộ. Mỗi lệnh yêu cầu tên đầu ra mới. Các lệnh tạo lại dữ liệu kiểm và ảnh, phần nhận xét README.md được viết riêng.

```powershell
.\blender\scripts\m3b\repeat_geometry.ps1 -Repo "D:\Wizard's Chess" -Task belly -RunName m3b-r6c-verify
.\blender\scripts\m3b\repeat_geometry.ps1 -Repo "D:\Wizard's Chess" -Task shields -RunName m3b-r7-verify
```

Đã chạy các bước riêng lẻ. Dùng hash_inputs.py trước và sau, dùng chung ảnh chụp nguồn đầu vào. R6c chạy belly, fit, boots, study, belly_plate với --drape ở các bước Blender. R7 chạy freeze, study, verify, oval, review. Cả hai chạy browser.mjs theo nhóm và audit.py. Kiểm cú pháp Python, Node, PowerShell và diff. Chưa chạy lại từ đầu hai lệnh gộp. Blender 5.3.0 bản 02f0899d78e3 chạy nền với --factory-startup --disable-autoexec. Dùng bpy, bmesh, mathutils, BVHTree, Python 3.14.2, NumPy 2.4.4, SciPy 1.17.1, Pillow 12.2, Node 24.22.3, Three.js, Chrome và glTF Validator. Không có lỗi hoặc cảnh báo của glTF Validator. Không phát sinh phí dịch vụ.
