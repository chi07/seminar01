# Kiểm chứng hạ tầng GKE SmartTools

## Slide 8 — Terraform và hạ tầng GKE

**Trên slide** · Terraform GKE PASS · GKE Standard · Hai worker ở hai zone theo hồ sơ triển khai

**Lời dẫn.** Giữa Terraform trong bài AI và Terraform dựng GKE có hai bộ bằng chứng. Trong thực nghiệm, nhóm kiểm tra HCL và chạy plan cho một tài nguyên cục bộ. Với GKE, hồ sơ triển khai ngày 24 tháng 11 ghi nhận fmt, init, validate, plan và apply thành công cho hạ tầng demo. Báo cáo ghi một control plane theo zone và một node pool trải hai zone. Nhóm kiểm chứng được thao tác giảm và khôi phục số worker. Phần chi phí hiện dùng dự toán.

**Chuyển.** Sau khi cụm sẵn sàng, release phải chứng minh migration, rollout và smoke test.

| Tiêu chí | Trạng thái theo hồ sơ |
|---|---|
| Terraform fmt/init/validate và plan theo project demo | **PASS** |
| Apply, worker, pause và boot ở đợt hạ tầng | **PASS** |
| Chi phí thực tế | **BLOCKED**. Billing Console từ chối quyền xem project; CLI xác nhận billing đã bật |
| Kiểm thử thu hồi hoàn toàn | **NOT RUN** trên cụm demo đang chạy |
| Trạng thái cụm ngày 04/12/2026 | **PASS**. Kubernetes báo 2 node Ready và 11 Deployment sẵn sàng. [Log trạng thái](gke-release-evidence/current-2026-12-04/resources.log) |

[Quay về kịch bản chính](E3_EXPERIMENT_REPORT.md)

## Hồ sơ kiểm chứng

Ngày thực hiện 24/11/2026. Project `seminar01-515622`. Phạm vi bước này là hạ tầng demo.

| Kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| Terraform fmt, init và validate | PASS | Provider Google 7.46.2 được xác minh chữ ký. Định dạng và cấu hình hợp lệ. |
| Terraform plan | PASS | 10 tạo, 0 sửa, 0 hủy. Số worker yêu cầu là 2. |
| Terraform apply | PASS | Mã thoát 0. 10 tạo, 0 sửa, 0 hủy. Cluster mất 9 phút 44 giây gồm pool tạm. Pool demo mất 7 phút 19 giây. |
| Cluster và worker | PASS | Cluster và pool RUNNING. Hai VM e2-standard-2 RUNNING, một ở asia-southeast1-a và một ở asia-southeast1-b trước kiểm thử resize. |
| Ứng dụng SmartTools, image build/push và migration | PASS tại đợt release | [Hồ sơ triển khai](GKE_RELEASE_REPORT.md) |
| PVC và dữ liệu PostgreSQL qua restart | PASS tại đợt release | [Hồ sơ persistence](gke-release-evidence/persistence.log) |
| Chi phí thực tế | NOT RUN | Các mức 75–90 hoặc 110–125 USD cho 15 ngày trong nhật ký quyết định là dự toán. |

Cluster Standard có control plane tại asia-southeast1-a, một node pool private trải hai zone, Dataplane V2 và Workload Identity Federation. Cloud NAT hỗ trợ outbound và Artifact Registry có immutable tags. Tài khoản node có quyền GKE cơ bản và quyền đọc repository. Hai zone của worker không bảo đảm ứng dụng một replica hoặc PVC zonal luôn hoạt động khi mất một zone.

## Kiểm tra bổ sung ngày 04/12/2026

- Node pool đang RUNNING, mỗi zone a và b có 1 worker ổn định. Ba PVC đang Bound, mỗi PVC 10 GiB. Dự toán vẫn dùng các giả định trong biên bản quyết định. Cloud Billing Console từ chối quyền xem project trong phiên Chrome hiện tại, nên chưa có số tiền thực tế. [Capacity](gke-release-evidence/current-2026-12-04/capacity.log) · [Tài nguyên](gke-release-evidence/current-2026-12-04/resources.log)
- Render 33 tài nguyên bằng script release. Bộ kiểm tra chính sách xác nhận digest, requests/limits, probes, Service nội bộ và tham chiếu cấu hình nhạy cảm. Kubernetes chấp nhận server dry-run cho namespace, platform, migration và apps. [Kiểm tra policy](gke-release-evidence/current-2026-12-04/manifest-policy.log) · [Server dry-run](gke-release-evidence/current-2026-12-04/server-dry-run.log)

## Tạm dừng, bật lại và thu hồi

Mã Terraform và lệnh vận hành nằm trong [infra/gke](../infra/gke/README.md). Tạm dừng giảm VM về 0 và giữ cluster. Phí quản lý GKE còn tùy Free Tier, lưu trữ và IP NAT có thể tiếp tục được tính. Thu hồi hoàn toàn phải có plan riêng và lưu bản sao dữ liệu cần giữ trước khi thao tác.

### Kết quả kiểm thử thực tế

- **Pause PASS.** GKE xác nhận resize về 0 và danh sách VM của pool không còn worker. Cluster vẫn RUNNING.
- **Boot PASS.** GKE xác nhận resize lên 1 mỗi zone. Bước in trạng thái của lần chạy này bị lỗi do script được chỉnh lúc shell đang thực thi. Chạy lại lệnh status sau khi kiểm tra cú pháp đã xác nhận cả hai nhóm có targetSize 1 và isStable True. Compute Engine xác nhận hai VM RUNNING, đúng loại e2-standard-2, mỗi zone một VM.
- **Trạng thái cuối.** GKE và hai worker đang bật. Phép thử xác minh khôi phục capacity, chưa có workload hay dữ liệu ứng dụng để xác minh khôi phục sau pause.
