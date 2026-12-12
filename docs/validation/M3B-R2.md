# M3B R2 · Chân, thân dưới và vạt trang phục

Chủ dự án yêu cầu chỉnh lại tư thế đứng của toàn bộ nhân vật, tách sạch khối đặc dưới trang phục, giữ chiều dài vạt của bốn quân áo ngắn và làm phẳng mặt miệng bao Vua. Yêu cầu trực tiếp thay mẫu thử một bên chân của đợt 2. Codex thực hiện kỹ thuật, QA và tự rà soát. Chủ dự án duyệt hình và các bước tiếp theo theo SPEC §6.3, §6.6, §11–12 và PIPE-03/07/08.

## Bằng chứng

Mở `D:\Wizard's Chess\validation\latest\m3b-r2\README.md` để xem hình từ đáy, sườn và các mặt cắt, hình chiếu giày, sáu scene, số đo, log và SHA-256. Vạt là một bề mặt vải hai mặt có biên eo và gấu chủ ý. Bàn chân Hậu che kín ở tư thế đứng. Mười giày nằm trong đường gấu theo hình chiếu. Cữ động chạm sớm nhất ở Hậu khi vạt đứng yên. Cần cho vạt biến dạng khi kiểm tra bước đi ở giai đoạn sau.

[Chạy lại](../../blender/scripts/m3b/garments/reproduce.ps1) từ thư mục chính có gói web-preview đã cài, các nguồn đi kèm và bản rest ở validation/latest/m3b. Dùng Blender 5.3.0 như M3B đợt đầu, Python cục bộ có NumPy, SciPy, Matplotlib và Pillow. Đối chiếu scene với GLB nội bộ qua kiểm tra trình duyệt. Kiểm tra cú pháp và diff trước khi bàn giao. Không thay tài nguyên runtime hoặc nguồn. Không phát sinh chi phí tạo tài nguyên.

## Chờ duyệt

Chủ dự án xem nếp gấu kéo tiếp ở Hậu, tỷ lệ giày và dáng đứng năm nhân vật, mặt miệng và lòng bao Vua. Phần dưới trang phục là hình suy ra. Chưa kiểm nghiệm chuyển động bằng rig hoặc mô phỏng vải. Các công việc tay, vai, yên ngựa và lắp ráp vẫn ở ngoài phạm vi chỉnh sửa này.
