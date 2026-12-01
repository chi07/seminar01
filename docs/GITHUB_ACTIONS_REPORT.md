# Kiểm chứng GitHub Actions trên SmartTools

Ngày 24/11/2026, GitHub Actions chạy workflow SmartTools seminar CI khi mở [pull request #1](https://github.com/chi07/e-commerce/pull/1). Workflow được thêm vào nhánh `seminar/ci-validation` tại commit `7bda37fa4a805d304ff8d10e90eb8c3e15351754`. Job `build` dùng GitHub-hosted runner `ubuntu-latest`, quyền `contents: read` và giới hạn 15 phút.

| Hạng mục | Kết quả | Thời lượng hiển thị |
| --- | --- | --- |
| Thiết lập job | PASS | 0 giây |
| Checkout mã nguồn | PASS | 1 giây |
| Build user-service | PASS | 1 phút 12 giây |
| Dọn checkout và hoàn tất job | PASS | 0 giây mỗi bước |
| Toàn bộ job | PASS | 1 phút 16 giây |

Run ID `45405977134`, job ID `138486703770`, sự kiện `pull_request`. Lệnh thực thi là `docker build --file Dockerfile --build-arg SERVICE=user .`. [Log job trên GitHub Actions](https://github.com/chi07/e-commerce/actions/runs/45405977134/job/138486703770?pr=1)

Đây là một lần kiểm chứng tích hợp workflow và build user-service trên GitHub. Phép đo tự sửa cục bộ vẫn ghi 6/9 lượt PASS cho Codex, 0/9 cho nhánh chạy lại nguyên trạng và 0/3 cho riêng các ca sửa workflow. Các phản hồi sửa workflow bị validator từ chối chưa được chạy trên GitHub. Lần kiểm chứng này dùng runner của GitHub nên không cần VM GCP.
