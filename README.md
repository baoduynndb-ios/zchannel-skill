# ZChannel Skills

Bộ 4 skill cho Zalo iOS Vertical/ZVideo, cài bằng
[`skills` CLI](https://github.com/vercel-labs/skills). Repo chứa cả hướng dẫn,
metadata, script và tài liệu đi kèm của từng skill.

| Skill | Dùng khi |
| --- | --- |
| `zvideo-discovery` | Tìm source, owner, caller và khả năng tái sử dụng trong 9 module ZChannel |
| `zvideo-technical-planning` | Khảo sát code và lập kế hoạch business/technical ngay trong chat |
| `zvideo-implementation` | Implement, sửa lỗi, refactor; áp dụng discovery, Superpowers và quy tắc ZBuck |
| `zvideo-graphify` | Tạo bản đồ HTML và truy vấn knowledge graph cục bộ theo từng module |

## Setup skill và công cụ

Trong Terminal đang ở checkout ZaloApp và đã có Node/npm, chạy một lệnh để cài
skill rồi tự chuẩn bị CodeGraph, Superpowers và Graphify:

```sh
npx skills add baoduynndb-ios/zchannel-skill --skill '*' -g -a codex -a claude-code -a antigravity -y && "$HOME/.agents/skills/zvideo-discovery/scripts/setup-tools.sh"
```

`skills add` chỉ cài file skill; CLI không chạy hook cài đặt của repo. Phần sau
`&&` chạy setup được đóng gói trong skill ngay khi bước cài skill thành công.
Nó tìm checkout hiện tại, tự chuẩn bị Python/Git/ripgrep nếu thiếu, tải hoặc
dùng lại CodeGraph `1.6.2`, Superpowers `7.0.1` và Graphify `0.9.127`, rồi kiểm tra
cả ba. Graphify dùng Python `3.11.5–3.14` trong virtualenv riêng; nếu máy chưa
có Python tương thích, setup tự cài `python@3.12` bằng Homebrew. Không cần
chạy các lệnh `ensure` riêng. Lệnh này cài global cho cả ba agent.

Nếu đang ở nơi khác, thêm `--repo /absolute/path/to/ZaloApp` sau `setup-tools.sh`.
Helper cũng nhận `--cache-dir /absolute/path` và `--check`. Sau khi đã cài skill,
kiểm tra riêng các công cụ bằng:

```sh
"$HOME/.agents/skills/zvideo-discovery/scripts/setup-tools.sh" --check
```

Các luồng `setup.sh` và `setup-tools.sh` tự thêm rule sau vào Git exclude cục bộ:

```gitignore
/modules/ZChannel*/.codegraph/
```

Script lấy đường dẫn bằng `git rev-parse --git-path info/exclude`, nên hỗ trợ
cả checkout thường và linked worktree. Nó giữ nguyên các rule sẵn có, không
thêm trùng khi chạy lại và không sửa `.gitignore` được commit trong repo.
Index CodeGraph vẫn được lưu trong module nhưng các file untracked bên trong
không hiện ở `git status`. `--check` chỉ kiểm tra rule, báo lỗi nếu thiếu và
không ghi vào Git metadata. Với linked worktree, Git có thể dùng chung file
exclude với các worktree của cùng clone.

Máy macOS mới chạy một lệnh, với đường dẫn checkout ZaloApp đã có:

```sh
curl -fsSL https://raw.githubusercontent.com/baoduynndb-ios/zchannel-skill/main/install.sh | /bin/bash -s -- --repo /absolute/path/to/ZaloApp
```

Lệnh dùng `curl` và `tar` có sẵn trên macOS để tải bộ setup. Script tự cài
Homebrew nếu cần, rồi cài hoặc nâng Python `3.9+`, Node `22.20.0+` kèm npm/npx,
Git và ripgrep khi còn thiếu hoặc chưa đủ phiên bản. Homebrew dùng installer
[chính thức](https://github.com/Homebrew/install), có thể yêu cầu mật khẩu quản
trị macOS và cài Command Line Tools trong cùng lần chạy. Máy cần kết nối Internet
và phiên bản macOS được Homebrew hỗ trợ.

Nếu đã có bản clone, chạy trực tiếp:

```sh
./setup.sh --repo /absolute/path/to/ZaloApp
```

Mặc định script cài hoặc cập nhật 4 skill global cho cả Codex, Claude Code và
Antigravity, chuẩn bị CodeGraph `1.6.2`, 8 workflow Superpowers `7.0.1` và
Graphify `0.9.127` đã ghim, rồi kiểm tra lại runtime, hash cache Superpowers
và toàn bộ file skill được cài. Chạy lại sẽ tái sử dụng cache hợp lệ.
Nguồn skill khi cài qua `install.sh` được ghi là repo GitHub để các lần cập nhật
không phụ thuộc thư mục tải tạm. Script bổ sung PATH cho lần chạy hiện tại và
tìm cả Homebrew chưa có trên PATH. Refresh danh sách skill của agent sau khi cài.

Chọn riêng agent, hoặc cài theo project thay vì global:

```sh
./setup.sh --repo /absolute/path/to/ZaloApp --agent codex
./setup.sh --repo /absolute/path/to/ZaloApp --project
```

Kiểm tra hiện trạng từ bản clone local, không cài đặt, tải xuống hay refresh index:

```sh
./setup.sh --repo /absolute/path/to/ZaloApp --check
./setup.sh --repo /absolute/path/to/ZaloApp --check --tools-only
```

Dùng lại cùng `--agent`/`--project` khi kiểm tra phạm vi đã cài. `--check` trả
exit `1` nếu thiếu tool bắt buộc, sai phiên bản/hash, hoặc skill đã cài thiếu
file hay khác bản bundle đang kiểm tra. Các tích hợp có điều kiện được báo
`OPTIONAL` riêng và không làm thất bại phần core setup.

`--check` hoạt động ngay cả khi thiếu Python hoặc Homebrew: bootstrap báo thiếu
và trả lỗi mà không cài gì. `install.sh` qua mạng không nhận `--check`; dùng
`setup.sh --check` từ bản clone local để giữ đúng chế độ chỉ đọc.

`--tools-only` chuẩn bị CodeGraph/Superpowers/Graphify mà giữ nguyên các skill đã cài;
bootstrap chỉ cần Python, Git và ripgrep trong chế độ này.
`--cache-dir /absolute/path` chọn cache ngoài checkout; khi không truyền, helper
dùng `ZVIDEO_AGENT_CACHE_DIR`, `XDG_CACHE_HOME` hoặc cache mặc định trên macOS.
Khi dùng cache tùy chỉnh cho workflow sau này, đặt `ZVIDEO_AGENT_CACHE_DIR` thành
cùng đường dẫn đó trong môi trường của agent. Index CodeGraph của từng module
được tạo/refresh khi workflow chạy query đầu tiên.

Script kiểm tra thêm `orca`, `codex`, `agy`, `yq`, `xcrun` và các skill companion
theo workflow. Orca/Antigravity CLI do môi trường Orca cung cấp; các skill `z*`
và ZBuck lấy từ checkout ZaloApp. Việc cấu hình agent, tài khoản dịch vụ và token
tiếp tục theo hướng dẫn của môi trường tương ứng.

## Cài từ Git

Repo phân phối: [baoduynndb-ios/zchannel-skill](https://github.com/baoduynndb-ios/zchannel-skill).

```sh
npx skills add baoduynndb-ios/zchannel-skill --skill '*' -g -a codex
```

Chọn nhiều agent trong cùng một lần cài:

```sh
npx skills add baoduynndb-ios/zchannel-skill --skill '*' -g -a codex -a claude-code -a antigravity -y && "$HOME/.agents/skills/zvideo-discovery/scripts/setup-tools.sh"
```

Có thể dùng URL HTTPS hoặc SSH:

```sh
npx skills add https://github.com/baoduynndb-ios/zchannel-skill.git --skill '*' -g -a codex
npx skills add git@github.com:baoduynndb-ios/zchannel-skill.git --skill '*' -g -a codex
```

Cài đủ 4 skill để setup tìm được các helper companion. Bỏ `-g` để cài theo project; chạy lệnh từ
root checkout đích. Dùng `--list` để xem danh sách trước khi cài và `-y` khi đã
chọn xong agent/phạm vi. Có thể thêm `--copy` nếu muốn copy thay cho symlink.
Các skill Zalo khác như `zcommit`, `zcode-review-ios`, `zmr-review-ios` và
`zaffected` tiếp tục lấy từ môi trường/repo Zalo khi workflow cần đến chúng.

## Thử bản local

Từ một project thử nghiệm hoặc checkout đích, dùng đường dẫn tuyệt đối của repo này:

```sh
npx skills add /absolute/path/to/zchannel-skills --list
npx skills add /absolute/path/to/zchannel-skills --skill '*' -a codex -y
```

Lệnh cài sẽ ghi vào thư mục skill và lockfile theo phạm vi đã chọn. Refresh
danh sách skill của agent sau khi cài. Một số checkout Zalo đang có sẵn skill
module-local cùng tên; cần chọn nguồn dùng thống nhất khi chuyển sang bundle này.

## Dùng trong ZaloApp

Mở workspace trong checkout ZaloApp rồi yêu cầu agent tìm code, lập plan hoặc
implement. Skill sẽ chọn workflow theo yêu cầu. Các script tìm checkout từ
thư mục làm việc hiện tại, độc lập với vị trí cài skill.

Nếu gọi helper từ nơi khác, đặt `ZVIDEO_REPO_ROOT` thành đường dẫn tuyệt đối
của checkout. `ZVIDEO_SKILLS` chỉ là biến tiện ích cho đường dẫn bộ skill đã cài;
agent lấy đường dẫn thực tế từ `SKILL.md` được load.

Ví dụ sau khi cài global cho Codex:

```sh
export ZVIDEO_REPO_ROOT=/absolute/path/to/ZaloApp
export ZVIDEO_SKILLS="$HOME/.agents/skills"
"$ZVIDEO_SKILLS/zvideo-discovery/scripts/zrg.sh" 'ZCHPlayerController' modules/ZChannelVideoPlayer
"$ZVIDEO_SKILLS/zvideo-discovery/scripts/codegraph.sh" explore ZChannelVideoPlayer ZCHPlayerController
python3 "$ZVIDEO_SKILLS/zvideo-implementation/scripts/superpowers.py" load using-superpowers
python3 "$ZVIDEO_SKILLS/zvideo-graphify/scripts/graphify.py" build ZChannelVideoPlayer
```

Runtime dùng Node.js 22.20.0+/npm, Git, Python 3.9+ và ripgrep; setup tự chuẩn bị
các công cụ này. Các tiện ích macOS `curl`, `tar` và `lockf` phục vụ bootstrap
và helper CodeGraph. Workflow iOS vẫn dùng toolchain và mạng nội bộ
của ZaloApp. Bundle này dành cho môi trường macOS/iOS hiện tại.

CodeGraph ghim phiên bản `1.6.2`. Superpowers ghim `7.0.1`, commit
`2ce8aa15d05bd57213e6f746f953aafb7ded7a8b`. Helper tải công cụ khi workflow cần
và lưu ngoài checkout: `~/Library/Caches/ZVideoAgentTools`, hoặc đường dẫn
tuyệt đối qua `ZVIDEO_AGENT_CACHE_DIR`. Lệnh `npx skills add` đứng riêng chỉ cài
bộ skill; lệnh ghép với `setup-tools.sh` ở trên chuẩn bị cả ba công cụ ngay.

## Graphify và CodeGraph

[Graphify](https://github.com/Graphify-Labs/graphify) bổ sung graph HTML,
query và đường đi giữa các node; CodeGraph tiếp tục là mặc định cho discovery
symbol/caller và các luồng plan/implement hiện có. Không chạy cả hai index cho
mọi câu hỏi đơn giản. Agent tự chọn skill companion `zvideo-graphify` khi cần
bản đồ/đường đi hoặc khi planning/implementation cần phân tích kiến trúc,
phụ thuộc hay luồng qua nhiều thành phần bằng graph mà discovery tập trung
chưa trả lời được. Người dùng không cần nhắc tên Graphify hay gọi skill thủ công.

Planning và implementation giữ CodeGraph/Superpowers theo workflow hiện có.
Graphify dùng lại graph và kết quả query còn phù hợp từ discovery hoặc planning;
không build lại chỉ vì chuyển sang implementation hoặc bàn giao worker. Khi
source liên quan thay đổi (kể cả edit chưa commit), agent coi kết quả graph là
cũ và chỉ build lại module cần dùng trước query hoặc khi cần bản đồ mới. Graph
thiếu hoặc chưa xác định được độ mới cũng được build trước khi query.

Brief cho worker mang theo checkout/module, đường dẫn helper/graph, query và
kết quả liên quan, độ mới của source và giới hạn parse/coverage. Báo cáo nêu
Graphify đã được dùng thế nào, lý do build lại hoặc dùng cache và link HTML
đã tạo nếu file tồn tại; lỗi helper được ghi rõ và tiếp tục khảo sát source
trong phạm vi có thể. Graph không thay thế kiểm tra affected modules/build/test.

Bundle cài package PyPI `graphifyy==0.9.127` trong
`<tool-cache>/graphify/versions/0.9.127/`, xác thực SHA-256 của wheel gốc khi
tải và kiểm tra version/import của runtime. Dependency bắc cầu được pip giải
theo ràng buộc upstream. Không cài package vào Python hệ thống và không thay
lệnh `codegraph`. Setup không chạy `graphify install`, không đăng ký hook,
không sửa `AGENTS.md` hoặc cấu hình Codex/Claude/Antigravity. Helper gọi trực
tiếp dispatcher của bản đã ghim để tránh CLI gốc tự refresh skill cài ở nơi khác.

```sh
python3 "$HOME/.agents/skills/zvideo-graphify/scripts/graphify.py" check
python3 "$HOME/.agents/skills/zvideo-graphify/scripts/graphify.py" build ZChannelVideoPlayer
python3 "$HOME/.agents/skills/zvideo-graphify/scripts/graphify.py" query ZChannelVideoPlayer 'Player' --budget 3000
python3 "$HOME/.agents/skills/zvideo-graphify/scripts/graphify.py" location ZChannelVideoPlayer
```

`build` chỉ quét một module thuộc chín module ZChannel bằng local AST,
`--code-only --no-dedup`, rồi tạo HTML/report qua `cluster-only --no-label`,
không dùng API/model cho docs/media hoặc đặt tên community. Graph được tách
theo checkout và module tại
`<tool-cache>/graphify/graphs/0.9.127/<checkout-id>/<module>/graphify-out/`.
HTML/report/cache đều nằm ngoài checkout, không tạo `graphify-out` trong source
và không cần thêm rule ignore cho Graphify. `.codegraph` hiện có vẫn dùng rule
exclude riêng bên trên. `location` in đường dẫn HTML, JSON và report.

`query`, `path` và `explain` cần graph đã build; chạy lại `build` sau khi source
thay đổi, hoặc thêm `--force` để quét AST lại toàn bộ module. Graph từng module
không đảm bảo đủ cạnh xuyên module hay các quan hệ runtime Swift/ObjC; cần xác
nhận bằng source/CodeGraph. Khi query, dùng tên symbol/label thực tế trong graph.

Để cập nhật bộ skill và áp dụng setup mới, chạy lại lệnh `npx skills add ... &&
setup-tools.sh` ở đầu README từ checkout ZaloApp. Chỉ chạy `npx skills add`
không tự cài runtime. Setup chuẩn bị tool nhưng chưa build graph của module.

Quyết định theo task được lưu trong checkout đích theo
[quy tắc lưu memory](skills/zvideo-technical-planning/references/memory.md).
Bundle giữ schema, quy tắc chung và taxonomy; lịch sử task từ máy nguồn không
được đưa vào seed phân phối.

## Kiểm tra và phát hành

```sh
python3 scripts/check.py
```

Kiểm tra syntax, liên kết nội bộ và test helper với checkout/cache tạm.
Các test không tải công cụ thật và không build app iOS. Bản đóng gói
đã được kiểm tra với `skills@1.10.0`: discovery đủ 4 skill, cài cho Codex,
Claude Code và Antigravity trong project tạm ở cả chế độ copy và symlink,
đối chiếu toàn bộ file đi kèm và chạy helper từ bản đã cài. Kiểm tra lại với
CLI thật bằng các lệnh local ở trên trước mỗi lần phát hành.
Test setup còn kiểm tra chế độ chỉ đọc, phạm vi global/project, các agent,
Node cũ, cache sai và lỗi cài đặt. Các nhánh bootstrap máy mới dùng Homebrew,
sudo và tải xuống giả lập trong thư mục tạm để tránh thay đổi công cụ hệ thống
của máy chạy test. Test Graphify kiểm tra phạm vi module, cache ngoài repo,
graph tách theo checkout, tham số local-only và runtime bị thiếu/hỏng.

Không cần phát hành package npm riêng vì `npx` chạy CLI `skills`, còn skill
được lấy từ repo GitHub ở trên.

Nguồn snapshot và hash file gốc nằm trong [source.json](source.json). Bản phân
phối đã điều chỉnh cách tìm checkout, đường dẫn helper và nơi lưu memory; cập
nhật source từ ZaloApp cần giữ lại các điều chỉnh này.
