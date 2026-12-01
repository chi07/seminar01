# SmartTools GKE demo

Project `seminar01-515622`, Singapore. GKE Standard có control plane tại `asia-southeast1-a`. Pool `demo` trải qua zone `a` và `b`. Khi bật, mỗi zone có một worker `e2-standard-2` với boot disk 20 GiB. Node private dùng Cloud NAT để pull image ngoài Google và Private Google Access để truy cập dịch vụ Google. Cluster dùng DNS endpoint với xác thực GCP. Danh tính node có quyền GKE cơ bản và quyền đọc riêng repository Artifact Registry. Dataplane V2 hỗ trợ thực thi NetworkPolicy khi triển khai workload.

## Vận hành

Chạy từ thư mục workspace với gcloud đã đăng nhập đúng project.

```sh
./infra/gke/demo.sh status
./infra/gke/demo.sh pause
./infra/gke/demo.sh boot
```

`pause` đặt node pool về 0 mỗi zone. Pod sẽ dừng. Cluster, đối tượng Kubernetes, PVC và Artifact Registry tồn tại. Dữ liệu trên boot disk hoặc ephemeral volume của node sẽ mất. Phí worker dừng sau khi VM được thu hồi. Phí quản lý GKE có thể vẫn tính nếu Free Tier đã dùng hết, cùng phí lưu trữ còn giữ, NAT hoặc IP còn được cấp phát. `boot` đặt lại 1 node mỗi zone. Chờ node Ready, workload Ready và kiểm tra ứng dụng trước demo. Resize cập nhật số node ngoài Terraform. Khi chạy plan lại, truyền `-var=nodes_per_zone=1` nếu muốn giữ hai node hoặc `-var=nodes_per_zone=0` nếu muốn giữ trạng thái nghỉ.

## Terraform và kiểm chứng

```sh
terraform -chdir=infra/gke init
terraform -chdir=infra/gke fmt -check
terraform -chdir=infra/gke validate
export GOOGLE_OAUTH_ACCESS_TOKEN="$(gcloud auth print-access-token)"
terraform -chdir=infra/gke plan -var=nodes_per_zone=1
unset GOOGLE_OAUTH_ACCESS_TOKEN
```

Giữ local state và bản sao ở nơi kiểm soát truy cập. Bảo vệ xóa cluster đang bật. Khi cần thu hồi toàn bộ, kiểm kê dữ liệu cần giữ, sao lưu và diễn tập restore, đánh giá Terraform destroy plan rồi thực hiện theo phê duyệt riêng. Tạo lại từ Terraform chỉ phục hồi infra. Cần triển khai lại manifest, secrets và khôi phục dữ liệu nếu đã xóa môi trường.

Không dùng ảnh chụp cluster hoặc worker để xác nhận ứng dụng đang chạy. Workload, migration, PVC, smoke test và backup/restore cần bằng chứng riêng.

### Thu hồi toàn bộ sau khi đã sao lưu và được duyệt

Export và lưu manifest cần thiết, bí mật ở kho phù hợp, backup PostgreSQL và dữ liệu khác cần giữ trước khi xóa. Xác định và xử lý các PVC, disk, snapshot hoặc tài nguyên Kubernetes tạo ngoài Terraform vì chúng có thể tồn tại sau khi cluster bị xóa. Khi đã phê duyệt thu hồi, lập và xem riêng plan đặt `-var=protect_cluster_from_deletion=false` với số worker hiện tại. Áp dụng đúng plan này để gỡ bảo vệ. Sau đó lập `terraform plan -destroy -out=terminate.tfplan`, xác minh danh sách tài nguyên và chỉ apply plan hủy sau khi đã chấp thuận. Quy trình này cũng xóa repository image được quản lý trong cùng state. Boot sau khi thu hồi toàn bộ bắt đầu bằng Terraform plan với `nodes_per_zone=1`, rồi build/push image, triển khai và khôi phục dữ liệu từ bản sao đã lưu.
