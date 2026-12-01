# Architecture decision log

| ID | Decision | Status | Rationale / follow-up |
|---|---|---|---|
| D-001 | GKE Standard, zonal, single initial node pool | Proposed | Start low-cost; size after measured/estimated requests |
| D-002 | In-cluster PostgreSQL for dev vs Cloud SQL | Open | Compare total cost, backup, ops burden and data-loss tolerance |
| D-003 | RabbitMQ single-replica StatefulSet + PVC | Proposed | Development footprint; no HA |
| D-004 | Observability as opt-in profile | Proposed | Reduce baseline CPU/memory |
| D-005 | Kustomize vs Helm | Open | Choose one and justify maintenance cost |
| D-006 | External ingress endpoints, DNS, TLS | Open | Explicit user approval and budget implications |
| D-007 | Product media PVC vs Cloud Storage | Open | Depends on replicas and data durability |
| D-008 | Secret delivery and registry/CI | Open | No secrets in repository |

All proposals require review before implementation. Append new decisions with date and owner.

## 2026-11-24 — Thực nghiệm E3

| ID | Decision | Status | Rationale / follow-up |
|---|---|---|---|
| D-009 | Pilot Dockerfile, GitHub Actions và Terraform trước demo GKE | Accepted | Đo hai bài sinh mới và tự sửa độc lập. Dùng SmartTools và ghi commit để tái lập. |
| D-010 | Dùng Terraform local fixture cho pilot | Accepted | Kiểm tra vòng sửa bằng tài nguyên tích hợp sẵn. Project IAM, chi phí và khả năng triển khai GKE được kiểm tra ở giai đoạn sau. |
| D-011 | Dùng GKE zonal khi chuyển sang demo tích hợp | Accepted | Giữ một node pool, xác định kích cỡ từ requests và overhead. Cloud SQL, DNS, ngân sách và kết nối runner còn mở. |

## 2026-11-24 — Ước tính demo hai zone

- Phương án đem ra so sánh: Standard control plane zonal, một node pool trải qua asia-southeast1-a và asia-southeast1-b, mỗi zone một e2-standard-2. Bản regional control plane là phương án riêng. Hai node và một replica mỗi workload không bảo đảm HA.
- Giả định 360 giờ, 70 GiB pd-balanced (2 × 20 GiB boot, 3 × 10 GiB cho PostgreSQL, RabbitMQ, media), truy cập port-forward và không bật các dịch vụ dành cho kiến trúc mở rộng. Dự trù 75–90 USD credit nếu phí quản lý được bù và 110–125 USD nếu tính đủ 36 USD phí quản lý. Đây là dự toán, chưa có hóa đơn hoặc kiểm chứng quota.
- Trước khi chốt node, cần đối chiếu requests theo từng node, overhead và ràng buộc zone của PVC. Chưa xác nhận khả năng chịu mất một zone.
- Nguồn giá: https://cloud.google.com/kubernetes-engine/pricing ; https://cloud.google.com/products/compute/pricing/general-purpose ; https://cloud.google.com/compute/disks-image-pricing ; https://cloud.google.com/vpc/network-pricing

## 2026-11-24 — Hạ tầng demo đã được phê duyệt

- Dùng GKE Standard với control plane zonal, một pool private trải hai zone Singapore, tối đa một e2-standard-2 mỗi zone. Dùng Cloud NAT để truy cập registry công cộng, Artifact Registry cùng region, Dataplane V2 và Workload Identity Federation. E2 sizing là cấu hình thử nghiệm, chờ resource requests và kiểm chứng workload.
- Dùng resize 0 hoặc 1 node mỗi zone để tạm dừng và bật lại, lưu state Terraform local có phân quyền. Cluster bật bảo vệ xóa. Việc thu hồi toàn bộ và khôi phục dữ liệu là quy trình riêng.
- Phạm vi bước này là kiểm chứng hạ tầng. Tách riêng bằng chứng của image build, rollout ứng dụng, PVC, migration và smoke test.

## 2026-11-24 — Rollout SmartTools demo

- Dùng Kustomize với ba giai đoạn platform, migration và apps để chặn rollout ứng dụng nếu migration thất bại. Toàn bộ 12 dịch vụ dùng ClusterIP trong namespace smarttools. Truy cập demo qua port-forward xác thực của Kubernetes.
- PostgreSQL, RabbitMQ và ảnh sản phẩm mỗi thành phần có PVC zonal 10 GiB. Chấp nhận một replica và khả năng gián đoạn khi node hoặc zone lỗi. Log và metrics của GKE ở mức hệ thống. Các collector và dịch vụ observability riêng hoãn để tiết kiệm tài nguyên.
- Tổng steady-state requests 1.2 vCPU, 2304 MiB, trước overhead. Migration bổ sung 100m/96 MiB trước rollout ứng dụng. Đo allocatable từ hai worker được khoảng 1930m CPU và 6170 nghìn KiB memory mỗi worker. Sizing chỉ áp dụng cho đợt kiểm thử, chưa có kiểm chứng tải.
- Image build từ working tree SmartTools hiện tại, ghim digest khi rollout. PostgreSQL dùng thông tin quản trị riêng cho migration; các ứng dụng dùng từng login DB riêng. NetworkPolicy ingress sử dụng Dataplane V2.
