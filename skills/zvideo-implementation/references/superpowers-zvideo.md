# Superpowers for Vertical/ZVideo

This adapter records the user's standing requirements for this integration.
Apply them before the upstream skills. The pinned source is obra/superpowers
v7.0.1, commit 2ce8aa15d05bd57213e6f746f953aafb7ded7a8b. The helper installs
unmodified upstream skill files and their supporting resources; it does not
install a machine-wide plugin or startup hook. Superpowers is a skill framework,
not an executable CLI: loading a skill means reading and applying its guidance.

## Scope and discovery

- Apply only to the nine Vertical/ZVideo peer modules: ZChannel,
  ZChannelCommon, ZChannelDomain, ZChannelFeatures, ZChannelVideoPlayer,
  ZChannelDesignSystem, ZChannelExternal, ZChannelExternalApi and ZChannelObjC.
- Keep the installed bundle and temporary data under the user's
  `ZVIDEO_AGENT_CACHE_DIR/superpowers` directory, outside the repository. By
  default, use `~/Library/Caches/ZVideoAgentTools` on macOS or
  `${XDG_CACHE_HOME:-~/.cache}/zvideo-agent-tools` on Linux. The skills link to
  this cache only when a ZVideo workflow loads the helper; the upstream
  bootstrap does not apply to unrelated modules or every conversation.
- Read actual upstream SKILL.md content through scripts/superpowers.py load.
  Resolve its relative references against the printed source file's directory.
  Read only relevant supporting resources. A skill load is not permission to
  execute bundled scripts or change agent configuration.
- Use one owner-module CodeGraph query plus targeted source searches to establish
  behavior, ownership, reuse candidates and callers. Expand to another family
  module only when evidence points there. Reuse current-chat findings and follow
  AGENTS.md and ZMODULE declarations over stale examples.

## Planning and authorization

- Before brainstorming or asking planning questions, read the shared
  [grilling workflow](../../zvideo-technical-planning/references/grilling.md) and
  [decision memory schema](../../zvideo-technical-planning/references/decisions.md)
  and the records selected by
  [checkout decision storage](../../zvideo-technical-planning/references/memory.md).
  Reuse applicable saved decisions. Every user-facing question, including
  clarification and upstream brainstorming questions, has a concrete
  recommended answer and short reason. Resolve material open choices before
  finalizing their dependent design, discussing questions and plan revisions in
  the current chat.
- Keep brainstorms, questions, answers and plans in the current chat as a
  temporary draft. Do not create a per-task planning file unless explicitly
  requested. Keep task decisions in the current chat during planning and
  implementation. A direct code request accepts the requirements it states.
  After the relevant code is complete and verification outcome or limitation is
  known, save accepted question-and-answer decisions reflected in the code with
  their actual outcome and verification. A plan set aside or abandoned before
  completion creates no task record.
  Write saved decision content in professional English, preserving meaning and
  scope; use the language of the user's prompt in chat.
  Maintain standing workflow rules and the responsibility-area taxonomy in the
  decision memory as planning metadata.
- Present requirements, alternatives, design and implementation steps directly
  in the current conversation using the language of the user's prompt. Keep the
  plan proportional to the task and name concrete modules/files/symbols when known.
- For feature, extension, architecture and refactor plans, default to roughly
  80% technical design and 20% business framing. This is a balance of attention,
  not a literal word-count quota. Keep the business view to the user outcome,
  observable behavior, rules and acceptance criteria; for behavior-preserving
  refactors, state the invariants to retain.
- Let the technical view dominate: ground the baseline in inspected
  module/file/symbol/caller evidence; identify state and data ownership, reuse
  candidates and module boundaries; then specify proposed contracts, models,
  state transitions and data/control flow. Cover persistence and API contracts,
  lifecycle, cancellation, failure/retry/recovery, idempotency, concurrency and
  queue/thread behavior, migration, compatibility, security, performance and
  test seams when they affect the task. For a large feature, make the important
  transitions and failure paths concrete rather than listing generic headings.
- Give an ordered implementation sequence tied to those technical decisions,
  plus validation and material open questions. Link source claims to repository
  paths and line references. Keep current source behavior separate from proposed
  behavior, and label assumptions or unknown contracts instead of inventing
  requirements. Omit irrelevant technical dimensions rather than padding the
  plan.
- Present plans in chat. Do not create per-task planning files, design documents,
  specs, progress ledgers or docs/superpowers directories unless explicitly
  requested. Keep task decisions in chat until implementation is complete; then
  save only decisions reflected in code, with actual results. On resumption,
  reconcile the conversation with the working diff and actual results instead
  of repeating completed work.
- For plan-only requests, stop after the inline plan. For implementation
  requests, show the concise plan in this thread and proceed within existing
  authorization. Do not introduce repeated design-approval gates solely because
  an upstream workflow asks for them. Ask only about material missing decisions
  that the request and code cannot settle.
- When implementation follows a plan already produced in this conversation,
  continue from it. Rerun discovery or redesign only if requirements changed,
  new evidence invalidates the plan, or implementation reveals a material gap.
- Reuse when responsibilities fit; justify new architecture by state ownership,
  lifecycle, dependencies or distinct responsibilities. Fewer types is not a
  target. Avoid duplicate abstractions and unrelated refactors.

## Execution and repository tools

- Auto-delegate a substantial ZVideo task when it has at least two bounded,
  independent workstreams and the likely wall-clock or coverage gain exceeds
  startup and integration cost. Keep small or tightly coupled work in one
  agent. This is the user's standing authorization for scoped ZVideo worker
  dispatch; it does not authorize changes outside the nine modules.
- Follow AGENTS.md worker roles and use the `orca-cli` Skill for Orca operations.
  Codex is the coordinator; do not start another Sol worker. Route code/backend
  implementation to Codex Luna and test/UI/review work to Antigravity. Use the
  active worktree; do not create a branch, separate worktree, commit or push as
  part of automatic delegation.
- Prefer parallel read-only discovery followed by one integrated code owner.
  Parallel writers are appropriate only for disjoint files with agreed
  interfaces; never assign the same file or shared contract to multiple
  workers. Use at most two workers concurrently by default and give each a
  bounded module/file scope. If Orca is unavailable, report that and do not
  claim a handoff occurred.
- Use systematic-debugging for failures: establish reproduction, trace evidence
  to a cause, then make the smallest justified change.
- Use behavior-focused regression tests and red/green steps when meaningful for
  production code. Do not delete existing work to satisfy an upstream TDD rule,
  or add tests merely for reversible documentation/configuration edits.
- Before a requested build/test, run zaffected or affected-modules.sh once on
  the final change set. Use `-r` only when transitive impact is relevant. Run
  ZBuck through ./ZBuck.sh and confirm targets from ZMODULE. Never substitute
  upstream npm, xcodebuild or whole-app commands for module verification.
- Explicit reviews use zcode-review-ios or zmr-review-ios. Commits require the
  user's request and zcommit. Do not follow upstream automatic commit steps,
  generic review-agent dispatch, push, merge or branch cleanup instructions.
- Use verification-before-completion with actual evidence appropriate to the
  change. Distinguish inspected source, attempted commands and successful
  verification; report unavailable checks without claiming they passed.
- Batch independent reads/searches, reuse completed CodeGraph and source results,
  and repeat checks only after a material change invalidates their results.
  Delegation can reduce elapsed time, but does not necessarily reduce total
  commands; do not spawn workers merely to lower the coordinator's command count.
