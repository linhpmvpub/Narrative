# Reader: tốc độ và giữ dữ kiện — 2026-11-30

Benchmark cấp công ty giữ **10,64/100**; cached normalized shadow **30,99/100**;
legacy **25,18/100**. Không thay đổi quyết định trên ba replay cố định. Những điểm
này không chấm reader mới; kết quả nguồn thật được đo riêng bên dưới.

## Kết quả trên cùng bốn bài

45 lượt model mới: hai cấu hình schema gọn và một đối chứng giữ nguyên schema/prompt
cũ. Mỗi cấu hình đọc đúng15packets/80BODYpassages; cùng nguồn, model digest,
seed42/thinking=false, profiles và cutoff2026-11-29T14:54:04.124151+00:00.
Không đổi database, compilerV3, trọng số, nhãn hay giới hạn độ mới của nguồn.

| Cấu hình context / output cap | Tổng phút model calls | Giây/bài trung bình | Output tokens | Dữ kiện đạt kiểm tra* | Đạt thêm / mất so cũ |
|---|---:|---:|---:|---:|---:|
| Schema cũ, 32K / 4096 (lịch sử) | 18.45 | 276.7 | 13,488 | 19/24 | 0/0 |
| Schema gọn, 16K / 2048 | 8.92 | 133.9 | 10,404 | 9/24 | 1/11 |
| Schema gọn, 8K / 2048 | 7.64 | 114.6 | 10,102 | 11/24 | 1/9 |
| Schema/prompt cũ, 16K / 4096 | 12.78 | 191.7 | 12,502 | 14/24 | 0/5 |

*24 probes được khai báo trước output mới bởi agent triển khai: kiểm hành động,
pha và chủ thể ở các đoạn đã chọn. Chưa phải nhãn độc lập/con người, không phải
độ chính xác toàn bài hoặc recall đầy đủ. Lưu mọi probe gain/loss và dẫn chứng cục bộ.

| Cấu hình | Assertions được compiler nhận | Proposals bị loại | Packets hoàn chỉnh/một phần/giữ lại | Bài BODY hoàn chỉnh theo contract |
|---|---:|---:|---:|---:|
| Schema cũ, 32K / 4096 (lịch sử) | 61 | 37 | 3/11/1 | 1/4 |
| Schema gọn, 16K / 2048 | 48 | 57 | 3/8/4 | 0/4 |
| Schema gọn, 8K / 2048 | 52 | 53 | 3/9/3 | 0/4 |
| Schema/prompt cũ, 16K / 4096 | 45 | 34 | 4/7/4 | 1/4 |

“Hoàn chỉnh” chỉ nghĩa không có proposal lỗi/packet bị giữ; model vẫn có thể bỏ sót
sự kiện. Những bài một phần được đánh dấu unavailable, không coi là negative.
Tất cả cấu hình không có length-stop. Bốn bài đều quá cũ cho cửa sổ issuer ở cutoff
đã khóa: không có thẻ chọn để writer viết,0writer calls và0push. Đây không phải
bằng chứng mọi bài không liên quan, cũng không phải thử nghiệm writer chất lượng.

## Quyết định và giới hạn

Chưa có cấu hình mới đạt tiêu chí giữ dữ kiện; giữ nguyên mặc định hiện hành. Hai nhánh compact và đối chứng được lưu để nghiên cứu, không tự động triển khai.

Schema gọn cắt input từ21.353 xuống9.214tokens, output cũng ngắn hơn, nhưng literal
trùng thiếu occurrence, vai trò actor/recipient và các hành động phụ bị mất/sai.
Rà soát20loss rows của hai nhánh gọn:14có proposal hành động bị compiler loại,
6không có hành động đạt yêu cầu; không sửa raw, không tự chọn lần xuất hiện đầu tiên.
Điểm probe đạt thêm ở cả hai nhánh gọn là mô tả thương hiệu cũ, chưa phải sự kiện
kinh doanh mới; một output còn lấy cả mệnh đề làm action. Giữ điểm theo protocol đã
khóa nhưng không coi một regex/phase match là xác nhận toàn bộ assertion đúng.
Còn ví dụ compiler nhận cụm thời gian/địa điểm làm action: literal hợp lệ chưa phải
ngữ nghĩa đúng. Không dùng số assertions được nhận để khẳng định chất lượng tăng.
Tự rà soát thiết kế: prompt gọn còn bỏ danh sách group vốn hiện rõ trong prompt cũ,
để enum chỉ ở decoder. Đây là điểm yếu đã được L042 cảnh báo; cần phục hồi hướng dẫn
ngữ nghĩa trước lượt sau. Chưa tách riêng tác động của việc bỏ hướng dẫn này với
union selection hay thay context, nên không coi đó là nguyên nhân duy nhất đã chứng minh.

Đo trên RTX A2000 Laptop4GB, Ollama0.40.19/Qwen3:4b Q4_K_M: GPU offload
19/37layers ở32K,25/37ở16K,28/37ở8K. Giảm context tăng phần model nằm trên GPU.
Thời gian gồm load/prompt/decode của model calls, không gồm crawler/graph/writer;
không có phân phối độ trễ/p95 hay lặp lại độc lập. So sánh historical32K với compact
thay đồng thời prompt/schema/context/output; không quy toàn bộ lợi ích cho schema.
Đối chứng16K giữ nguyên từng archived request, chỉ đổi context; vẫn khác thời điểm
chạy và offload. Cùng seed không đảm bảo output giống nhau giữa cấu hình đã quan sát.
Không suy ra cần đổi model, mua GPU hay chuyển cloud từ thí nghiệm này.

Đối chứng 16K mất 5 probes đã đạt ở baseline: 4 không có assertion ở đoạn tương
ứng, 1 có proposal bị loại vì tên không xuất hiện trong đoạn. Review đầy đủ được
lưu trong control-loss-review.json; không đổi probe hay sửa output sau khi đọc.

## Thay đổi và kiểm chứng

COMPACT_SOURCE_EVENTS_V1 dùng keys/role/phase gọn và literal selection, chuyển sang
SOURCE_EVENT_FACTS_V3 trước engine. Giữ toàn bộ BODY text, occurrence checks, nguồn
sửa/rút/future, proposal indices, fact IDs/citations và phase guards. Envelope khác
có seal/decision ID khác; tests kiểm semantic decisions tương đương khi facts giống.
request_budget công khai preflight input+output+template, không cắt nguồn âm thầm.
Mặc định LocalAnalyst và mainLLM_MODE=none không đổi.

202focused tests; **2506SQLite +2506PostgreSQL**, Ruff/mypy202files,8JS syntax,
migrations/seed/replay/downgrade,2dependency audits,8syntax+8actor model smoke đều đạt.
[CI46422532144](https://github.com/linhpmvpub/Narrative/actions/runs/46422532144)
kiểm đúng runtime1f6914969b0d5fd4439463f0549d8a6902a1e268. Một warningStarlette cũ
mỗi backend. Test đầu tiên kỳ vọng sai seal giữa haiwireformat đã được sửa thành
so semantic decision, giữ lịch sử failed run. Quality gate cả hai track current.

## Bước tiếp theo

1. Giữ schema gọn ở nhánh thử; phục hồi hướng dẫn ý nghĩa/group rõ ràng và thử biểu
   diễn occurrence thống nhất thay union string/object. Không bù tên hay action từ
   graph, không vá theo ticker; khóa từng biến thể trước output và giữ regression.
2. Kiểm riêng bao phủ hành động theo đoạn, vai trò tổ chức/cơ sở/người phát biểu,
   nguồn tham chiếu và completed/planned trong cùng câu. Chỉ tăng packet size sau khi
   chứng minh không giảm dữ kiện; tránh tăng tốc bằng omission.
3. Lặp phép đo để kiểm ổn định, sau đó nguồn đầy đủ chưa dùng và nhãn độc lập trước
   freeze100clusters. Writer fidelity, localdraft-feed/correction, latency và nghiệm
   thu sản phẩm vẫn chưa hoàn thành. V1 chưa sẵn sàng phát hành.

Tuân thủ direction/workflow/principles/tasks, company-first và authority reader →
database/engine → writer. Source/profiles/rawoutputs/diagnostics chỉ nằm tại
source-cache/reader-speed-2026-11-30; chỉ code/tests/docs/aggregate lênGitHub.
SEND_NOTIFICATIONS=false,ALLOW_SYNTHETIC_LIVE=false; không deploy feed/cloud.
[Contract](../docs/compact-event-reader.md), [aggregate](reader-speed-2026-11-30.json),
[checkpoint](../codex/CHECKPOINT.md), L052 và QUALITY_REVIEW.
