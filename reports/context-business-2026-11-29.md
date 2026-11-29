# Tách tin liên quan khỏi ưu tiên push — 2026-11-29

Nhánh thử đạt **33,82/100**, tăng **4,36 điểm** từ 29,46 trên cùng tham chiếu AI đã
lộ nhãn. Production giữ **10,64**, chuỗi legacy giữ **25,18**, không đổi quyết định.
Đây là cải thiện có phạm vi hẹp, chưa phải bằng chứng sẵn sàng phát hành hay điểm
đánh giá mù mới. Không đổi hồ sơ, nhãn, trọng số hoặc thêm ngoại lệ theo ticker.

## Đã triển khai

- Tách `relevant`, `push_candidate` và `delivery_authorized` trong company assessment,
  normalized decisions và writer packet. Mọi quyền gửi thật vẫn tắt.
- Tin công bố chiến lược/chính sách/báo cáo thị trường có thể liên quan đến công ty
  qua phạm vi graph đã kiểm duyệt, nhưng không được coi là dự án hay đơn hàng mới.
- Catalog dùng chung cho kết quả kinh doanh, backlog/bookings, thay đổi trạng thái
  giao hàng và giao sản phẩm phần cứng. Kiểm vai trò chủ thể–hành động–đối tượng bằng
  vị trí trong nguồn, tên doanh nghiệp đã kiểm duyệt và thời gian hiệu lực.
- Lịch công bố kết quả, câu phủ định, suy đoán và bối cảnh không được tự nâng ưu tiên.
  Backlog không đồng nghĩa doanh thu; shipment không đồng nghĩa nhu cầu cuối cùng.
  Tỷ lệ, kỳ so sánh, tác động tài chính và thời hạn thiếu bằng chứng vẫn UNKNOWN.
- Writer nhận loại sự kiện, vai trò và điều kiện của engine; trích dẫn tiếp tục
  dựng từ fact ID và revalidate theo nguồn/decision hiện tại.

[Contract triển khai](../docs/normalized-business-events.md). Đây là mở rộng nhánh
normalized thử nghiệm; chưa chuyển feed production sang LLM hay bật thông báo.

## Kết quả benchmark

| Chỉ tiêu nhánh thử | Trước | Sau |
| --- | ---: | ---: |
| Điểm hiệu quả cấp công ty | 29,46 | 33,82 |
| Đơn vị liên quan nhận đúng | 8 | 11 |
| Ghép sai trong phần có nhãn | 0 | 0 |
| Đơn vị liên quan bị bỏ sót | 37 | 34 |
| Chưa thống nhất nhãn relevance | 24 | 24 |
| Ưu tiên nhận đúng / bỏ sót | 8 / 15 | 8 / 15 |
| Chưa thống nhất nhãn priority | 33 | 33 |

Cùng **24 nguồn, 120 đơn vị công ty, 51 dữ kiện reader đã lưu**. Ba thay đổi đều
thuộc một cụm tin bối cảnh, tạo bốn route graph; đã kiểm tra toàn bộ nguồn, fact,
profile và decision thay đổi. Khôi phục cả một trường hợp production nhận nhưng
shadow trước đây bỏ sót. Ba trường hợp mới đều không có ưu tiên push. Có 5 packet
không rỗng với tổng 11 thẻ công ty chuẩn bị cho writer; chưa sinh/gửi bản tin mới.

Hai sự kiện thật đã được nhận trước đó nay có contract results/shipment rõ hơn,
nhưng không tạo thêm TP. Backlog chưa có tăng coverage đo được. Không dùng số tests
synthetic để thay thế bằng chứng này. Tham chiếu có trần 77 do nhãn chưa thống nhất;
0 FP trên mẫu nhỏ không phải khẳng định không ghép sai trên thị trường.

Độ phủ còn không đồng đều; các số dưới đây là đơn vị tin–công ty trong phần có nhãn:

| Công ty | Liên quan nhận đúng / bỏ sót | Ưu tiên nhận đúng / bỏ sót |
| --- | ---: | ---: |
| AMD | 0 / 9 | 0 / 5 |
| DELL | 3 / 6 | 2 / 4 |
| MU | 3 / 6 | 2 / 2 |
| NVDA | 4 / 5 | 3 / 1 |
| SNDK | 1 / 8 | 1 / 3 |

Giữ nguyên các ca thiếu và nhãn chưa thống nhất. Không suy rằng nhóm có ít ca nhận
đúng sẽ được cải thiện chỉ bằng cách nới ngưỡng ưu tiên.

## Kiểm chứng

**268 tests liên quan đạt**, một cảnh báo Starlette/httpx đã tồn tại; Ruff và mypy
198 file đạt. Chạy lại cả hai benchmark production cố định và replay nhánh thử;
quality gate current. CI [46273460661](https://github.com/linhpmvpub/Narrative/actions/runs/46273460661) đạt trên runtime `30c808507aa2f3fb3fde1cd553a27f9e433c9403`: **2385 tests SQLite + 2385 tests PostgreSQL**, Ruff, mypy198, JS, migrations/seed/replay/downgrade, hai dependency audits, 8syntax+8actor smoke. Mỗi backend có một warning Starlette đã tồn tại.

Giữ lịch sử lần chạy sai tên file test và lỗi hardlink do sandbox Windows; chạy lại
với quyền phù hợp mới tính là đạt. Hai giả định fixture thời gian được sửa cho đúng
contract profile/freshness, không nới guard. Một script rà soát ban đầu đọc nhầm tên
trường assessment, đã sửa trước khi xác minh cuối. Không đổi raw source hay nhãn.

## Hạn chế và bước tiếp theo

1. **Recall vẫn thấp:** còn 34 bỏ sót và 15 bỏ sót ưu tiên. Lợi ích lần này tập trung
   một cụm; cần nguồn đầy đủ chưa dùng thuộc nhiều nhóm trước khi mở rộng grammar.
2. **Nhận diện và phạm vi dữ liệu:** tên ngắn trong tin chưa chắc nằm trong danh sách
   tên đã kiểm duyệt. Bổ sung alias có nguồn vào database; không dùng ngoại lệ code.
3. **Contract còn thiếu:** sản phẩm làm chủ thể, quan hệ sở hữu sản phẩm, kết quả đối
   thủ, availability, giấy phép và một số mệnh đề backlog chưa được bao phủ. Forward
   results đang giữ thận trọng, có thể bỏ sót guidance hữu ích; cần phân biệt với lịch
   công bố trên nguồn đầy đủ. Chưa định lượng tác động lợi nhuận hoặc xác nhận địa lý.
4. **Đánh giá mới chưa sẵn sàng:** pilot 4 nguồn đầy đủ còn thiếu output reader và
   nhãn độc lập; không coi là freeze 100 cụm. Bổ sung nhóm chính sách/tài trợ/tin bất
   lợi và doanh nghiệp còn thiếu, kiểm trùng cả raw SEC, rồi khóa từng track trước nhãn.
5. **Đường tới sản phẩm:** kiểm độ trung thực của writer, feed nháp cục bộ, correction,
   tốc độ/chi phí và nghiệm thu người dùng vẫn còn. V1 chưa hoàn tất.

Dữ liệu chi tiết nằm trong `source-cache/context-business-2026-11-29` được ignore.
Chỉ code, tests synthetic và báo cáo tổng hợp lên GitHub. `SEND_NOTIFICATIONS=false`,
`ALLOW_SYNTHETIC_LIVE=false`, `LLM_MODE=none`; không có model call mới hoặc cloud deploy.
