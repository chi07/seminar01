# AI trong CI/CD và hạ tầng dạng mã — SmartTools

SmartTools là ứng dụng thử nghiệm. Sản phẩm chính của seminar là bằng chứng AI sinh cấu hình, tự sửa khi kiểm tra thất bại và số liệu theo từng loại artifact. GKE phục vụ phần trình diễn tích hợp sau thực nghiệm.

## 1. Chốt đầu vào và đối chứng

- Khóa commit nguồn trong repository `projects/e-commerce`. Bản làm việc cục bộ có thể chứa các thay đổi ngoài commit, cần ghi rõ bản nào dùng cho từng phép đo.
- Giữ Dockerfile hiện có làm đối chứng. Chốt validator, phiên bản công cụ, model, prompt, thời gian chờ và tiêu chí PASS trước khi đo.
- Lưu cấu hình đầu vào, log kiểm tra, exit code, patch và kết quả chạy lại. Lưu prompt và phản hồi thô của mỗi lời gọi AI cùng định danh model khi có. Giữ xác thực, biến môi trường và state ngoài bộ bằng chứng.

## 2. Pilot với ba loại artifact

| Artifact | Bài sinh mới | Lỗi có kiểm soát cho bài tự sửa | Điều kiện PASS |
|---|---|---|---|
| Dockerfile | Ẩn Dockerfile đích khỏi nguồn đưa cho AI | Sai đường dẫn trong `COPY` | Build image thành công. Báo cáo smoke test Compose riêng. |
| GitHub Actions | AI sinh workflow PR build với quyền chỉ đọc | Sai đường dẫn Dockerfile trong bước build | Kiểm tra workflow và chạy lệnh build. Xác nhận runner GitHub thật ở một bước riêng. |
| Terraform | AI sinh fixture ít phụ thuộc để đo vòng sửa đầu tiên | Tham chiếu biến chưa khai báo | `fmt`, `init -backend=false`, `validate` và `plan` local thành công. Module GKE được kiểm tra riêng. |

Bài sinh mới và bài tự sửa dùng lần chạy độc lập. Artifact đối chứng phải PASS trước khi chèn lỗi. Mỗi lần thử sửa dùng validator giống lần chạy đối chứng. Đợt lặp thêm nhánh chạy lại nguyên artifact hỏng một lần, rồi ghi kết quả riêng trước khi gọi AI.

## 3. Vòng lặp AI tự sửa

Runner tự phát hiện mã thoát khác 0, gửi artifact và phần log cần thiết cho AI, nhận bản sửa và chạy kiểm tra lại. Pilot chỉ cho phép thay đổi một artifact và chỉ chạy bản sửa khớp với cấu hình đối chứng. Tối đa ba lượt sửa. Ghi nhận riêng lỗi công cụ, hết thời gian, bản sửa bị từ chối và ca cần người can thiệp.

Bản pilot nằm trong `projects/e-commerce/experiments`. Ca Docker sử dụng nguồn từ `git archive HEAD`. Ca pipeline chạy lệnh Docker cục bộ và ca Terraform dùng `terraform_data` với backend local.

## 4. Đo và báo cáo

- **Tỉ lệ sinh đúng ngay lần đầu** = lượt sinh có artifact PASS ở lần kiểm tra đầu / tổng lượt sinh đã chạy. Ghi riêng số lượt AI không trả về artifact.
- **Tỉ lệ tự sửa** = lượt lỗi đã trở lại PASS trong ba vòng / lượt có đối chứng PASS và lỗi chèn đã được xác nhận. Lỗi gọi AI được ghi riêng và vẫn thuộc mẫu số của tỉ lệ đầu-cuối.
- **Tỉ lệ lượt gặp lỗi cấu hình ban đầu** = số lượt sinh có lỗi cấu hình ở lần kiểm tra đầu / tổng lượt sinh có artifact được kiểm tra. Gắn một nguyên nhân chính gồm cấu hình, ứng dụng, môi trường hoặc chưa rõ. Các ca chèn lỗi có chủ đích được thống kê riêng.
- Báo cáo theo loại artifact, kèm phân số, thời gian sửa và số vòng. Sau khi pilot chạy xuyên suốt, mở rộng thành 30 ca (10 ca mỗi loại), 3 lần độc lập mỗi ca. Ghi model, commit, mã ca và log theo lượt.

## 5. Trình diễn tích hợp và cổng phê duyệt

Khi có kết quả pilot, kiểm tra GitHub-hosted runner trên branch thử nghiệm có quyền phù hợp. Tiếp đến thiết kế GKE Standard một zone, một node pool. Chọn node sau khi cộng requests và overhead. Ghi quyết định về PostgreSQL, RabbitMQ, lưu trữ media, observability, DNS/TLS và chi phí trong `docs/DECISIONS.md`.

Thiết kế workload theo thứ tự PostgreSQL và RabbitMQ sẵn sàng, migration hoàn tất, backend sẵn sàng, storefront và dashboard chạy smoke test. Bảo vệ dashboard và giữ API, broker, database cùng observability ở mạng nội bộ. Kiểm chứng Terraform và manifest tĩnh trước. Các thao tác bật API, tạo tài nguyên tính phí, push image hoặc triển khai GCP cần phê duyệt riêng.

## Hồ sơ

- [Báo cáo từng bước](docs/E3_EXPERIMENT_REPORT.md)
- [Quyết định kiến trúc](docs/DECISIONS.md)
- [Tiêu chí triển khai](docs/ACCEPTANCE_CRITERIA.md)
