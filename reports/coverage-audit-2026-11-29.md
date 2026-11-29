# Chẩn đoán coverage và bổ sung nguồn đầy đủ — 2026-11-29

Điểm nhánh thử **29,46/100**, production **10,64**, legacy **25,18** đều giữ nguyên.
Đây là lượt chẩn đoán và chuẩn bị dữ liệu, không phải một lần cải thiện matcher.
Đã làm đủ sổ kiểm tra **37 đơn vị công ty bị bỏ sót, thuộc 11 cụm tin**. Không đổi
runtime, hồ sơ, nhãn hoặc trọng số; không có bản tin được sinh hay gửi thật.

## Phân loại và hàm ý triển khai

| Điểm chặn ưu tiên | Đơn vị | Cụm | Hướng xử lý chung |
| --- | ---: | ---: | --- |
| Tin bối cảnh chưa được bao phủ | 14 | 4 | Tách relevance khỏi push; giữ policy/background/opinion/funding-risk là context khi có phạm vi công ty |
| Contract loại sự kiện/vai trò chưa đủ | 14 | 4 | Chuẩn hóa product/organization, availability/shipment, results/backlog và peer-results |
| Phạm vi hồ sơ/typed contract thiếu | 4 | 2 | Review scope dùng chung theo bằng chứng; không thêm ngoại lệ ticker |
| Nguồn/nhận diện doanh nghiệp thiếu ngữ cảnh | 5 | 1 | Dùng body đầy đủ và danh tính có nguồn; đo extraction và graph riêng |

Sổ riêng tư lưu ID ca, nguồn/revision, facts, dấu vết từ chối, binding/quan hệ hồ sơ,
rationale tham chiếu và phép kiểm tra tiếp theo. Có thể có nhiều blocker cùng lúc;
các nhóm trên là thứ tự điều tra, **không phải 37 nguyên nhân nhân quả đã chứng minh**.
Chưa chạy phép sửa phản thực để khẳng định sửa một lớp sẽ khôi phục toàn bộ nhóm.
Các FN vẫn giữ trong benchmark; không đổi nhãn để phù hợp quy tắc hiện hành.

Ba phát hiện có ý nghĩa cho kiến trúc:

- Một ca production nhận được nhưng shadow bỏ sót: cần giữ context regression khi
  chuyển sang typed events. Không chỉ nhìn tổng điểm cao hơn của nhánh thử.
- Có ca đối thủ đã có cạnh cạnh tranh trong database nhưng engine vẫn không nhận
  kết quả kinh doanh của đối thủ; thêm quan hệ trùng không giải quyết được điểm chặn.
- Có cụm đã nhận đúng dự án cho ba công ty nhưng thiếu hai công ty vì scope hồ sơ;
  không thể quy toàn bộ bỏ sót vào LLM reader. Reader cũng có thiếu assertion backlog
  và chỉ tiêu; các contributor này được ghi riêng, không cộng thành số ca độc lập.

## Tập nguồn mới

Đã thử **18 ứng viên**, lưu được **9 tài liệu đầy đủ**; **9 nguồn HTTP403** được giữ
trong nhật ký lỗi. Qua rà soát loại **5 nguồn đã dùng/có quan hệ sự kiện với kho cũ**,
còn **4 nguồn / 4 cụm / 20 đơn vị công ty**, tổng **3.878 từ body**. Bốn nhóm:
mở cơ sở sản xuất, thỏa thuận đầu tư/hợp tác, lịch công bố định kỳ và đổi thương hiệu
sản phẩm tiêu dùng. Giữ đầy đủ phần điều kiện/cảnh báo tương ứng; lưu HTML gốc,
visible text, vị trí body, ngày công bố với độ chính xác gốc và thời điểm tải thực tế.

Kiểm tra 13.878 JSON, 1.225 URL và 7.158 bản ghi tiêu đề/nội dung; thêm tìm anchor
trong raw HTML/text, rà 106 đường dẫn khớp tương ứng 30 file raw khác nhau. Bước raw
phát hiện một giao dịch đã có trong SEC cũ dù URL/tiêu đề mới. Freeze ban đầu 5 nguồn
được giữ nguyên nhưng đánh dấu superseded trước nhãn; bản cuối chỉ 4 nguồn.
Đây là “không tìm thấy cùng sự kiện trong phạm vi kho đã rà”, không phải bảo đảm
mọi mô hình/agent chưa từng thấy sự kiện. JSON index không giữ mọi biến thể body;
anchor scan bổ sung cũng có thể bỏ sót cách diễn đạt khác.

Đã khóa baseline **production full-body** cho20đơn vị trước nhãn. Không chạy thêm
LLM; chưa có output normalized reader hoặc nhãn độc lập trên tập mới, **không có
điểm chất lượng mới**. Đây là pilot nguồn, chưa phải freeze100cụm. Dùng hồ sơ hiện tại
với bài lịch sử; không gọi là backtest point-in-time. Ngày chỉ có date dùng timestamp
chỉ mục có nhãn, không giả làm giờ công bố thực tế; availability theo thời điểm capture.

## Kiểm chứng và tự đánh giá

- **155 tests đạt**, một cảnh báo Starlette/httpx đã tồn tại. Kiểm tra article capture,
  body review, company/quality benchmark, facts và normalized mechanisms/access.
- Chạy lại hai fixed production benchmarks và shadow replay cùng24nguồn/120đơn vị/
  51facts: không đổi quyết định. Shadow relevance8TP/0FP/37FN/24unresolved;
  priority8TP/0FP/15FN/33unresolved. Quality gate current, pointer trỏ audit runs.
- Runtime fingerprint khớp bản trước. CI2340SQLite+2340PostgreSQL là bằng chứng đã
  kiểm chứng của runtime trước, **không phải CI toàn bộ chạy mới trong lượt này**.
- Rà soát phát hiện sai tên trường trong ledger nháp và kiểu thời gian trong script
  collector; bản cuối đã sửa và xác minh. Giữ failed attempts, bản nháp và lý do
  supersede trong kho riêng tư; chỉ dùng ledger-v2/manifest-v2/freeze-v2 để tiếp tục.

Điểm yếu chính chưa được giải quyết: recall thấp; pilot quá nhỏ và thiên về thông cáo
doanh nghiệp; thiếu nguồn mới DELL/MU, tin bất lợi/chính sách/bối cảnh vì lỗi truy cập.
Không suy từ0FP trên tập nhỏ thành độ chính xác thị trường. Không có nhãn người dùng,
chưa kiểm chứng writer semantic, tốc độ/chi phí hay chất lượng push thực tế.

## Bước tiếp theo

1. Tách nhận diện company context và priority candidate; kiểm tra ca production bị mất.
2. Contract ngữ nghĩa dùng chung cho results/backlog và product availability/shipment;
   đo phần thiếu source, reader, profile và engine riêng, không vá theo ticker.
3. Bổ sung nguồn truy cập được cho nhóm còn thiếu, kiểm novelty cả raw SEC/profile;
   chạy reader source-only trên full body, khóa dự đoán từng track trước nhãn độc lập.
4. Khi pipeline ổn định mới mở rộng và khóa100cụm; tiếp theo writer/draft-feed/correction.

Đã cập nhật [quy trình](../docs/coverage-diagnosis-and-source-pilot.md), direction,
workflow, principles/lessons, tasks, quality review và checkpoint. Mọi dữ liệu chi
tiết vẫn local/ignored; mainLLM_MODE=none, SEND_NOTIFICATIONS=false,
ALLOW_SYNTHETIC_LIVE=false. Không có quyết định người dùng đang chờ.
