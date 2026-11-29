# Phân đoạn bài, nhiều bên tham gia và trạng thái sự kiện — 2026-11-29

Benchmark nhánh thử giữ **30,99/100**; production **10,64**, legacy **25,18**.
Không đổi quyết định trên cùng nguồn/nhãn/profiles/mốc thời gian. Đây là replay
facts cũ trên engine mới, không phải điểm đánh giá reader mới. Tham chiếu AI đã lộ;
chưa có nhãn mới, chưa phải human gold hay đánh giá 100 cụm.

## Đã triển khai

- ARTICLE_STRUCTURE_V1 giữ đoạn, câu, nguồn và vị trí; bảo vệ viết tắt, số thập phân,
  URL, dấu đóng trích dẫn và danh sách dấu chấm phẩy. Tách BODY/HEADING/CONTEXT;
  toàn bộ văn bản còn trong source plan, chỉ BODY vào model.
- SOURCE_EVENT_FACTS_V3 lưu từng bên và vai trò nguồn. Chủ thể phối hợp dùng cùng
  assertion_id nhưng có fact projection riêng. Người nhận/khách hàng/nhà cung cấp
  do reader đề xuất không tự trở thành chủ thể hoặc quan hệ mới trong database.
- Lưu phase model và phase sau kiểm tra cùng dấu hiệu nguyên văn. Không biến kế
  hoạch thành thực hiện; REPORTED vẫn chỉ là nguồn khẳng định, không phải chứng
  minh hoàn thành dự án hoặc lợi nhuận. Engine giữ kiểm tra identity/path/time;
  writer nhận vai trò/phase và phải giữ nguyên quyết định/trích dẫn.
- Không sửa ticker, hồ sơ, nhãn, trọng số hay cơ chế freshness. Legacy facts giữ
  contract cũ. Main LLM_MODE=none; nhánh thử cục bộ chưa đưa vào feed production.

## Reader trên nguồn thật

Chạy **15 lượt Qwen3:4b cục bộ trên 4 bài đã lưu**, không tải mô hình hoặc dùng cloud.
Đây là tập phát triển đã xem ở task trước, không phải holdout mới. 15 packet chứa
80 đoạn BODY; 54 đoạn CONTEXT và 8 đoạn HEADING được giữ trong bản nguồn nhưng không
đưa vào model. Đã kiểm tra toàn bộ ký tự không phải khoảng trắng vẫn nằm trong
source blocks, BODY không bị thiếu/lặp giữa packets và trích dẫn về đúng bản gốc.

- **66 assertions**, **69 actor projections** được chấp nhận về cấu
  trúc/literal; **32 proposals bị từ chối**. Đây không phải số sự kiện đúng đã
  được thẩm định. Nhiều projections cùng assertion không phải bằng chứng độc lập.
- Trạng thái packet: **10 partial, 4 hoàn tất, 1 bị giữ**. **1/4 bài** có toàn bộ packet BODY
  hoàn tất không rejection. Bài partial/held nhận unavailable ở mức tổng hợp,
  không nhận nhãn “không liên quan”. Complete không chứng minh đủ mọi dữ kiện.
- Có **3 assertions nhiều chủ thể** và **10 assertions được hạ độ chắc chắn**
  bằng cue nguyên văn. Kết quả chưa có nhãn độc lập để đo đúng/sai ngữ nghĩa.
- Tổng thời gian model **18.4 phút**, trung vị **75.0 giây/packet**,
  lớn nhất **172.7 giây** trên máy này; chưa đạt feed thời gian thực.

Không so tỷ lệ/count với 32 lượt gọi của task trước như một mức tăng accuracy: schema,
prompt, cách chia và phạm vi input đã đổi. Cả 4 nguồn đều cũ so với giới hạn tuổi tin issuer 30 ngày;
không nới gate hoặc dùng thời điểm biết sau làm backtest. Không gọi writer, không sinh tin văn xuôi hoặc gửi thông báo. Giữ raw responses, assertions lỗi và các trạng thái trước khi tổng hợp.

## Củng cố contract trên cùng raw outputs

Sau khi kết thúc 15 lượt gọi và khóa receipt của V1, bổ sung contract V2 yêu cầu actor
và action có spans rời nhau. Đây là invariant chung về vai trò, không phải bộ lọc
tên công ty. V1 vẫn xác minh được theo cách cũ; không sửa raw outputs, không gọi
lại model hoặc thay nhãn. Replay cuối V3 giữ **61 assertions /
64 projections**, từ chối thêm **5 proposals** chồng lấn vai trò.
Trạng thái **11 partial, 3 hoàn tất, 1 bị giữ**; 1/4 bài qua toàn bộ BODY không rejection.
Giữ 3 assertions nhiều chủ thể và 7 phase downgrades; một assertion bị chặn do vai trò chồng lấn và hai trường hợp ngày tháng được sửa như dưới đây.
**0 packet có quyết định công ty thay đổi** trong các packets có thể so sánh.
Rà soát V2 phát hiện hai false cues: tháng `May` trong ngày được hiểu thành động
từ `may`. V3 loại tháng theo sau bởi ngày/năm dạng số khỏi modal cue, giữ nguyên
`may/might/could` thực sự. Hai mệnh đề được trả từ SPECULATION về đúng PLAN do model
đã đề xuất; không nâng thành sự kiện đã thực hiện. Giữ V1/V2 và các CI/replays cũ.
Đây là sửa lỗi cấu trúc đã quan sát, chưa phải đo độ chính xác ngữ nghĩa. Vẫn còn
chủ thể chung, lời phát biểu và các trạng thái chưa phân biệt được đầy đủ.

## Kiểm chứng

**217 tests liên quan đạt**, gồm 61 tests mới; Ruff và mypy trên 201 files đạt. CI [46281394029](https://github.com/linhpmvpub/Narrative/actions/runs/46281394029) thành công trên runtime `a8885125c440c8a4b7c9033cf75963b701f3b7cd`: **2463 tests SQLite + 2463 tests PostgreSQL**, Ruff, mypy201, JavaScript syntax, migrations/seed/replay/downgrade, hai dependency audits, 8syntax+8actor smoke.
Một cảnh báo Starlette/httpx đã tồn tại mỗi backend; không che failed attempts.
Dual benchmark và shadow replay khớp runtime; quality gate current. Chi tiết nguồn,
labels, graph và model outputs chỉ nằm trong source-cache ignored, không lên GitHub.

## Rà soát hạn chế và bước tiếp theo

Các ranh giới tài liệu hiện là heuristic tiếng Anh: đoạn ngắn không dấu câu có
thể bị coi là heading; sau About có thể còn nội dung đáng đọc. Context giữ nguyên
nhưng chưa được liên kết đầy đủ với điều kiện từng sự kiện. Reader vẫn có thể gán
sai loại chủ thể, trích lời phát biểu thành hoạt động, bỏ sót hoặc chọn spans sai;
literal validation không chứng minh vai trò đúng. Bounded phase guard chưa bao phủ
mọi điều kiện/thời gian. Writer fidelity chưa được kiểm chứng bằng prose thực tế.

Ưu tiên kế tiếp: **phân biệt tổ chức–cơ sở–người phát biểu và hành động được trích
dẫn**, rồi source-bound reference/qualification theo cùng sự kiện; dùng contract
chung và database có nguồn, không vá từng bài. Hoàn thiện product/group attribution,
mở rộng nguồn chưa dùng theo nhóm và khóa dự đoán trước nhãn độc lập. Sau đó mới
đánh giá 100 cụm, feed nháp/correction, latency và nghiệm thu người dùng. V1 chưa xong.

[Contract](../docs/structured-event-reader.md), [aggregate](structured-events-2026-11-29.json).
