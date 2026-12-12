# M3B R6b · Dáng ngựa và yên liền hai vạt

Chủ dự án yêu cầu làm thon toàn thân, để chân trông dài hơn và điều chỉnh phạm vi yên. Codex phụ trách kỹ thuật, tạo hình, QA và tự rà soát trên nhánh feat/r6b-horse từ c07bfe3. Thuộc SPEC §6.3, §6.6, §11–12, PIPE-03/07/08 và nhóm ngựa của M3A. Chưa có đánh giá độc lập. Chờ chủ dự án duyệt dáng, mép vải và vị trí bàn đạp.

Bằng chứng tại D:\Wizard's Chess\validation\latest\m3b-r6b gồm README.md, review.png, saddle.png, sections.png, cảnh Blender, GLB, các bảng JSON, logs và SHA256SUMS.txt. Giữ R6 để so trực tiếp. Dùng bản nghỉ ngựa M3B với hệ số 0,98. Trải tiết diện quanh trục dọc để xác định một đường khép kín chạy qua cả lưng lẫn hai mạn. Tách tại giao điểm trên cạnh, tạo hai mặt khuất bằng tam giác có ràng buộc, vuốt vùng sườn theo lân cận đỉnh và chỉnh tỷ lệ theo vùng. Giữ hoa văn gốc trên hai vạt. Khác R6, chế độ drape tính cả yên trong phép thử đường vào giày. Cửa bàn đạp giữ kích thước, dịch lên và vào trong. Không tác động master, không tạo tư thế cưỡi hoặc rig.

Lượt đầu phát hiện nếp tự cắt ở mép sau. Đã chỉnh đường cắt và làm mềm gờ. Kiểm tra bổ sung phát hiện tiếp xúc ở mép yên. Sau khi thử nới yên gây một cặp tự cắt, chỉnh cục bộ mặt lưng tối đa 0,021 mm thay cho nới yên. Sửa phép đo đế giày để truy vấn đúng vòng theo tên sau khi thêm lưới yên vào cữ. Bản cuối không phát hiện giao yên với ngựa hoặc tự cắt trong phép thử tĩnh. Các số đo và phần chưa kiểm tra ghi trong README.md của bộ bằng chứng.

## Tái lập

Dùng PowerShell ở gốc nhánh, cần dự án chính, hai bộ nguồn liền kề, dữ liệu M3B, R4, R6, các gói web-preview và tên đầu ra mới.

```powershell
.\blender\scripts\m3b\repeat_geometry.ps1 -Repo "D:\Wizard's Chess" -Task drape -RunName m3b-r6b-verify
```

Đã chạy trọn quy trình thử ở thư mục m3b-r6b-repeat trước khi tinh chỉnh khe sát mép. Đã chạy riêng lại các bước chịu ảnh hưởng cho bản cuối trong m3b-r6b. So tọa độ và mặt sau mở lại, bmesh, BVH, tia, thử giày, ảnh Blender, Chrome và glTF Validator. Kiểm cú pháp PowerShell, Python, diff và SHA-256. Blender 5.3.0 bản 02f0899d78e3 chạy nền với --disable-autoexec. Dùng Python 3.14.2, NumPy 2.4.4, SciPy 1.17.1, Pillow 12.2, Node 24.22.3 và Three.js cục bộ. Không phát sinh phí. Chưa chạy kiểm thử trò chơi vì không thay runtime.
