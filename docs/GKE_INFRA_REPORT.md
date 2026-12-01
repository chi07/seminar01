# Kiểm chứng hạ tầng GKE SmartTools

Ngày thực hiện 24/11/2026. Project `seminar01-515622`. Phạm vi bước này là hạ tầng demo.

| Kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| Terraform fmt, init và validate | PASS | Provider Google 7.46.2 được xác minh chữ ký. Định dạng và cấu hình hợp lệ. |
| Terraform plan | PASS | 10 tạo, 0 sửa, 0 hủy. Số worker yêu cầu là 2. |
| Terraform apply | PASS | Mã thoát 0. 10 tạo, 0 sửa, 0 hủy. Cluster mất 9 phút 44 giây gồm pool tạm. Pool demo mất 7 phút 19 giây. |
| Cluster và worker | PASS | Cluster và pool RUNNING. Hai VM e2-standard-2 RUNNING, một ở asia-southeast1-a và một ở asia-southeast1-b trước kiểm thử resize. |
| Ứng dụng SmartTools, image build/push và migration | NOT RUN | Cần bằng chứng từ giai đoạn triển khai workload. |
| PVC, backup và restore ứng dụng | NOT RUN | Chưa có dữ liệu ứng dụng trong cụm dùng cho phép thử. |
| Chi phí thực tế | NOT RUN | Các mức 75–90 hoặc 110–125 USD cho 15 ngày trong nhật ký quyết định là dự toán. |

Cluster Standard có control plane tại asia-southeast1-a, một node pool private trải hai zone, Dataplane V2 và Workload Identity Federation. Cloud NAT hỗ trợ outbound và Artifact Registry có immutable tags. Tài khoản node có quyền GKE cơ bản và quyền đọc repository. Hai zone của worker không bảo đảm ứng dụng một replica hoặc PVC zonal luôn hoạt động khi mất một zone.

## Tạm dừng, bật lại và thu hồi

Mã Terraform và lệnh vận hành nằm trong [infra/gke](../infra/gke/README.md). Tạm dừng giảm VM về 0 và giữ cluster. Phí quản lý GKE còn tùy Free Tier, lưu trữ và IP NAT có thể tiếp tục được tính. Thu hồi hoàn toàn phải có plan riêng và lưu bản sao dữ liệu cần giữ trước khi thao tác.

### Kết quả kiểm thử thực tế

- **Pause PASS.** GKE xác nhận resize về 0 và danh sách VM của pool không còn worker. Cluster vẫn RUNNING.
- **Boot PASS.** GKE xác nhận resize lên 1 mỗi zone. Bước in trạng thái của lần chạy này bị lỗi do script được chỉnh lúc shell đang thực thi. Chạy lại lệnh status sau khi kiểm tra cú pháp đã xác nhận cả hai nhóm có targetSize 1 và isStable True. Compute Engine xác nhận hai VM RUNNING, đúng loại e2-standard-2, mỗi zone một VM.
- **Trạng thái cuối.** GKE và hai worker đang bật. Phép thử xác minh khôi phục capacity, chưa có workload hay dữ liệu ứng dụng để xác minh khôi phục sau pause.
