# Hạn chế truy cập theo dữ kiện chuẩn hóa — 2026-11-29

Benchmark nhánh thử giữ **29,46/100**; production giữ **10,64**, legacy **25,18**.
Không thay đổi quyết định trên cùng 24 nguồn, 120 đơn vị công ty và 51 dữ kiện reader.
Đối chiếu120 đơn vị xác nhận dữ kiện, trích dẫn, rank, vai trò, đường graph và kết quả
narrative giữ nguyên; thay đổi hash catalog/decision ID là thay đổi phiên bản hợp lệ.
Lượt này hoàn thiện cấu trúc kiểm soát phạm vi; **chưa chứng minh tăng chất lượng trên tin thật**.
Reference AI đã lộ, không phải đợt đánh giá mù mới hoặc nhãn con người.

## Phần đã triển khai

- Nối access contract có relationship ID vào catalog chuẩn hóa. Engine dùng actor,
  action và asset literal do reader cung cấp; không chạy lại bộ ghép câu rộng để lấy
  một sự kiện khác sau khi dữ kiện chuẩn hóa bị từ chối.
- Kiểm tra cấu trúc chủ động hoặc bị động với tác nhân rõ. Chủ thể ra hạn chế khác
  công ty chịu ảnh hưởng; không tự xác nhận danh tính cơ quan quản lý hay đối tác.
- Tên công ty và tài nguyên compute phải nằm trong cùng đối tượng được trích từ nguồn.
  Ví dụ giả lập `Agency restricts access to Cedar GPUs` dùng cấu trúc chung; tên riêng
  đến từ hồ sơ có nguồn, không có nhánh code/ticker/headline cụ thể.
- Giữ đúng cạnh access/demand đã khai báo, đường sở hữu, thời hạn review và trạng thái
  bằng chứng. Không có cạnh đúng hoặc đối tượng nguồn đủ rõ thì giữ lại, không suy bổ sung.
- Phân biệt hạn chế truy cập với cấp phép, xin phép, phê duyệt hoặc dừng giao hàng.
  Các nhóm sau cần contract riêng; chưa triển khai trong lượt này.
- Writer nhận `legal_status_verified=false`; trạng thái kế hoạch, financial impact và
  horizon chưa xác định được bảo toàn. Narrative tùy chọn không đổi company decision;
  chỉ biểu diễn liên hệ có điều kiện, không xác nhận luận điểm. Writer finalization
  kiểm lại phiên bản nguồn, profile và catalog trước khi nhận preview.

## Kiểm chứng

| Chỉ tiêu nhánh thử | Trước | Sau |
| --- | ---: | ---: |
| Điểm công ty | 29,46 | 29,46 |
| Relevance TP / FP / FN / unresolved | 8 / 0 / 37 / 24 | 8 / 0 / 37 / 24 |
| Priority TP / FP / FN / unresolved | 8 / 0 / 15 / 33 | 8 / 0 / 15 / 33 |
| Ca thật dương tính dùng contract truy cập mới | 0 | 0 |

Một access binding hiện có đã khai báo cạnh cụ thể;51 fact/binding checks đều held.
Không gọi đó là51 lỗi trích xuất: tập hiện tại không cung cấp ca phù hợp với contract.
Không tăng điểm bằng sửa nhãn hoặc biến tin giao hàng thành tin truy cập. Mọi nhãn,
profile, trọng số và dữ kiện reader giữ nguyên. Có24 source packets,4 nonempty,
8 mục thẻ công ty chuẩn bị; **0 model calls mới,0 tin sinh mới,0 push**.

34 tests synthetic mới, bộ tập trung275 tests trước chỉnh writer/narrative cuối,
123 tests liên quan đạt sau chỉnh cuối; Ruff/mypy197 đạt. Tests phủ đổi tên công ty,
chủ động/bị động, thiếu/sai chủ thể, công ty khác, tài sản khác, phủ định, tương lai,
sửa/rút nguồn, hết hạn, graph revoked, trích dẫn và catalog đổi phiên bản.
Kiểm optional narrative ban đầu thiếu structural membership trong fixture; bổ sung
cạnh synthetic đúng mô hình, không nới graph validation. Rà soát cũng bổ sung đủ
event envelope để consumer narrative không nhận record thiếu event_type/phase.
CI [46259644716](https://github.com/linhpmvpub/Narrative/actions/runs/46259644716) đạt trên runtime `4f7671fec5f8666c36da4e0e99872e2a7df111bc`: 2340 tests SQLite + 2340 tests PostgreSQL; Ruff, mypy197, JS, migrations/seed/replay/downgrade, hai dependency audits và 8 syntax + 8 actor smoke đều đạt. Mỗi backend có một warning Starlette đã tồn tại.

Cả ba lượt replay access/final/accepted được lưu, cùng kết quả. Current pointer dùng
accepted-company/accepted-legacy trên mã cuối; quality gate current. Không có triển khai
cloud, server mới, model provider mới hoặc thông báo thật.

## Tự đánh giá và bước tiếp

Hợp đồng mới chặt hơn với chủ thể/sản phẩm và có thể giữ lại những cách diễn đạt mà
matcher cũ nhận rộng. Chưa có bằng chứng nguồn mới để cân bằng chính xác precision/recall.
Không phải cải thiện tốc độ; chưa đo latency. V1 chưa hoàn tất.

1. Lấy các nguồn mới có nội dung đầy đủ cho hạn chế truy cập, giao hàng và cấp phép;
   tách kiểm tra đọc nguồn, quyết định graph và mức ưu tiên. Chưa gán nhãn mù cho dữ liệu
   đã dùng phát triển; cần khóa dự đoán trước nhãn trên tập mới.
2. Triển khai contract giao hàng/cấp phép với đúng bên, sản phẩm, thị trường và trạng thái;
   mở rộng tham chiếu chủ thể–tài sản có bằng chứng. Không coi mọi permit là compute access.
3. Kiểm writer về số/kỳ fiscal/cách diễn đạt, rồi khóa100 cụm mới trước nhãn độc lập,
   tích hợp draft-feed/correction và nghiệm thu. Giữ company-first, không vá ticker.

Dữ liệu chi tiết: `source-cache/normalized-access-2026-11-29`, cục bộ/ignored.
SEND_NOTIFICATIONS=false, ALLOW_SYNTHETIC_LIVE=false, main LLM_MODE=none.
[Contract](../docs/normalized-access.md) · [Aggregate](normalized-access-2026-11-29.json).
