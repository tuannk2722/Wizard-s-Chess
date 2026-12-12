# M3B R9 · Đạo cụ và cữ tay

Chủ dự án duyệt R6d, R7, R8 và yêu cầu thực hiện R9. Codex thực hiện và tự kiểm tra trên feat/r9-props từ 9a1fb44. Chưa có đánh giá độc lập. Đối chiếu SPEC §6.3, §6.6, §11–12, PIPE-03/07/08 và nhóm 5 của M3A. Bằng chứng ở D:\Wizard's Chess\validation\latest\m3b-r9 gồm README.md, review.png, sections.png, clearance.png, JSON, logs, SHA256SUMS.txt và hai bộ Blender, GLB. Không sửa master, không tích hợp hoặc thay runtime.

Đo chín mẫu ở tỷ lệ hiện hành. Dùng tay và ống tay R4 tách rời, thử sách đóng bên trái và quyền trượng bên phải. Từ lần thử gần ngón cái, dịch sách về đầu ngón 1,95 mm để có vùng gần tay ở cả hai phía. Không phát hiện giao trong 21 mẫu mỗi cữ. Kiểm vị trí so với áo lễ R5c khi nghỉ và vén. Ống tay trái bắt đầu gặp vạt khi dịch cụm về áo 6 mm trong hệ thử. Với Vua, ghi tỷ lệ và hình chiếu có điều kiện. Cụm khiên R7 qua 17 mốc với vạt Xe và 13/17 mốc với ngựa R6d. Bốn mốc còn lại cấn bàn đạp trái. Chưa xác nhận khép ngón, tải sách, tầm với hay tư thế cưỡi. Không tự đổi tỷ lệ từ các cữ rời. Chờ duyệt cách đỡ sách.

## Tái lập từ gốc nhánh

```powershell
.\blender\scripts\m3b\repeat_geometry.ps1 -Repo "D:\Wizard's Chess" -Task props -RunName m3b-r9-repeat
```

Chạy từng bước riêng với Blender 5.3.0 02f0899d78e3 ở chế độ nền, --factory-startup --disable-autoexec. Dùng hash_inputs.py trước và sau, dimensions.py, bishop.py, clearances.py, study.py, browser.mjs --props, review.py và audit.py. Lần đầu sửa chuyển đổi kiểu Vector khi đọc tia. Nhật ký final.log là lượt bishop.py cuối. Dùng bpy, mathutils, bmesh, NumPy, BVH, tia, lát cắt, Pillow và Chrome. glTF Validator không báo lỗi hoặc cảnh báo, số mặt khớp sau mở. Kiểm cú pháp Python, Node, PowerShell, diff và liên kết. Chưa chạy lại lệnh gộp từ đầu. README.md được viết riêng. Không phát sinh phí dịch vụ.
