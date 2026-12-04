# ZChannel Skills

Bộ 3 skill cho Zalo iOS Vertical/ZVideo, cài bằng
[`skills` CLI](https://github.com/vercel-labs/skills). Repo chứa cả hướng dẫn,
metadata, script và tài liệu đi kèm của từng skill.

| Skill | Dùng khi |
| --- | --- |
| `zvideo-discovery` | Tìm source, owner, caller và khả năng tái sử dụng trong 9 module ZChannel |
| `zvideo-technical-planning` | Khảo sát code và lập kế hoạch business/technical ngay trong chat |
| `zvideo-implementation` | Implement, sửa lỗi, refactor; áp dụng discovery, Superpowers và quy tắc ZBuck |

## Cài từ Git

Repo phân phối: [baoduynndb-ios/zchannel-skill](https://github.com/baoduynndb-ios/zchannel-skill).

```sh
npx skills add baoduynndb-ios/zchannel-skill --skill '*' -g -a codex
```

Chọn nhiều agent trong cùng một lần cài:

```sh
npx skills add baoduynndb-ios/zchannel-skill --skill '*' -g -a codex -a claude-code -a antigravity
```

Có thể dùng URL HTTPS hoặc SSH:

```sh
npx skills add https://github.com/baoduynndb-ios/zchannel-skill.git --skill '*' -g -a codex
npx skills add git@github.com:baoduynndb-ios/zchannel-skill.git --skill '*' -g -a codex
```

Cài đủ 3 skill vì chúng gọi lẫn nhau. Bỏ `-g` để cài theo project; chạy lệnh từ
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
```

Điều kiện sử dụng: Node.js/npm để chạy `npx`; Git, Python 3.9+, ripgrep; `curl`
và `lockf` cho helper CodeGraph. Workflow iOS vẫn dùng toolchain và mạng nội bộ
của ZaloApp. Bundle này dành cho môi trường macOS/iOS hiện tại.

CodeGraph ghim phiên bản `1.6.2`. Superpowers ghim `7.0.1`, commit
`2ce8aa15d05bd57213e6f746f953aafb7ded7a8b`. Helper tải công cụ khi workflow cần
và lưu ngoài checkout: `~/Library/Caches/ZVideoAgentTools`, hoặc đường dẫn
tuyệt đối qua `ZVIDEO_AGENT_CACHE_DIR`. Lệnh `npx skills add` chỉ cài bộ skill.

Quyết định theo task được lưu trong checkout đích theo
[quy tắc lưu memory](skills/zvideo-technical-planning/references/memory.md).
Bundle giữ schema, quy tắc chung và taxonomy; lịch sử task từ máy nguồn không
được đưa vào seed phân phối.

## Kiểm tra và phát hành

```sh
python3 scripts/check.py
```

Kiểm tra syntax, liên kết nội bộ và test helper với checkout/cache tạm.
Các test không tải CodeGraph/Superpowers và không build app iOS. Bản đóng gói
đã được kiểm tra với `skills@1.10.0`: discovery đủ 3 skill, cài cho Codex,
Claude Code và Antigravity trong project tạm ở cả chế độ copy và symlink,
đối chiếu toàn bộ file đi kèm và chạy helper từ bản đã cài. Kiểm tra lại với
CLI thật bằng các lệnh local ở trên trước mỗi lần phát hành.

Không cần phát hành package npm riêng vì `npx` chạy CLI `skills`, còn skill
được lấy từ repo GitHub ở trên.

Nguồn snapshot và hash file gốc nằm trong [source.json](source.json). Bản phân
phối đã điều chỉnh cách tìm checkout, đường dẫn helper và nơi lưu memory; cập
nhật source từ ZaloApp cần giữ lại các điều chỉnh này.
