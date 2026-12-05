# Quy trình giao việc cho AI và rà soát trên GitHub

Mỗi task có một kết quả quan sát được, một người chịu trách nhiệm và một lần bàn giao có bằng chứng. Yêu cầu trực tiếp của chủ dự án hoặc GitHub issue đều có thể làm brief. Giữ quyết định sản phẩm tại [SPEC](SPEC.md) và [hồ sơ ADR](decisions/baseline.md). Issue và PR ghi cách áp dụng các quyết định đó cho một thay đổi cụ thể.

## Trách nhiệm theo từng vai

| Vai trò | Công việc và đầu ra cần bàn giao |
| --- | --- |
| Product Owner | Chốt kết quả cần đạt, phạm vi, mức ưu tiên và điều kiện nghiệm thu. Chủ dự án giữ quyền mở milestone, đổi tiêu chí và thay đổi chính sách chi phí. Quyền sử dụng công cụ và credit cho công việc đã giao áp dụng theo [ADR-004](decisions/baseline.md#adr-004). |
| Tech Lead | Đọc luồng hiện tại, xác định phần bị ảnh hưởng, phụ thuộc và cách kiểm chứng. Đưa quyết định vượt phạm vi về ADR trước khi triển khai. |
| Người thực hiện | Với web, kỹ sư runtime xử lý loader, scene, UI hoặc luật cờ theo milestone. Với asset, technical artist phụ trách scene, rig, bake và manifest. Với CI, kỹ sư DevOps phụ trách runner, quyền và khả năng tái lập. Bàn giao diff cùng cách tái hiện. |
| QA | Ánh xạ từng tiêu chí với lệnh, phép đo hoặc kiểm tra trực quan. Ghi phiên bản, lỗi và phần chưa kiểm tra. Người phụ trách QA xem ảnh/video khi kết luận về mặt hình ảnh. |
| Reviewer | Kiểm tra diff, trường hợp lỗi và độ tin cậy của bằng chứng. Trả lại phát hiện kèm vị trí, mức độ và cách tái hiện. Chủ dự án hoặc maintainer quyết định merge theo quyền được giao. |

Vai trò mô tả trách nhiệm và có thể kiêm nhiệm. Ví dụ, với task sửa thông báo khi GLB bị thiếu, chủ dự án chốt hành vi, Codex đọc loader rồi sửa, Playwright tạo phản hồi 404, QA kiểm tra nội dung thông báo và reviewer xem diff cùng log. Nếu Codex vừa sửa vừa rà soát, ghi **tự rà soát**. Khi cần góc nhìn độc lập, giao brief, base/head và log cho người khác hoặc agent `chess_reviewer` trong phiên hỗ trợ subagent. Cấu hình vai trò hướng dẫn agent chỉ đọc. Quyền thực thi thực tế phụ thuộc môi trường Codex.

## Từ yêu cầu đến merge

1. **Nhận việc.** Dùng mẫu *Công việc dự án* trong GitHub Issues hoặc ghi cùng nội dung ngay trong brief. Ghi kết quả, mục SPEC, milestone, phân vai, phép thử và quyết định còn thiếu. Tra issue/PR hiện có trước khi mở bản mới. Task vận hành như sửa CI có thể tham chiếu SPEC §11–12.
2. **Chuẩn bị nhánh.** Kiểm tra `git status --short --branch`, cập nhật remote bằng `git fetch origin`, rồi tạo nhánh ngắn hạn từ base đã xác định. Ví dụ `git switch -c fix/glb-load-status origin/main`. Giữ thay đổi đang làm của người khác nguyên vẹn. Dùng worktree riêng khi có hai task cần sửa đồng thời. Ghi mã issue vào tên nhánh hoặc PR nếu đã có issue.
3. **Thực hiện.** Tech Lead nêu điểm chạm và cách thử, người thực hiện sửa trong phạm vi đó. Commit theo thay đổi có thể review riêng. Trước khi bàn giao, xem `git diff origin/main...HEAD`, `git diff` và `git diff --cached` để kiểm tra cả phần đã commit và đang sửa.
4. **Kiểm thử.** Dùng bảng bên dưới. Ghi lệnh, kết quả và vị trí bằng chứng. Khi lỗi, ghi bước tái hiện, sửa và thử lại. Nếu chưa chạy được, nêu nguyên nhân cùng phần còn thiếu.
5. **Mở draft PR khi đã được phép gửi lên GitHub.** Dùng mẫu PR của repo, liên kết issue hoặc yêu cầu trực tiếp, ghi người thực hiện từng vai. Plugin GitHub đọc trạng thái check, log và artifact. Kiểm tra rằng kết quả thuộc đúng commit của PR. Nếu có thể tái hiện lỗi CI cục bộ thì sửa trên cùng nhánh và để CI chạy lại.
6. **Rà soát và kết thúc.** Reviewer phân biệt lỗi chặn merge với nhận xét cải thiện. QA kiểm tra lại phần đã sửa. Maintainer chuyển PR sang trạng thái sẵn sàng khi đủ bằng chứng. Việc merge một task và việc chủ dự án duyệt milestone là hai quyết định riêng.

## Chọn kiểm tra theo thay đổi

| Thay đổi | Kiểm tra và tạo tác |
| --- | --- |
| Tài liệu, skill, biểu mẫu | Kiểm tra link tương đối, trường YAML/TOML và đọc lại từ góc nhìn người nhận task. Với workflow Actions, chạy `actionlint .github/workflows/foundation.yml` rồi kiểm tra lần chạy thật trên PR. |
| Web hoặc GLB | Trong `web-preview/`, chạy `npm ci --ignore-scripts --no-fund`, `npm run build`, `npm run smoke` và `npm run smoke:m1`. Build chạy validator và promote GLB. Smoke kiểm tra render cùng lỗi 404 và ghi ảnh/video vào `validation/latest/`. |
| Script hoặc scene Blender | Chạy Blender CLI theo [README](../README.md) vào thư mục scratch, so hash khi đầu ra phải giống nhau và kiểm tra GLB trong trình duyệt. Với proxy M1, chạy T-01–03 và đối chiếu tiếp xúc theo [kế hoạch M1](validation/M1-test-plan.md). |

Workflow `Foundation` chạy trên PR vào `main` và sau khi cập nhật `main`. Job dùng runner Ubuntu, Chrome, FFmpeg và Node đã ghim để kiểm tra fixture M0 và lab proxy. Trong tab Actions, chọn đúng run để tải ảnh/video trong vòng 7 ngày. Windows và Blender vẫn là môi trường kiểm tra authoring. Chủ dự án giữ quyền nghiệm thu chuyển động và mở milestone. QA đối chiếu nguồn gốc, quyền sử dụng và chi phí thực tế trong hồ sơ bàn giao. Có thể dùng check này trong ruleset của `main` sau khi chủ repo quyết định chính sách merge; tệp workflow tự nó không bật ruleset.

## Cơ sở lựa chọn công cụ

Khảo sát ngày 05/12/2026. GitHub ghi nhận tỷ lệ PR bắt đầu từ bản nháp của agent tăng từ 17% tháng 3 lên hơn 40% tháng 9/2026. Tín hiệu này phù hợp với cách cho AI chuẩn bị PR và cho người phụ trách đọc diff, log và tạo tác trước khi merge. [GitHub Octoverse 2026](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/)

| Lựa chọn | Lý do đối với Wizard Chess |
| --- | --- |
| GitHub plugin, Issues, Git và Actions | Plugin đọc được repo. Issue tập hợp brief, nhánh cô lập thay đổi, PR gắn diff với bằng chứng. Workflow dùng quyền `contents: read`, action ghim theo SHA và tắt lưu Git credential. GitHub Projects có thể hiển thị các issue khi backlog tăng. [GitHub flow](https://docs.github.com/en/get-started/using-github/github-flow) · [Projects](https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects) · [Bảo mật Actions](https://docs.github.com/en/actions/reference/security/secure-use) |
| Codex skill và vai reviewer trong repo | Skill `$chess-task` hướng dẫn bàn giao. Hồ sơ TOML mô tả reviewer dùng chung qua Git. Người phát triển có thể yêu cầu “Dùng chess_reviewer rà soát diff của nhánh này và báo các bằng chứng còn thiếu”. Chi phí và quyền vẫn theo phiên làm việc thực tế. [Codex skills](https://learn.chatgpt.com/docs/build-skills) · [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) |
| GitHub Spec Kit | Dự án công bố 10 bản phát hành trong tháng 10/2026. Áp dụng cách nối đặc tả, kế hoạch, task và kiểm chứng qua cùng mã yêu cầu. Repo đã có SPEC, ADR và test plan nên giữ một bộ tài liệu và hoãn cài bộ sinh scaffold. [Lịch sử phát triển tháng 10](https://github.com/github/spec-kit/blob/main/newsletters/2026-October.md) |
| Playwright, glTF Validator, FFmpeg, actionlint | Dùng bài smoke đã có trên CI để tái hiện cùng hành vi, lưu khung hình thật và video cho reviewer. actionlint phát hiện lỗi cấu hình trước khi đẩy nhánh. Debug tương tác bằng công cụ trình duyệt khi cần truy nguyên một lỗi hình ảnh cụ thể. [Playwright CI](https://playwright.dev/docs/ci-intro) · [actionlint](https://github.com/rhysd/actionlint) |
| Blender CLI, Blender MCP và Meshy | CLI đã có bằng chứng ở M0 và chạy lại được từ script. Blender MCP chỉ đáng bổ sung khi cần điều khiển scene tương tác và đã kiểm tra mã add-on, quyền, localhost. Trong phạm vi công việc đã giao, chọn Blender, Meshy qua MCP hoặc công cụ khác theo chất lượng, sử dụng credit và thử lại theo ADR-004. Ghi nguồn, giấy phép, chi phí thực tế và lưu bản gốc. [Blender MCP](https://github.com/ahujasid/mcp-for-blender) · [Meshy Remote MCP](https://docs.meshy.ai/en/api/remote-mcp) |
