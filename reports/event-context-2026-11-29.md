# Ngữ cảnh cùng sự kiện và ưu tiên tin — 2026-11-29

Nhánh thử **24,85 → 29,46/100** trên cùng 24 nguồn RSS, 120 đơn vị công ty và 51 dữ kiện
reader đã khóa. Production giữ **10,64**, legacy giữ **25,18**. Đây là điểm phát triển
trên reference AI đã lộ, không phải phần trăm hoàn thành sản phẩm hay đánh giá mù mới.

## Thay đổi cấu trúc

Thêm lớp liên kết dữ kiện nguồn trước khi engine đánh giá ưu tiên. Hai dữ kiện phải
cùng nguồn/phiên bản, cùng đoạn, cùng vị trí chủ thể và hai mệnh đề nối trực tiếp.
Dữ kiện đầu xác định ý định trong thị trường được graph/profile cho phép; dữ kiện
bổ sung nêu thông số vật lý của dự án ngay trong nguồn. Liên kết lưu mã của cả hai
dữ kiện, vị trí trích dẫn và phiên bản policy. Không tạo dữ kiện mới hoặc cạnh graph mới.

Policy đầu áp dụng cho ý định dự án data center; dùng cấu trúc actor/action/asset và
nhóm đơn vị vật lý, không tên công ty/ticker/headline. Không có ngưỡng riêng cho số liệu
trong tập thật. Đây vẫn là phạm vi hẹp, cần mở rộng bằng các loại sự kiện và bằng chứng mới.

Liên kết chỉ nâng độ đáng quan tâm của tin **đã liên quan**. Giữ EXPLORATORY_INTENT;
vốn cam kết, công suất đã vận hành, tác động tài chính và thời hạn vẫn UNKNOWN. Cùng
chủ thể trong cấu trúc này chỉ đủ liên kết ngữ cảnh có điều kiện, không chứng minh hai
mệnh đề chắc chắn nói về một dự án duy nhất hay có đơn hàng cho công ty chịu ảnh hưởng.

Writer nhận cả hai mã dữ kiện và bắt buộc trích dẫn dữ kiện bổ sung. Finalization kiểm
lại nguồn, phiên bản, policy và graph hiện hành; thiếu trích dẫn hoặc dữ liệu thay đổi
sẽ bị chặn. Không gọi writer mới và không coi packet chuẩn bị sẵn là tin đã nghiệm thu.

## Kết quả và kiểm chứng

| Chỉ tiêu nhánh thử | Trước | Sau |
| --- | ---: | ---: |
| Điểm công ty | 24,85 | 29,46 |
| Relevance TP / FP / FN / unresolved | 8 / 0 / 37 / 24 | 8 / 0 / 37 / 24 |
| Priority TP / FP / FN / unresolved | 5 / 0 / 18 / 33 | 8 / 0 / 15 / 33 |

Rà soát toàn bộ 3 thay đổi: cùng **một cụm tin**, một cặp dữ kiện nguồn dùng qua 4 đường
graph cho 3 công ty. Không thay đổi công ty được chọn, nguồn, nhãn, database hay trọng số.
Không phát sinh FP trên tập hiện tại; đây không phải bằng chứng sẽ không ghép sai trên nguồn mới.
Chuẩn bị 24 source packets, 4 packet có nội dung, tổng 8 mục thẻ công ty. **0 model calls
mới, 0 tin sinh mới, 0 push**. Không đo cải thiện tốc độ/độ trễ trong lượt này.

30 tests synthetic mới: đổi tên chủ thể/đơn vị/thông số; phân biệt chủ thể khác, cùng
tên ở vị trí khác, câu/đoạn khác, loại tài sản khác, phủ định và ngữ cảnh mơ hồ; kiểm
trích dẫn, sửa/rút nguồn và thay đổi graph/policy. Bộ tập trung **242 tests đạt**,
Ruff/mypy196 đạt; hai benchmark production giữ nguyên và quality gate current.
Một fixture ban đầu đặt sai passage sau dấu chấm phẩy; đã sửa fixture theo bộ phân
đoạn thực tế, không nới runtime. CI [46257675224](https://github.com/linhpmvpub/Narrative/actions/runs/46257675224) đạt trên runtime `809177ad99885c249f720f17f365c190b3d44c83`: 2306 tests SQLite + 2306 tests PostgreSQL; Ruff, mypy196, JS, migrations/seed/replay/downgrade, hai dependency audits, 8 syntax + 8 actor smoke đều đạt. Mỗi backend còn một warning Starlette đã tồn tại.

## Tự đánh giá và hướng tiếp theo

Ưu tiên tin cải thiện nhưng coverage không tăng: vẫn bỏ sót 37 đơn vị liên quan,
15 đơn vị ưu tiên; 24/33 đơn vị tương ứng chưa có nhãn đồng thuận. Điểm tăng tập trung
ở một cụm đã dùng phát triển. Cần nguồn mới trước khi kết luận khả năng tổng quát hóa.
Chẩn đoán theo dữ kiện còn 15/51 assertion thiếu actor; chưa quy số này thành số ca
bỏ sót công ty hoặc kết luận actor bị trích sai. Một số assertion không thuộc catalog
hoặc không phải hoạt động vận hành cũng có thể bị giữ lại đúng; cần phân biệt với lỗi.

1. Mở rộng tham chiếu chủ thể–tài sản và loại sự kiện còn thiếu qua contract chung;
   ưu tiên giao hàng, quyền tiếp cận/cấp phép với sản phẩm, vai trò và cạnh có nguồn.
   Không nới mọi ý định thành ưu tiên; giữ mơ hồ ở trạng thái chưa đủ bằng chứng.
2. Kiểm chất lượng writer về số, kỳ fiscal và cách diễn đạt tiếng Việt; liên kết dữ kiện
   đúng không tự chứng minh bản tóm tắt đúng. Không để writer tự xác nhận tác động.
3. Khi đóng các thiếu hụt cấu trúc, khóa 100 cụm mới với nguồn đầy đủ trước nhãn mù;
   sau đó tích hợp draft-feed/correction và nghiệm thu. Chưa promote vào luồng thật.

Private root `source-cache/event-context-2026-11-29`: linked-experiment/linked,
linked-company/linked-legacy, context-review và receipt. Dữ liệu chi tiết local/ignored;
SEND_NOTIFICATIONS=false, ALLOW_SYNTHETIC_LIVE=false, main LLM_MODE=none.
[Contract](../docs/source-event-context.md) · [Aggregate](event-context-2026-11-29.json).
