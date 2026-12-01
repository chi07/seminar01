# Báo cáo từng bước — SmartTools, Seminar E3

Ngày thực hiện 24/11/2026. Đề tài **AI trong CI/CD và hạ tầng dạng mã**.

## Tóm tắt

Thực nghiệm trên SmartTools đánh giá ba loại cấu hình qua bài sinh mới và bài tự sửa có đối chứng. Đợt lặp ghi nhận **2/3** cấu hình mới qua bộ kiểm tra cục bộ, **6/9** lượt lỗi khôi phục bằng AI và **0/9** lượt khôi phục khi chạy lại nguyên trạng. Các lần từ chối YAML cho thấy phép đo nhạy với biểu diễn của workflow. Kết quả áp dụng cho ba lỗi cấu hình đã thử nghiệm. Các kết quả CI từ xa và GKE được theo dõi riêng.

## Câu hỏi nghiên cứu

- **RQ1.** Từ mô tả yêu cầu, AI sinh được bao nhiêu Dockerfile, workflow và cấu hình Terraform vượt qua bộ kiểm tra định trước?
- **RQ2.** Trên các lỗi cấu hình được xác nhận, nhánh sửa bằng AI đưa bao nhiêu lượt trở lại PASS trong tối đa ba vòng, so với chạy lại nguyên đầu vào một lần?
- **RQ3.** Những gì làm lệch phép đo khi bàn giao cho CI thực tế: lỗi trong artifact, giới hạn validator, môi trường chạy hay kết quả bị bộ chấp nhận từ chối?

## Tổng quan tài liệu

Tổng quan có phạm vi, tra cứu ngày 24/11/2026. Nhóm từ khóa gồm *automated software repair benchmark*, *agent execution feedback*, *GitHub Actions workflow syntax*, *Terraform validate* và *multi-stage Docker build*. Các bài nghiên cứu gốc giải thích cách đo khả năng sửa và sinh IaC. Tài liệu chính thức dùng để định nghĩa điều kiện kiểm tra và ranh giới áp dụng. Chưa thực hiện rà soát hệ thống có thống kê toàn bộ kết quả tìm kiếm.

| Nguồn | Đóng góp và cách dùng | Giới hạn khi áp dụng |
|---|---|---|
| Jimenez và cộng sự, ICLR 2024. [SWE-bench](https://arxiv.org/abs/2310.06770) | Dùng tác vụ lấy từ issue thực tế và kiểm tra bằng test. Đề tài áp dụng nguyên tắc đo bằng thực thi. | SmartTools dùng lỗi cấu hình chèn có chủ đích trên một repo. Không so trực tiếp tỷ lệ với SWE-bench. |
| Yang và cộng sự, NeurIPS 2024. [SWE-agent](https://papers.nips.cc/paper/2024/hash/5a7c947568c1b1328ccc5230172e1e7c-Abstract-Conference.html) | Giao diện của agent với file và công cụ thực thi ảnh hưởng khả năng sửa. Đề tài công bố ngữ cảnh, validator và ngân sách số vòng. | Pilot dùng ngữ cảnh thu hẹp vào một file và log. |
| Kon và cộng sự, NeurIPS 2024. [IaC-Eval](https://papers.nips.cc/paper_files/paper/2024/hash/f26b29298ae8acd94bd7e839688e329b-Abstract-Datasets_and_Benchmarks_Track.html) | Đánh giá Terraform theo yêu cầu hạ tầng được đặc tả. Gợi ý bổ sung kiểm tra hành vi và chính sách khi mở rộng. | Fixture local của nhóm hẹp hơn các tình huống AWS trong nghiên cứu. |
| Jouini, 2026, tiền ấn phẩm. [Verifier-First Evaluation](https://arxiv.org/abs/2607.20478) | Phân tầng lỗi theo validate, plan và kiểm tra chính sách. Hữu ích để diễn giải lỗi backend của pilot. | Kết quả của tiền ấn phẩm thuộc benchmark và mô hình riêng. |
| Souppaya, Scarfone và Dodson, 2022. [NIST SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) | Khung thực hành phát triển phần mềm an toàn. Dùng làm cơ sở thảo luận kiểm soát quy trình và bằng chứng. | Pilot không đánh giá mức tuân thủ SSDF. |
| Docker, GitHub và HashiCorp. [Multi-stage builds](https://docs.docker.com/build/building/multi-stage/) · [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [terraform validate](https://developer.hashicorp.com/terraform/cli/commands/validate) | Định nghĩa cấu trúc artifact và phân biệt kiểm tra Terraform tĩnh với kiểm tra theo ngữ cảnh chạy. | Build local và kiểm tra JSON chỉ đại diện một phần hành vi CI thật. |

## Bước 1 — Cố định đầu vào và kiểm tra môi trường · PASS

- Mã nguồn đối chứng cho Docker lấy từ Git commit `b80520b6838e5af3e93ba0a1a6a3249257e1fc96` bằng `git archive HEAD`. SmartTools đang chạy cục bộ có thêm thay đổi giao diện và danh mục ngoài commit đối chứng.
- `docker compose config --services` liệt kê 17 dịch vụ. `docker compose ps -a` cho thấy 15 dịch vụ healthy, OTel Collector đang chạy và migration thoát mã 0.
- Đã xác minh Docker Compose v5.5.0, Terraform v1.16.6 và Codex CLI 0.169.0-alpha.11.1. Codex CLI dùng model mặc định của phiên và lượt này chưa ghi được định danh model.
- Gcloud xác nhận tài khoản có định danh `devopsinsider` đang hoạt động và project mặc định là `seminar01-515622`. Billing, quota và quyền triển khai chưa được kiểm tra.

## Bước 2 — Sinh mới ba cấu hình · PASS sau hiệu chỉnh validator

| Artifact AI sinh | Kiểm tra đầu | Kiểm tra lại cùng artifact |
|---|---|---|
| Dockerfile cho `user-service` | PASS · Docker build tạo được image | PASS |
| GitHub Actions chạy build khi PR | PASS · cấu trúc workflow và build command chạy local | PASS |
| Terraform local | FAIL ở `plan` · artifact khai báo backend `local` tường minh nên cần khởi tạo backend | PASS sau khi thêm `terraform init` trước `plan` |

Ba artifact do Codex CLI sinh trong ba phiên riêng, chỉ nhận mô tả đầu vào. Prompt, file và log lần đầu được lưu trong [generation](e3-evidence/generation). Lần kiểm tra lại dùng nguyên ba artifact và được lưu trong [generation-v2](e3-evidence/generation-v2). Dockerfile mới qua bài đo build cho một service. Smoke test Compose ở bước 1 dùng cấu hình đang chạy. Workflow mới qua kiểm tra cục bộ. Terraform fixture chỉ sinh kế hoạch local với `terraform_data`.

## Thiết kế đánh giá

```mermaid
flowchart LR
    A[Artifact chuẩn] --> B{Validator PASS}
    B -->|Có| C[Chèn một lỗi]
    C --> D{Xác nhận FAIL}
    D -->|Có| E[Chạy lại nguyên đầu vào]
    D -->|Có| F[Codex nhận file và log]
    F --> G{Bản sửa được chấp nhận}
    G -->|Có| H[Chạy lại validator]
    G -->|Từ chối, còn lượt| F
    H --> I[Exit code, log và diff]
    E --> I
```

*Hình 1. Thiết kế đối chứng và nhánh AI trong đợt lặp.*

Mỗi lượt dùng bản sao mới. Nhánh đối chứng giữ nguyên cấu hình hỏng và chạy lại một lần để phát hiện khả năng phục hồi do môi trường. Nhánh AI nhận cùng file và log lỗi ban đầu, có tối đa ba lời gọi độc lập. Phiên AI không nhận đáp án chuẩn. Validator chỉ thực thi bản sửa vượt qua bộ so sánh. Điều kiện này hạn chế việc chạy lệnh ngoài phạm vi, đồng thời có thể loại các bản sửa tương đương về hành vi.

## Bước 3 — Chèn lỗi và tự sửa · PASS ở hai ca trong lượt đầu

| Ca | Lỗi chèn | Đối chứng → lỗi → kết quả vòng sửa | Thời gian Codex |
|---|---|---|---:|
| Dockerfile | `COPY` tham chiếu file module không tồn tại | PASS → FAIL → PASS ở vòng 1 | 13,59 giây |
| Pipeline | Sai tên Dockerfile trong bước build | PASS → FAIL → 3 bản trả về bị bộ so sánh từ chối | 7,82 / 7,88 / 7,66 giây |
| Terraform local | Tham chiếu input variable chưa khai báo | PASS → FAIL → PASS ở vòng 1 | 6,44 giây |

Runner tự gọi Codex khi validator thất bại và dùng lại validator ban đầu để kiểm chứng bản sửa được chấp nhận. Lượt đầu dùng so sánh văn bản với fixture chuẩn. Lượt bổ sung cho pipeline dùng so sánh nội dung JSON, chấp nhận khác biệt khoảng trắng và thứ tự key. Lượt bổ sung chuyển **PASS ở vòng 1, 8,16 giây**. Kết quả này được lưu riêng vì giao thức đã thay đổi. Ca Terraform cũng PASS ở vòng 1 (7,30 giây) khi chạy lại với bước khởi tạo backend đã bổ sung. [Lượt đầu](e3-evidence/pilot-v1) · [Lượt bổ sung pipeline](e3-evidence/pilot-v2) · [Lượt bổ sung Terraform](e3-evidence/pilot-v2-terraform)

Bộ chấp nhận yêu cầu khôi phục cấu hình tương đương fixture chuẩn. Kết quả đo mức khôi phục trong ba tình huống đã biết. Các bản sửa theo hướng khác cần một bộ kiểm tra về hành vi rộng hơn.

## Bước 4 — Tổng hợp chỉ số · PASS cho pilot

| Chỉ số | Kết quả | Mẫu số |
|---|---:|---|
| Sinh đúng ở lần kiểm tra đầu | 2/3 (66,7%) | Ba lượt sinh có artifact |
| Artifact sinh ban đầu qua kiểm tra sau khi hiệu chỉnh validator | 3/3 (100%) | Cùng ba artifact, không sinh lại |
| Lượt sinh có lỗi cấu hình quy cho artifact | 0/3 (0%) | Một lượt trượt do thiếu bước khởi tạo backend ở trình kiểm tra |
| Tự sửa thành công ở lượt đầu | 2/3 (66,7%) | Ba ca có đối chứng PASS và lỗi chèn FAIL |
| Tự sửa pipeline ở lượt bổ sung | 1/1 (100%) | Một ca chạy theo quy tắc so sánh JSON |
| Kiểm tra phát hiện được lỗi đã chèn | 3/3 (100%) | Ba lỗi cấu hình được chèn có chủ đích |

Thời gian ở bước 3 là thời gian gọi Codex, đo riêng với thời gian build và validate. Các tỷ lệ chỉ mô tả pilot. Bộ 30 ca × 3 lượt độc lập chưa chạy.

## Đợt lặp theo rubric — đối chứng chạy lại và tự sửa

Ba loại lỗi, mỗi loại lặp ba lần trên bản sao mới. Phiên Codex CLI báo model **gpt-6.2-sol** trong log model đã lưu. Cả 9 lượt có bản chuẩn PASS và bản chèn lỗi FAIL.

| Artifact | Lượt đủ điều kiện | Chạy lại nguyên lỗi PASS | AI + validator PASS | Phản hồi AI bị từ chối |
|---|---:|---:|---:|---:|
| Dockerfile | 3 | 0/3 | 3/3 | 0 |
| GitHub Actions | 3 | 0/3 | 0/3 | 6 |
| Terraform local | 3 | 0/3 | 3/3 | 0 |
| **Tổng** | **9** | **0/9** | **6/9** | **6** |

Đối chứng **0/9** và AI **6/9** phản ánh khả năng khôi phục trong chính ba dạng lỗi thiết kế. Chín lượt là lần lặp của ba ca. Báo cáo giữ đơn vị này và dùng thống kê mô tả. Có **1 lượt gọi AI hết thời gian**. Lượt hết thời gian vẫn thuộc mẫu số đầu-cuối và được ghi riêng. Ngân sách gọi AI tối đa ba lần, còn đối chứng chạy lại một lần, nên phép đo không so sánh trực tiếp chi phí hoặc thời gian.

**Phân tích hậu nghiệm.** Có **5 phản hồi pipeline dạng YAML** khi phân tích có cấu trúc tương đương fixture JSON. Kiểm tra này chuẩn hóa khóa sự kiện `on` trước khi đọc bằng Ruby Psych và chỉ so sánh dữ liệu. Không đổi nhãn PASS của giao thức ban đầu. Việc tách lỗi biểu diễn khỏi lỗi hành vi giúp giải thích vì sao tỷ lệ đầu-cuối thấp hơn số bản sửa hữu ích.

[Bảng tổng hợp](e3-evidence/replication/summary.csv) · [Kiểm tra biểu diễn pipeline](e3-evidence/replication/pipeline-format-audit.csv) · [Log và prompt từng lượt](e3-evidence/replication)

## Đợt lặp theo rubric — sinh cấu hình

Lặp lại bài sinh một lần cho mỗi artifact với cùng mô tả. Đã ghi **gpt-6.2-sol** từ đầu ra CLI và lưu nguyên văn prompt cùng phản hồi.

| Artifact | Exit code | Nhận định |
|---|---:|---|
| Dockerfile | 0 | Docker build tạo image cho `user-service`. |
| GitHub Actions | 1 | Bộ kiểm tra yêu cầu `on` dạng object. AI dùng danh sách sự kiện và đặt working directory là `.`. Danh sách sự kiện là cú pháp GitHub Actions hỗ trợ. Chưa có lượt chạy GitHub để đánh giá artifact này. |
| Terraform local | 0 | `fmt`, `validate` và `plan` qua sau khi đã cố định bước init backend trong giao thức. |

Tỉ lệ được validator cục bộ chấp nhận ngay lần đầu là **2/3** cho đợt này. Đây là phép đo acceptance của harness. Ca workflow cần được xem là từ chối do biểu diễn, chưa đủ bằng chứng để quy thành lỗi workflow thực thi. [Nguồn cú pháp GitHub Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax) · [Prompt và đầu ra thô](e3-evidence/replication/generation)

## Bước 5 — GitHub Actions và GKE · NOT RUN

- Workflow pilot nằm ở `projects/e-commerce/.github/workflows/seminar-ci.yml`. GitHub-hosted runner chưa chạy vì workflow mới hiện ở workspace cục bộ, chưa có ref trên remote chứa workflow.
- Terraform GKE, release lên GKE và smoke test cluster chưa chạy. Kết quả `plan` trong pilot là của fixture local. Giai đoạn GKE cần xác nhận project đích, ngân sách, requests của workload và phạm vi thao tác cloud. Database, lưu trữ media, IAM và đường kết nối từ runner là các quyết định mở.
- GCP chỉ được kiểm tra cấu hình đăng nhập và project mặc định. Chưa bật API, push image, provision, apply hay thay đổi DNS từ phiên thực nghiệm.

## Kết luận

Codex đã sinh được cấu hình có thể build hoặc lập kế hoạch trong môi trường local và có thể khôi phục một số lỗi xác định. Giá trị thực nghiệm nằm ở việc truy được mỗi lần PASS hoặc FAIL đến lệnh, log và bản vá tương ứng. Kết quả pipeline cho thấy validator cần chấp nhận các biểu diễn tương đương và có thêm bằng chứng thực thi trước khi đánh giá khả năng triển khai.

## Tái chạy trên bản sao thử nghiệm

Chạy trong `projects/e-commerce` với Docker hoạt động và Codex CLI đã xác thực. Mỗi lệnh sử dụng thư mục kết quả riêng. Khi chạy `--verify`, kiểm tra nội dung artifact trước vì validator thực thi Dockerfile hoặc Terraform.

```bash
pilot_dir=$(mktemp -d)
for round in 1 2 3; do
  python3 experiments/pilot.py --auto-repair --output "$pilot_dir/round-$round"
done
PYTHONDONTWRITEBYTECODE=1 python3 experiments/summarize.py "$pilot_dir"

generation_dir=$(mktemp -d)
PYTHONDONTWRITEBYTECODE=1 python3 experiments/generate.py --output "$generation_dir"
PYTHONDONTWRITEBYTECODE=1 python3 experiments/generate.py --verify --output "$generation_dir"
```


## Phụ lục — Minh bạch sử dụng AI

| Công cụ | Mục đích | Hồ sơ kiểm chứng |
|---|---|---|
| Codex CLI | Đối tượng nghiên cứu. Sinh file, sửa cấu hình từ thông báo lỗi. | Prompt sinh và artifact xuất ra của pilot được lưu trong generation. Đợt lặp lưu prompt đầy đủ, câu trả lời trước chuẩn hóa và model do CLI báo khi có. |
| Codex trong ứng dụng | Hỗ trợ viết runner, rà tài liệu, tổng hợp số liệu và soạn tài liệu bảo vệ. | Mã runner, log validator, các bảng kết quả và nhật ký hội thoại. |
| Docker, GitHub Actions, Terraform | Công cụ thực thi hoặc mục tiêu kiểm tra. | Exit code và log; runner GitHub từ xa được đánh dấu chưa chạy. |

Pilot cũ chưa lưu đầy đủ phản hồi bị từ chối và chưa lưu định danh model. Giữ nguyên khoảng trống đó. Các nguồn được đối chiếu với bài gốc hoặc tài liệu nhà cung cấp khi soạn. Từng thành viên cần đọc và xác nhận các nguồn thuộc phần mình trình bày, đối chiếu ít nhất một hàng kết quả với log và diễn giải được mẫu số.

## Phụ lục — Bảo vệ và đóng góp cá nhân

Kịch bản tham chiếu 10 phút, điều chỉnh theo thời lượng giảng viên giao. [Slide bảo vệ SmartTools](presentation/SmartTools-E3-Pilot.pptx)

| Thời gian | Nội dung | Việc cần tập |
|---|---|---|
| 0:00–1:30 | Bài toán SmartTools, RQ1–RQ3 và hai nghiên cứu gốc | Giải thích phạm vi so với SWE-bench. |
| 1:30–4:00 | Quy trình đối chứng, lỗi chèn, validator và điều kiện dừng | Chỉ ra sự khác nhau giữa hai phép đo sinh và sửa. |
| 4:00–6:00 | Demo một lỗi Dockerfile và bản vá | Trình bày log FAIL, diff, exit 0. Chuẩn bị log sẵn nếu demo trực tiếp gặp trục trặc. |
| 6:00–8:30 | Kết quả, độ nhạy với validator, ca bị từ chối và hạn chế | Đọc số đếm trước, tỷ lệ sau. Giải thích vì sao không suy rộng ra production. |
| 8:30–10:00 | Kết luận, minh bạch AI và bằng chứng | Mỗi thành viên tự giải thích được một kết quả và một hạn chế. |


| Câu hỏi phản biện | Ý chính cần giải thích |
|---|---|
| Đối chứng chạy lại đo điều gì? | Kiểm tra khả năng một lỗi biến mất khi môi trường được chạy lại với cùng đầu vào. Lỗi cấu hình xác định thường vẫn tồn tại. |
| Vì sao có 9 lượt và chỉ 3 loại lỗi? | Mỗi loại lỗi được lặp 3 lần. Lặp lại giúp quan sát biến động đầu ra của AI trong cùng tình huống. |
| Terraform local khác Terraform GKE ở đâu? | Fixture local kiểm tra cú pháp, biến và plan. GKE có provider, state, IAM, mạng và điều kiện triển khai thật cần xác minh thêm. |
| Khi nào bản vá có thể hữu ích dù bị từ chối? | Một workflow YAML có thể chứa cùng dữ liệu và lệnh build với JSON đối chứng. Bộ chấp nhận của pilot chỉ đọc JSON. |
| Bằng chứng nào xác nhận pipeline chạy thật? | URL hoặc run ID, commit SHA, sự kiện, runner và log từng bước trên GitHub Actions. |

| Hạng mục | Người phụ trách | Người rà chéo | Minh chứng thực tế | Xác nhận |
|---|---|---|---|---|
| Nghiên cứu nền và kiểm tra trích dẫn | Nhóm điền | Nhóm điền | Bản đọc và ghi chú nguồn | Chờ nhóm |
| Runner, dữ liệu và tái lập | Nhóm điền | Nhóm điền | Commit, log của lượt tái chạy | Chờ nhóm |
| Phân tích và bảo vệ | Nhóm điền | Nhóm điền | Bản tập, phản biện, thời lượng thực tế | Chờ nhóm |

Đánh giá chéo dựa trên chất lượng minh chứng, khả năng tái lập và giải thích phần việc. Mỗi người ghi một đóng góp cụ thể, một điểm cần cải thiện và minh chứng kèm theo. Tên, điểm và lịch tập cần được nhóm xác nhận từ việc thực tế đã làm.


## Đối chiếu rubric

| Tiêu chí | Trọng số | Hồ sơ | Việc còn thiếu để nộp |
|---|---:|---|---|
| Hiểu vấn đề và tổng quan tài liệu | 20% | RQ1–RQ3, bảng nghiên cứu gốc và tài liệu chính thức | Nhóm đọc nguồn và xác nhận cách diễn giải. |
| Phương pháp, thiết kế thực nghiệm | 20% | Cấu hình sạch, lỗi chèn, đối chứng chạy lại, tiêu chí PASS, mã runner | Đo thêm loại lỗi độc lập và xác minh runner GitHub nếu phạm vi nộp yêu cầu CI thật. |
| Kết quả và phân tích phản biện | 25% | Dữ liệu thô, mẫu số, kết quả lần đầu và lần hiệu chỉnh | Giữ mô tả sát phạm vi một repo và ba loại lỗi. |
| Báo cáo viết | 10% | Câu hỏi, nền tảng, phương pháp, kết quả, hạn chế, tài liệu và phụ lục | Nhóm rà soát bản nộp cuối theo thể thức của môn. |
| Thuyết trình và trả lời | 15% | Kịch bản 10 phút và bộ câu hỏi phản biện | Nhóm diễn tập, đo thời lượng thực và ghi nhận người trả lời. |
| Làm việc nhóm, đóng góp cá nhân | 10% | Bảng phân công và khung đánh giá chéo | Thành viên tự ghi công việc thực tế và xác nhận chéo. |
