# Kiểm chứng triển khai SmartTools trên GKE

Ngày thực hiện 24/11/2026. Project `seminar01-515622`, cluster `smarttools-seminar`, namespace `smarttools`. Đây là triển khai demo riêng sau đợt thực nghiệm AI CI/CD local. Image được build trên máy phát triển bằng Docker Buildx, push đến Artifact Registry và được kéo để chạy trên GKE.

## Đầu vào và tài nguyên

- Commit nền `b80520b6838e5af3e93ba0a1a6a3249257e1fc96`. Build dùng working tree hiện tại có các chỉnh sửa SmartTools chưa commit. Tag `b80520b-20261124035643` nhận diện đợt build, digest xác định chính xác artifact.
- Hai worker `e2-standard-2` đều Kubernetes Ready trước rollout, một ở zone a và một ở zone b. Allocatable mỗi node là 1930m CPU và khoảng 6,17 triệu KiB RAM. Mức request steady state của 12 pod là 1200m CPU và 2304 MiB RAM trước system overhead.
- Giữ riêng PVC zonal 10 GiB cho PostgreSQL, RabbitMQ và media. Storefront và dashboard truy cập qua port-forward localhost. NetworkPolicy ingress áp dụng bằng GKE Dataplane V2. Không cấu hình public LoadBalancer, Cloud SQL hoặc dịch vụ observability riêng.

## Bằng chứng theo bước

| Bước | Kết quả | Bằng chứng |
|---|---|---|
| Build và push | PASS | 11 image linux/amd64 đã push, mỗi image có digest immutable. Go được biên dịch chéo từ Dockerfile gốc qua builder native. |
| Platform | PASS | PostgreSQL và RabbitMQ hoàn tất rollout, PVC dữ liệu đã Bound. |
| Migration | PASS | Job Complete, log kết thúc bằng all migrations are up to date, truy vấn PostgreSQL trả đủ tám DB. |
| RabbitMQ | PASS | rabbitmq-diagnostics kết nối thành công các cổng nội bộ, gồm AMQP 5672. |

Đợt build đầu tiên gặp lỗi vì Docker config tạm chưa thấy plugin Buildx của OrbStack. Sau khi giữ plugin và endpoint daemon, build amd64 qua môi trường mô phỏng được dừng để chuyển sang biên dịch chéo. Lần chuyển đầu dùng lệnh sed không tương thích BSD macOS, được thay bằng chuyển đổi Dockerfile tạm bằng Python. Lượt cuối push đủ 11 image.

[Digest các image](gke-release-evidence/images.json) · [Log migration](gke-release-evidence/migration.log) · [Danh sách DB](gke-release-evidence/databases.log) · [Kiểm tra broker](gke-release-evidence/rabbitmq.log)

## Rollout và smoke test

- Server dry-run thành công trước khi áp dụng mỗi giai đoạn. Kubernetes ghi nhận 10 Deployment Available, 2 StatefulSet Ready, migration Complete và 3 PVC Bound. Có 12 ClusterIP Service và 4 NetworkPolicy ingress. Namespace không có Ingress.
- 8/8 backend trả HTTP 200 ở `/readyz`. Storefront `/` và `/api/products` trả HTTP 200. Dashboard `/login` trả HTTP 200 và phép thử admin login nhận HTTP 303 cùng session cookie.
- Broker được kiểm tra bằng diagnostics và readiness của các backend có đăng ký kiểm tra kết nối. Chưa kiểm thử quy trình checkout thanh toán hoặc delivery provider. Chưa diễn tập restore RabbitMQ hoặc media, hoặc mất một zone. Cấu hình này phục vụ demo tải thấp.
- Cluster và các workload được để chạy sau test. Có thể giảm pool về 0 khi ngừng demo bằng `./infra/gke/demo.sh pause`. Xem hướng dẫn thao tác và các chi phí còn lại ở [infra/gke](../infra/gke/README.md).

[Trạng thái workload](gke-release-evidence/rollout.log) · [Kết quả HTTP](gke-release-evidence/smoke.log) · [Runbook release](../deploy/gke/README.md)

### Kiểm tra dữ liệu sau khi tạo lại pod

Đã chạy `rollout restart statefulset/postgres` trên cluster demo. UID pod thay đổi, PVC vẫn trỏ vào cùng PersistentVolume, và bản ghi quản trị viên vẫn còn. Chạy lại smoke test sau khi PostgreSQL Ready, cả 10 điểm HTTP, catalog API và đăng nhập quản trị đều PASS. [Bằng chứng PVC](gke-release-evidence/persistence.log) · [Smoke test sau restart](gke-release-evidence/smoke-after-restart.log)
