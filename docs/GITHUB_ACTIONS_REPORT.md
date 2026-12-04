# Kiểm chứng GitHub Actions trên SmartTools

## Slide 7 — GitHub Actions chạy thật

**Trên slide** · Run 47268317549 · 12/12 job build · Job Go test PASS

**Lời dẫn.** Workflow sinh mới được kiểm chứng trên runner GitHub tại commit 9ea1fb7. Mười hai job build và một job test đều PASS. Job test chạy qua các module Go được theo dõi trong Git. Workflow đặt quyền contents read và sử dụng checkout ghim SHA. Lần chạy nằm trên nhánh thử nghiệm riêng. Hồ sơ pilot vẫn giữ run build user-service để minh họa cách truy từ run đến log từng bước.

**Chuyển.** Terraform và smoke test GKE bổ sung bằng chứng về hạ tầng và runtime.

| Tiêu chí | Trạng thái |
|---|---|
| Workflow tham chiếu pilot chạy build user-service trên GitHub | **PASS** |
| Workflow sinh mới chạy Go test và build đủ 12 image trên GitHub | **PASS** |
| Các phản hồi sửa workflow bị từ chối ở pilot được chạy lại trên GitHub | **NOT RUN**. Nhãn pilot giữ theo giao thức gốc |

Ngày 04/12/2026, run **47268317549** báo **Success** cho commit `9ea1fb736da962293f112b6a5877c2de792b336e` trên `codex/e3-full-acceptance-20261204`. GitHub ghi 12 job build hoàn tất thành công và job test thành công. Đối chứng cục bộ chạy đủ 12 module Go. [Run GitHub](https://github.com/chi07/e-commerce/actions/runs/47268317549) · [Workflow sinh mới](e3-evidence/full-project-2026-12-04/pipeline/seminar-ci.yml) · [Go test cục bộ](e3-evidence/full-project-2026-12-04/pipeline/local-tests.log)

[Quay về kịch bản chính](E3_EXPERIMENT_REPORT.md)

## Hồ sơ kiểm chứng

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
