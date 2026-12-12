# M3B R6d và R8 · Hai sườn ngựa, ngai Vua và Hậu

Chủ dự án duyệt R7, yêu cầu tăng thêm độ tròn hai hông ngựa rồi thực hiện R8. Codex đảm nhiệm tạo hình, kỹ thuật, QA và tự rà soát trên feat/r6d-r8 từ 6696436. Chưa có đánh giá độc lập. Phạm vi theo SPEC §6.3, §6.6, §11–12, PIPE-03/07/08, ADR-010 và các giao diện K02, K06, Q01, Q02 của M3A. Chưa chuyển sang các đạo cụ khác, ghép nhân vật, rig, mô phỏng hay runtime.

## Kết quả và quyết định

- D:\Wizard's Chess\validation\latest\m3b-r6d có knight_horse.blend, review.png, width.png và README.md. Nới 1,14 mm mỗi sườn trên vùng rộng hơn R6c. Bề ngang tăng 14,43 → 16,70 mm. Yên liền vải nở theo. Lượt đầu có ba cặp tam giác tự cắt trong một nếp nhỏ của vạt. Chuyển sang dịch chuyển tuyến tính cục bộ tại nếp để các tam giác dài và ngắn giữ tương quan. Đã chạy lại kiểm tra, không còn tự cắt, không xuyên yên hay giày. Chiều cao bụng và vị trí bốn móng không đổi.
- D:\Wizard's Chess\validation\latest\m3b-r8 có king_throne.blend, queen_throne.blend, review.png, sections.png, hands.png và README.md. Giữ nguyên hai ngai tại các vùng tỳ do đủ chỗ cho cữ lớn hơn M3A. Sửa ba mặt gấp ngược trên bản sao bằng Shape Key riêng. Giữ Basis và UV. Thử cữ hông 41 vị trí, cẳng chân, bàn chân, hai tay và đoạn ống tay Hậu. Áo choàng đứng không đi theo phép tịnh tiến cứng xuống ghế. Cần bố trí vạt khi làm dáng ngồi. Chỉ xác nhận theo cữ đã ghi, chưa nghiệm thu tư thế cuối.
- Hai thư mục lưu GLB, JSON, nhật ký, ảnh và SHA256SUMS.txt. So SHA-256 của 1.968 tệp trước và sau cùng các mẫu dẫn xuất đã dùng. Kiểm tra Chrome và glTF Validator đạt. Lượt đầu Chrome đóng trang khi nạp GLB lớn, đã dùng cách chia dữ liệu sẵn có trong trình kiểm. Đã xuất kèm tiếp tuyến và sửa một tiếp tuyến rỗng chỉ ở GLB Vua. Blender còn thông báo về bộ lấy mẫu của các nút ảnh trùng cấu hình. Xem logs/preview.log và browser.json.
- Cần chủ dự án duyệt độ tròn hai sườn, mặt ngai và các mốc tay. Không phát sinh phí dịch vụ. Không thay mã game hoặc dữ liệu của R7.

## Tái lập

Từ gốc nhánh bằng PowerShell, yêu cầu dữ liệu M3A, M3B, R3, R4, R5c, R6, R6b, R6c và gói cục bộ trong web-preview. Dùng tên thư mục mới.

```powershell
.\blender\scripts\m3b\repeat_geometry.ps1 -Repo "D:\Wizard's Chess" -Task fuller -RunName m3b-r6d-repeat
.\blender\scripts\m3b\repeat_geometry.ps1 -Repo "D:\Wizard's Chess" -Task thrones -RunName m3b-r8-repeat
```

Đã thực hiện từng bước bằng lệnh riêng, chưa chạy lại toàn bộ hai lệnh gộp. Dùng chung bản kê đầu vào trước khi xử lý. Chạy belly --fuller, fit, boots, study, belly_plate cho R6d với --drape ở các bước Blender. R8 chạy capture_seats, surface_check, fit_seats, study, contacts, xuất lại qua study --preview-only, tangent và review. Cả hai chạy hash_inputs.py, browser.mjs theo nhóm, audit.py. README.md trong thư mục bằng chứng viết riêng. Kiểm cú pháp Python, PowerShell và Node, liên kết và diff. Dùng Blender 5.3.0 bản 02f0899d78e3 chạy nền với --factory-startup --disable-autoexec, bpy, bmesh, mathutils, BVHTree, Python 3.14.2, NumPy 2.4.4, Pillow 12.2, Node 24.22.3, Three.js và Chrome.
