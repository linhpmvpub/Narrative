# Reader bài đầy đủ và database có nguồn — 2026-11-29

Điểm nhánh thử tại mốc khóa cũ giữ **33,82/100**. Tại mốc kiểm tra mới, cả hồ sơ cũ
và hồ sơ cập nhật cùng đạt **30,99**: một tin kết quả đã vượt giới hạn freshness30ngày.
Không có thay đổi quyết định do cập nhật database; không nới tuổi tin để giữ điểm.
Production **10,64**, legacy **25,18** không đổi. Đây vẫn là tham chiếu AI đã lộ nhãn.

## Kết quả reader trên nguồn đầy đủ

Đã chạy thật **32 lượt Qwen3:4b cục bộ**, trên toàn bộ bốn bài của pilot đã kiểm tra
trùng sự kiện ở lượt trước. Không tải mô hình mới, không dùng cloud. Bài dài vượt
giới hạn128passages của reader; bổ sung module chia cửa sổ liên tiếp có hash, vị trí
và kiểm tra ánh xạ trích dẫn về bản gốc. Giữ cả phần điều kiện, disclaimer và nội dung
bị loại khỏi matcher cũ. Không sửa prompt hay output model theo từng bài.

- **114 assertions khớp nguồn**, **50 bị từ chối**. Đây là kiểm tra
  chuỗi/vị trí, không phải số dữ kiện đã xác minh đúng ngữ nghĩa.
- **26/32 cửa sổ hoàn tất**, **6 bị giữ**; 1/4 bài có mọi cửa sổ hoàn tất.
  Có output partial; giữ toàn bộ assertion lỗi. Bài chưa hoàn chỉnh nhận trạng thái
  unavailable ở mức tổng hợp, không bị biến thành nhãn “không liên quan”.
- Tổng thời gian các model calls khoảng **23.8 phút**; trung vị
  **51.5 giây/cửa sổ** trên máy hiện tại. Đây chưa phải latency phù hợp
  cho một feed thời gian thực; chưa đo tải nhiều người dùng.
- Rà soát bốn ví dụ lỗi ngữ nghĩa: tiêu đề được chọn làm hành động; cụm động từ
  được chọn làm chủ thể; kế hoạch bị ghi là REPORTED; danh sách cảnh báo tương lai
  bị biến thành sự kiện. Đây là chẩn đoán của agent triển khai, không phải nhãn độc lập.

Chưa có nhãn độc lập nên **không có điểm accuracy mới**. Bốn nguồn lịch sử đều quá
tuổi tin issuer30ngày ở mốc capture hiện tại; không nới gate để tạo thẻ. Đã replay
cached facts với hồ sơ cũ/mới ở cùng mốc, không đổi quyết định. Đây không phải backtest
point-in-time. Không có writer call, thẻ prose được sinh hay push thật. Pilot nay là
dữ liệu phát triển đã được xem; không gọi lại là holdout chưa dùng.

## Database và bản đồ

Đã tạo phiên bản mới cho **5 hồ sơ**, bổ sung **4 tên issuer, 13 node sản phẩm và
13 cạnh SELLS** từ SEC/trang sản phẩm chính thức đã lưu, với quote chính xác và hash
nguồn. Thêm riêng một node công ty con, một cạnh OWNS và hai tên tham chiếu cho công
ty con. Nguồn phân biệt Dell Inc. với Dell Technologies Inc.; không gộp chúng thành
cùng pháp nhân hoặc thêm tên con vào issuer của công ty mẹ để sửa một ca benchmark.

| Hồ sơ | Phạm vi sản phẩm bổ sung |
| --- | --- |
| AMD | EPYC, Instinct, Ryzen mobile |
| DELL | PowerEdge servers |
| MU | DRAM, NAND, NOR |
| NVDA | Blackwell systems, Hopper Data Center |
| SNDK | SSD, embedded flash, removable cards, USB drives |

Không thêm thị phần, doanh thu, trọng số hay tác động tài chính suy đoán. Mốc khả dụng/
biết thông tin theo thời điểm review mới; giữ nguyên registry trước. Không dùng chính
bài pilot làm bằng chứng sửa graph. Bốn probes synthetic xác nhận tên mới ghép được;
đó không phải bốn ca nhận đúng trên tin thị trường. Các node sản phẩm chuẩn bị phạm vi
cho attribution dùng chung, chưa tự mở mọi contract matcher.

Đã dựng và kiểm tra atlas cục bộ: **6 hồ sơ/5 công ty, 100 nodes, 122 relationships**,
gồm hồ sơ NVIDIA lịch sử tách riêng. Raw hồ sơ, nguồn, SQLite, HTML bản đồ và outputs
đều trong thư mục ignored; chỉ code/tests synthetic và aggregate lên GitHub.
Đây là snapshot từ registry hồ sơ mới để rà soát; các bộ enrichment tài chính/đầu vào
riêng và server feed đang chạy không bị thay thế hoặc tự chuyển sang snapshot này.

## Kiểm chứng và hướng tiếp theo

**228 tests liên quan đạt**; Ruff/mypy199 đạt. CI [46275878775](https://github.com/linhpmvpub/Narrative/actions/runs/46275878775) đạt trên runtime `d85d73c0613f9283b5bfb01d81bea2a7428975ee`: **2402 tests SQLite + 2402 tests PostgreSQL**, Ruff, mypy199, JS, migrations/seed/replay/downgrade, hai dependency audits, 8syntax+8actor smoke; một warning Starlette cũ mỗi backend.
Chạy benchmark sau module windows và sau cập nhật hồ sơ, có clock control; gate current.
Kiểm toàn bộ quote, profile version, tên công ty con, thời gian khả dụng, atlas, parent
citations và quyết định thay đổi. Giữ failed attempts và các bản raw, không sửa nhãn.

Ưu tiên tiếp theo là **cấu trúc nguồn trước khi mở rộng grammar**: phân biệt nội dung
chính, tiêu đề, trích dẫn và phần cảnh báo; bảo toàn điều kiện; biểu diễn nhiều bên
tham gia và trạng thái kế hoạch/thực hiện. Đo reader riêng với engine, cải thiện
attribution sản phẩm và quan hệ mẹ–con bằng contract chung. Sau đó mới mở rộng nguồn
đa dạng, khóa dự đoán và gán nhãn độc lập; chưa đủ điều kiện khóa100cụm hay nghiệm thu v1.

Database đã có thêm bằng chứng nhưng chưa chứng minh tăng recall. Literal validation
không đủ bảo đảm ngữ nghĩa, pipeline reader còn chậm/partial, các ca nguồn cũ không
kiểm tra được khả năng ưu tiên tin mới. Writer fidelity, draft-feed/correction và
nghiệm thu người dùng vẫn còn. Main LLM_MODE=none, cả hai notification flags=false.

[Contract](../docs/fullbody-reader-and-profile-evidence.md), [aggregate](fullbody-reader-2026-11-29.json).
