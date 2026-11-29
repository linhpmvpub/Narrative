# Catalog cơ chế từ sự kiện chuẩn hóa — 2026-11-29

Nhánh reader → engine tăng **8,73 → 19,96/100** trên cùng24nguồn/120đơn vị công ty,
giữ nguyên51dữ kiện reader, hồ sơ, nhãn và trọng số. Thêm3liên hệ có điều kiện từ **một cụm tin**;
không coi đó là3sự kiện độc lập hoặc bằng chứng tổng quát hóa. Benchmark production vẫn10,64,
legacy25,18, không thay đổi quyết định. Reference AI đã lộ, không phải holdout mới/human gold.

## Đã triển khai

Catalog dùng chung cho cơ sở/công suất, compute deployment, tài trợ dự án và tích hợp sản phẩm.
Đọc actor/action/asset literal; database giữ phạm vi thị trường/sản phẩm và cạnh quan hệ đã duyệt.
Nhãn group của reader chỉ để chẩn đoán; engine kiểm loại sự kiện và điều kiện. Không có tên
công ty/ticker/headline thật trong quy tắc mới. Không đổi database hoặc trọng số để hợp thức hóa tin.

Giữ clock/revision/review, membership/path, vendor/role và scope gates. Không fallback sang
lexical route khi typed contract bị từ chối. Tách hành động–tài sản, chủ thể–chủ sở hữu/khách hàng,
linh kiện/phần mềm–cơ sở hạ tầng, vốn tài trợ–từ đa nghĩa. Giá hàng hóa giữ ngưỡng cũ.
Writer packet có engine mechanism riêng với conditions/parametersUNKNOWN; catalog đổi làm draft cũ hết hiệu lực.

Đợt đầu catalog8,73không khôi phục tin. Mở rộng nhóm scaling cơ sở (double/triple/halve,
footprint/capacity) đưa lên19,96; bốn negative tests tài chính ban đầu phát hiện doanh thu/lợi nhuận
có thể bị hiểu nhầm là công suất, đã sửa bằng guard chung. Headline infinitive được giữ là kế hoạch,
không coi readerREPORTED là hoàn tất. Không tính thêm MW, tỷ lệ doanh thu hay tác động tài chính.

## Đo kiểm

| Chỉ tiêu nhánh chuẩn hóa | Trước | Sau |
| --- | ---: | ---: |
| Điểm công ty | 8,73 | 19,96 |
| Relevance TP / FP / FN / unresolved | 2 / 0 / 43 / 24 | 5 / 0 / 40 / 24 |
| Priority TP / FP / FN / unresolved | 2 / 0 / 21 / 33 | 5 / 0 / 18 / 33 |
| Số cụm có positive được nhận diện | 2 | 3 |

4typed routes tạo3company contexts mới; một công ty có hai đường cùng tin, vẫn một card packet.
Rà soát đủ4routes: chỉ demand exposure theo hồ sơ; không xác nhận quan hệ với pháp nhân trong tin,
đơn hàng, supplier/customer identity, tiền đã giải ngân hoặc công suất đã vận hành.5writer packets
được chuẩn bị, **0LLM calls mới, 0tin mới sinh, 0push**. Không gọi packets là thẻ đã nghiệm thu.

175focused tests và66tests lưu nguồn đạt; nhóm sau chạy ngoài Windows sandbox do hard-link bị chặn.
Ruff/mypy195đạt; hai fixed benchmarks và quality_gate current sau runtime cuối. CI [46251092115](https://github.com/linhpmvpub/Narrative/actions/runs/46251092115) SUCCESS trên đúng runtime `c2c339ab1ba35a8faffc58b80a263f85e672d258`: 2239 SQLite + 2239 PostgreSQL; lint/mypy195, JS, migrations/seed/replay/downgrade, hai dependency audits và 8syntax+8actor smoke đạt.
Các lần fixture lỗi, sandbox lỗi, regression phát hiện và các replay trung gian đều được ghi lại.

## Hạn chế và bước tiếp theo

Recall còn thấp (5/45ca liên quan được nhận diện),24ca chưa có đồng thuận; chưa chứng minh chất lượng
trên tin mới. Nhóm hành động/phạm vi còn hẹp; nguồn RSS thiếu context,15actor unknown không đồng nghĩa
15lỗi. SNDK chưa có typed activity binding trong tập profile này. Không mở phạm vi chỉ để tăng điểm.

Ưu tiên tiếp theo: chuẩn hóa các nhóm thay đổi chi tiêu đầu tư/kế hoạch vận hành, giao hàng và cấp phép
vào cùng framework, kèm quan hệ tài sản/chủ thể có nguồn và exact scope; tách thiếu extraction với
thiếu mechanism/profile. Sau đó xử lý số/kỳ fiscal và diễn giải tiếng Việt của writer, rồi mới khóa
100cụm chưa dùng và kiểm đánh giá mù. Tích hợp feed/correction/delivery thật vẫn chưa hoàn tất.

Dữ liệu chi tiết ở `source-cache/normalized-catalog-2026-11-29`; accepted-experiment/accepted là
engine replay cuối, accepted-company/accepted-legacy là benchmark hiện hành. Cả final/scaling/pilot
là lịch sử, không tự ghi đè. Thông báo thật/synthetic live=false; mainLLM_MODE=none.
Xem [contract](../docs/normalized-mechanism-catalog.md) và [aggregate](normalized-catalog-2026-11-29.json).
