# M2 · Góc máy giao đấu

Sau khi chủ dự án review và đồng ý merge [PR #3](https://github.com/tuannk2722/Wizard-s-Chess/pull/3), Codex merge tại `89a43a0` rồi chọn CAM-02 theo SPEC §8.3 làm task tiếp theo. Codex thiết kế, thực hiện, kiểm thử và tự rà soát. Mục tiêu là xem rõ cả hai quân, đầu ngai lúc chạm mã và diễn biến ngay sau đó trên fixture d6→e5. Chi phí nhà cung cấp là 0 credit.

Trong lab, chọn **Góc nhìn → Giao đấu**. Camera nội suy khoảng cách, góc quay và điểm ngắm trong 450 ms. Người xem có thể kéo chuột để xoay ngay trong lúc chuyển hoặc đặt lại camera. Trình duyệt bật tùy chọn giảm chuyển động chuyển thẳng tới góc đã chọn.

## Bằng chứng

[Sáu khung hình trong Chrome](../../validation/m2-cam-02/battle.jpg), đọc từ trái sang phải ở mỗi hàng. Hàng trên là khung 32 (nắm ngai), 61 (lấy đà), 70 (tiếp xúc). Hàng dưới là khung 77 (mã nghiêng), 90 (mảnh tách), 120 (hậu ngồi tại e5). Codex xem trực tiếp ảnh render. Ở khung 70, chân ngai phía trái ảnh chạm cạnh mõm mã. Ở khung 77, mã nghiêng sang trái trong khi hậu và ngai vẫn nằm trọn trong hình.

SHA-256 của `battle.jpg` là `f220eca5b595b658fa0c4732f3669215a90534b3c4f1da95d7fcf6712af37625`.

| Lệnh trong `web-preview/` | Kết quả trên Windows, Node 24.22.3 và Chrome 158.0.8127.108 |
| --- | --- |
| `npm.cmd ci --ignore-scripts --no-fund` | Cài sạch 17 gói từ lockfile. |
| `npm.cmd run build` | Vite 7.3.8 dựng thành công, hai GLB có 0 lỗi. Cảnh báo đã ghi ở M1 gồm `NODE_SKINNED_MESH_NON_ROOT` và chunk GLTFLoader lớn hơn 500 kB. |
| `npm.cmd run smoke` | Render M0 và hiển thị lỗi HTTP 404 đều đạt. |
| `npm.cmd run smoke:m1` | Đạt T-01–03, 20 lượt thao tác UX-02, kiểm tra orbit và zoom. Bài thử camera lấy mẫu vị trí qua các nhịp render, xác nhận điểm đầu, vị trí trung gian, điểm cuối khớp chế độ giảm chuyển động và thao tác đặt lại khi đang chuyển góc. |

Phép thử này bao phủ phần camera của T-05. Phần âm thanh của T-05 cùng đánh giá bố cục trên hình học sản xuất sẽ được kiểm tra khi tích hợp. Chủ dự án quyết định bố cục và merge task.
