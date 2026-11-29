# Kế hoạch triển khai và chi tiêu đầu tư có phạm vi — 2026-11-29

Nhánh chuẩn hóa tăng **19,96 → 24,85/100** trên cùng 24 nguồn, 120 đơn vị công ty và
51 dữ kiện reader đã lưu. Nhận thêm 3 liên hệ công ty từ **một cụm tin**, chỉ ở mức bối cảnh;
không tăng số tin ưu tiên. Production giữ 10,64/100, legacy giữ 25,18/100.
Reference AI đã lộ, không phải đánh giá mù mới hoặc human gold.

## Thay đổi dùng chung

- Thêm DEPLOYMENT_PLAN, DEPLOYMENT_INTENT và CAPITAL_SPENDING_CHANGE vào catalog.
  Không có ticker/headline thật trong quy tắc; không sửa hồ sơ, nhãn hoặc trọng số.
- Phân biệt đề xuất/kế hoạch (FORWARD_LOOKING) với ý định sơ bộ (EXPLORATORY_INTENT).
  Ý định có thể liên quan nhưng không tự trở thành cảnh báo ưu tiên; engine đọc lại
  chính sách hiện hành, không tin trường attention do trace cung cấp.
- Capex cần chủ thể literal và tài sản/thị trường rõ trong chính dữ kiện. Ngân sách,
  guidance hoặc expectation giữ trạng thái kế hoạch. Không biến chi tiêu đầu tư thành
  vốn huy động hoặc công suất đã hoàn thành; không suy số tiền, tỷ lệ, dấu tác động hay thời hạn.
- Dùng lớp tài sản độc lập với thứ tự rule để tránh fallback sang cơ chế rộng hơn.
  Một negative test mới đã phát hiện investment returns bị nhận thành financing;
  đã chặn bằng phân nhóm đối tượng tài chính dùng chung. Không vá theo công ty.
- Giữ nguyên kiểm tra nguồn/revision, graph/membership, review clocks, vendor scope,
  narrative tùy chọn, writer revalidation và trạng thái UNKNOWN của tác động tài chính.

## Kết quả đo

| Nhánh chuẩn hóa | Trước | Sau |
| --- | ---: | ---: |
| Điểm công ty | 19,96 | 24,85 |
| Relevance TP / FP / FN / unresolved | 5 / 0 / 40 / 24 | 8 / 0 / 37 / 24 |
| Priority TP / FP / FN / unresolved | 5 / 0 / 18 / 33 | 5 / 0 / 18 / 33 |
| Cụm có positive được nhận diện | 3 | 4 |

Đã rà soát cả 4 đường graph mới tạo 3 liên hệ: conditional demand theo hồ sơ, không
xác nhận nhà cung cấp/khách hàng/đơn hàng hay vốn đã cam kết. Một công ty có hai đường
cho cùng sự kiện, vẫn một mục thẻ công ty. Có 24 source packets, 4 packet có nội dung
và tổng 8 mục thẻ công ty được chuẩn bị; không phải 8 tin đã sinh hoặc nghiệm thu.
Đây là cách đếm tách rõ article packet và company-card entry; các báo cáo trước gọi
những mục thẻ này là writer packets. **0 model calls mới, 0 tin mới sinh, 0 push.**

Cả 3 liên hệ mới được reference AI gán PRIORITY, còn engine giữ context-only. Vì vậy
chúng vẫn là 3 ca bỏ sót ưu tiên, không phải bằng chứng rằng hạ mức cảnh báo là đúng.
Cần liên kết dữ kiện cùng sự kiện và ngữ cảnh dự án có nguồn để đánh giá lại; không
nới mọi ý định thành ưu tiên chỉ nhằm khớp nhãn cũ.

37 tests synthetic mới; bộ tập trung 212 tests đạt, Ruff/mypy đạt. Hai benchmark cố định
không đổi quyết định; quality_gate current trên mã cuối. CI [46253400828](https://github.com/linhpmvpub/Narrative/actions/runs/46253400828) đạt trên runtime `4ce97648949de975259b5edae976b940c905cca8`: 2276 tests SQLite + 2276 tests PostgreSQL; lint, mypy 195 files, JS, migrations/seed/replay/downgrade, hai dependency audits và 8 syntax + 8 actor smoke đều đạt. Mỗi backend có một warning Starlette đã tồn tại.
Giữ negative test thất bại ban đầu trong validation history; không đổi nhãn để làm đẹp điểm.

## Tự đánh giá và bước tiếp theo

Mức tăng chỉ đến từ nhóm ý định triển khai trên một cụm đã lộ; capex/kế hoạch rõ mới có
bằng chứng synthetic. Chưa chứng minh mở rộng tốt trên nguồn mới. Recall liên quan còn
8/45 (17,8%); 24 đơn vị chưa có đồng thuận. Ưu tiên tin chưa cải thiện trong lượt này.
Thiếu asset scope hoặc chủ thể trong nguồn vẫn có thể gây bỏ sót; không tự bù bằng graph.

Tiếp theo: nối giao hàng và hạn chế tiếp cận/cấp phép vào catalog với phạm vi sản phẩm,
vai trò và cạnh chính xác; cải thiện tham chiếu chủ thể–tài sản có bằng chứng. SNDK vẫn
thiếu typed activity scope. Sau đó kiểm writer về số/kỳ fiscal và tiếng Việt, rồi mới
khóa 100 cụm chưa dùng với nguồn đầy đủ để đánh giá mù. Chưa promote vào feed thật.

Private root: `source-cache/operating-plans-2026-11-29`, dùng `plans-experiment/plans`
cho engine replay và `plans-company/plans-legacy` cho benchmark. Dữ liệu chi tiết local/ignored.
Thông báo thật/synthetic live tắt; main LLM_MODE=none. Không mở model server hoặc cloud.
[Contract](../docs/normalized-mechanism-catalog.md) · [Aggregate](operating-plans-2026-11-29.json).
