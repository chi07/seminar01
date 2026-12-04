# Kiểm chứng triển khai SmartTools trên GKE

## Slide 9 — Release và smoke test trên GKE

**Một hình** · Build và push → PostgreSQL/RabbitMQ → Migration Job → Rollout → Smoke test

**Lời dẫn.** Hồ sơ ngày 24 tháng 11 ghi nhận mười một image release đã được build và push. Đợt GKE dùng chín image dịch vụ, Dashboard và PostgreSQL. Sau khi platform sẵn sàng, Job migration hoàn tất rồi ứng dụng mới rollout. Tám backend trả 200 ở readiness. Storefront mở trang và catalog, Dashboard đăng nhập thành công. Nhóm cũng tạo lại pod PostgreSQL và xác nhận dữ liệu quản trị còn trên cùng volume. Đây là bằng chứng của bản release demo đã lưu.

**Chuyển.** Nhóm kết luận theo từng phạm vi đã kiểm chứng và những phép kiểm tra còn thiếu.

| Tiêu chí Gate 2 | Trạng thái từ bằng chứng lưu |
|---|---|
| Rollout ứng dụng, StatefulSet Ready, PVC Bound | **PASS** |
| Migration hoàn tất, có đủ tám DB và kiểm tra RabbitMQ | **PASS** |
| Storefront và Dashboard truy cập theo đường demo trong hồ sơ | **PASS** |
| PostgreSQL tạo lại pod và dữ liệu quản trị còn | **PASS** |
| Script backup và restore drill cho tám DB trong container cô lập | **PASS**. [Log diễn tập](e3-evidence/full-project-2026-12-04/postgres/project-backup-restore.log) |
| Khôi phục dữ liệu GKE toàn bộ và kiểm tra mất zone | **NOT RUN** trên cụm demo đang chạy |
| Chi phí thực tế | **BLOCKED** do quyền xem project trong Billing Console |

11 image là phạm vi release GKE đã ghi nhận. Ma trận Docker toàn dự án có thêm image ops, tổng cộng 12. Đường truy cập trong đợt kiểm tra release là port-forward cục bộ. Các sơ đồ thiết kế và trạng thái cụm ngày khác cần được ghi nguồn theo thời điểm.

[Quay về kịch bản chính](E3_EXPERIMENT_REPORT.md)

## Đối chiếu cụm ngày 04/12/2026

- Hai node Ready, 11 Deployment sẵn sàng gồm 10 workload SmartTools và một connector cloudflared, 2 StatefulSet Ready, một Job migration Complete và 3 PVC Bound. Các Service được kiểm tra là ClusterIP và namespace không có Ingress. NetworkPolicy có quy tắc cho cloudflared truy cập Storefront và Dashboard. [Tài nguyên](gke-release-evidence/current-2026-12-04/resources.log)
- Tám endpoint `/readyz` trả 200. Storefront và catalog trả 200. Dashboard hiển thị trang đăng nhập và tạo được phiên admin qua port-forward. [Smoke test](gke-release-evidence/current-2026-12-04/smoke.log)
- PostgreSQL có tám DB. Job ghi migration đã cập nhật. RabbitMQ kết nối được các cổng nội bộ, gồm AMQP 5672. [DB](gke-release-evidence/current-2026-12-04/databases.log) · [Migration](gke-release-evidence/current-2026-12-04/migration.log) · [Broker](gke-release-evidence/current-2026-12-04/rabbitmq.log)
- Bài khôi phục PostgreSQL dùng image sinh mới. Script migration chạy lại thành công, script của dự án backup và restore drill đủ tám database trong container cô lập. Kiểm tra riêng xác nhận có thể khôi phục một bản ghi tổng hợp. Môi trường cô lập xác nhận `pg_dump` và `pg_restore` tái tạo được bản ghi. Phạm vi kiểm tra GKE giữ nguyên các bằng chứng về PVC và smoke test. Billing của project đang bật. Số tiền thực tế cần báo cáo chi phí. [Diễn tập tám DB](e3-evidence/full-project-2026-12-04/postgres/project-backup-restore.log) · [Restore bản ghi thử](e3-evidence/full-project-2026-12-04/postgres/restore-drill.log) · [Trạng thái billing](gke-release-evidence/current-2026-12-04/billing-enabled.log)

Các image mới cũng qua một phép smoke riêng trên Compose cô lập, với 10/10 ứng dụng đạt health probe. [Log Compose](e3-evidence/full-project-2026-12-04/compose-core-smoke.log)

## Hồ sơ kiểm chứng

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
