---
name: zvideo-implementation
description: >
  Implement, fix or refactor Swift and Objective-C code in the Zalo iOS
  Vertical/ZVideo family (the nine ZChannel modules). Use for code-change
  requests; plan-only feature, extension, refactor or architecture requests use
  zvideo-technical-planning, and source-only questions use zvideo-discovery.
  Apply scoped Superpowers, CodeGraph discovery, conditional Graphify analysis,
  Orca delegation and ZBuck rules.
---

# Vertical/ZVideo Implementation

## Installed locations

Resolve the loaded `SKILL.md` to its real path and set `ZVIDEO_SKILLS` to the
absolute directory containing the four installed `zvideo-*` skill folders.
Use that directory for bundled helpers and companion skills; keep the working
directory inside the target ZaloApp checkout. Helpers find that checkout through
`git rev-parse --show-toplevel`, or an explicit absolute `ZVIDEO_REPO_ROOT`.
Never infer the app checkout from the installation directory.

Before reading or saving task decisions, follow
[checkout decision storage](../zvideo-technical-planning/references/memory.md).
The bundled `references/decisions.md` is a seed; task decisions belong to the
selected checkout memory, never the installed bundle. Install all four skills
together so companion references resolve.


Select this Skill from the user's requested outcome for code changes; do not ask
the user to name or invoke it. For plan-only feature, extension, refactor or
architecture requests, select zvideo-technical-planning. For source-only
questions, select zvideo-discovery. For code changes, apply discovery before
editing and present the relevant plan directly in the current conversation,
then continue through the requested code changes.

Reuse discovery, plans and verification already completed in this conversation.
When implementation follows a plan without changed requirements, continue from
the plan in the current chat instead of restarting discovery or design. Keep
accepted plan decisions in chat while implementation is in progress. Only after
the relevant code is complete and verification outcome or limitation is known,
save decisions reflected in the code with their implementation outcome and
verification. A plan set aside or abandoned before completion creates no task
record. Do not create a separate per-task plan file unless explicitly requested.

## Establish ownership and reuse

Apply [zvideo-discovery](../zvideo-discovery/SKILL.md) before editing. Reuse
discovery already completed for this task instead of repeating it. Read the
root and applicable module AGENTS.md files and the owner's current ZMODULE.

Keep changes inside the nine Vertical/ZVideo modules: ZChannel,
ZChannelCommon, ZChannelDomain, ZChannelFeatures, ZChannelVideoPlayer,
ZChannelDesignSystem, ZChannelExternal, ZChannelExternalApi and ZChannelObjC.
Their directories are peers under modules/. Maintain this distribution in the
separate `zchannel-skill` repository and preserve existing module adapter links.

Trace the requested behavior through its current owner, dependencies, callers,
protocol conformers and tests. Resolve conflicting documentation against the
actual implementation and ZMODULE; report a material stale instruction.

Before changing shared state, a public contract or an ownership-transfer path,
make a compact evidence trace: declaration and concrete type, producer or
caller, consumer or conformer, and relevant lifecycle/reset/transfer behavior.
Follow the value from where it is created to where it is used; do not infer its
meaning from a symbol name or from the navigation context that carries it. Reuse
the evidence gathered by zvideo-discovery. If the contract's semantics remain
unclear, keep the change at the proposal stage until the owner and data flow are
verified.

Before adding a public type, protocol, base class, state enum or file, identify
the existing alternatives inspected and why reuse or extension is unsuitable.
Choose reuse or new abstractions by responsibility, state ownership, lifecycle
and dependency boundaries; minimizing the number of types is not a goal. Add
a type when it gives a distinct responsibility or boundary, and avoid thin
wrappers or forcing unrelated behavior into an existing type. Check conformers
and callers when changing a shared API, and report any unresolved
outside-family compatibility gap.

Choose the existing owning module and layer:

- ZChannel: entry points, view controllers, presenters, data handlers and models.
- ZChannelCommon: foundational shared protocols and helpers; no dependency on
  another ZChannel module.
- ZChannelDomain: domain models, repositories, persistence and configuration.
- ZChannelFeatures: feature logic, feed integration and feature DI.
- ZChannelVideoPlayer: playback contracts, orchestration and ownership transfer.
- Use the design, external and ObjC modules for their existing responsibilities;
  inspect their declarations before changing an interface or moving code.

## Every plan covers business and technical design

For feature, extension, architecture and refactor plans, present both dimensions
in the current conversation. Default to roughly 80% technical design and 20%
business framing; this is an emphasis, not a word-count quota. Keep the user
outcome and acceptance criteria concise, and let code-backed technical analysis
make up most of the plan. Do not stop at a business summary when the codebase
has been inspected. Follow the [ZVideo adapter's technical-plan
standard](references/superpowers-zvideo.md#planning-and-authorization).

- **Business:** state the user problem and outcome, observable behavior,
  business rules, acceptance criteria and scenarios affected. For a refactor
  with no product behavior change, state the behavior and invariants that must
  remain unchanged. Derive requirements from the user's prompt and available
  product context; mark missing decisions instead of inventing them.
- **Technical:** describe the current implementation with concrete module,
  file, symbol and caller references; identify ownership and reusable APIs;
  propose responsibilities, data/control flow, state ownership, interfaces,
  dependencies and the files/modules expected to change. For larger work,
  make the model and transitions concrete: describe persistence and API
  contracts, state transitions, recovery/idempotency behavior, and the relevant
  lifecycle, cancellation, error/retry, concurrency, thread/queue, migration,
  security, performance and compatibility concerns. Include only dimensions
  that matter to the feature; do not pad plans with generic technical headings.
- **Execution:** order the implementation steps so each follows from the
  business requirement and technical decision, then list validation and
  unresolved risks.

Keep current behavior from source separate from proposed product behavior.
Tie technical choices to inspected code and CodeGraph/search evidence. If a
requirement is ambiguous, follow the adapter's shared grilling workflow: read
applicable saved decisions first, include a recommended answer in every question,
and handle the user's answers and evolving plan in the current chat as a temporary
draft. A direct code request accepts the requirements it states. Keep accepted
feature or task decisions in chat while implementation is in progress. After the
relevant code is complete and verification outcome or limitation is known, save
only decisions reflected in the code, with their actual outcome and verification.
A plan set aside or abandoned before completion creates no task record. This gate
does not prevent maintaining standing workflow rules or the responsibility-area
taxonomy there as planning metadata. State minor assumptions explicitly; do not
save them as accepted decisions or silently settle material choices.

## Delegate substantial independent work

Keep a small local change or a tightly ordered task in one agent. Automatically
delegate a substantial task when it has at least two bounded workstreams that
can progress independently and the expected gain exceeds worker startup,
communication and integration overhead.

Use the user's configured Orca workflow and worker roles from AGENTS.md. Codex
is the coordinator and must not start another Sol worker for implementation.
Route code/backend work to Codex Luna; route requested test, UI or review work
to Antigravity. The user's request to implement an in-scope ZVideo task
authorizes dispatching these workers when the criteria above are met. Read and
follow the `orca-cli` Skill before running Orca commands. Use the active
worktree; do not create a branch or separate worktree for automatic delegation.

Prefer parallel read-only discovery followed by one integrated code owner.
Parallel writers are appropriate only when file ownership and interfaces are
already disjoint; never assign the same file or shared contract to multiple
workers. Use at most two workers concurrently by default. Do not assume workers
inherit this Skill, loaded Superpowers workflows, the conversation plan or
discovery results. In each brief, provide the actual absolute installed paths to
`$ZVIDEO_SKILLS/zvideo-implementation/SKILL.md`,
`$ZVIDEO_SKILLS/zvideo-discovery/SKILL.md` and, when relevant,
`$ZVIDEO_SKILLS/zvideo-implementation/references/superpowers-zvideo.md`;
ask the worker to read and follow them. Pass the current plan, user requirements,
relevant CodeGraph output/source references, bounded module/file ownership and
the expected result. Tell workers to reuse fresh discovery and avoid writing
plan/spec files unless requested. If Graphify informed the work, include its
absolute skill/helper paths, checkout/module and graph paths, actual queries
and relevant results, source freshness and known parse/coverage limits as
described by [zvideo-graphify](../zvideo-graphify/SKILL.md). Workers reuse the
evidence while it remains applicable rather than rebuilding on handoff.
The coordinator combines results and resolves integration. If Orca is
unavailable, report that and do not claim a handoff
occurred.

## Keep discovery and checks proportional

- Ensure one initial CodeGraph `explore` query for the owning module has run
  during this task; reuse a successful query from discovery or planning instead
  of repeating it while source is unchanged. The query verifies/installs the
  pinned CLI and refreshes that module's index under a per-module lock. Refresh
  only if relevant source changes or earlier evidence becomes stale, and state
  why. Pass results to workers. Query another family module only when evidence
  points there; do not run `prepare-all` by default.
- Batch independent source searches and reads. Use paths found in the module
  map, CodeGraph or earlier results instead of guessing paths and retrying.
- Reuse the same source map across plan and implementation turns. Refresh only
  when relevant code changes or earlier evidence becomes stale.
- Run affected-module analysis once before a requested build/test, or when the
  user asks for blast radius. Use `-r` only when transitive dependers matter.
  Repeat it only after a material change alters scope.
- Check known callers/conformers once after integration, then verify the final
  diff. Avoid broad repeated scans after each edit.

## Select Graphify when implementation needs relationship analysis

Apply [zvideo-graphify](../zvideo-graphify/SKILL.md#choose-the-tool) automatically
when implementing or debugging a change needs a graph path/map of dependencies,
ownership or data flow across several components, and focused discovery has
not already answered that relationship question. Also select it for an explicit
graph/map/path request. The user need not name the tool; a small local fix or
symbol/caller lookup does not require an additional graph build.

Reuse the plan's applicable graph and query results. Follow the companion's
freshness rules, including uncommitted edits: treat results as stale when
relevant source changes and rebuild only the needed module before querying
again or producing an updated map. Do not rebuild merely because implementation began
or after every edit. Confirm graph claims in current source and keep separate
module graphs' cross-module and Swift/ObjC runtime coverage limits explicit.
On Graphify failure, report the command/error and continue scoped source
discovery where possible. Graph output does not replace the required CodeGraph,
Superpowers or affected-module/build/test checks.

## Superpowers workflows

Use [obra/superpowers](https://github.com/obra/superpowers), pinned to v7.0.1
at commit 2ce8aa15d05bd57213e6f746f953aafb7ded7a8b. Before applying upstream
guidance, read [the ZVideo adapter](references/superpowers-zvideo.md), which
records the user's standing scope, inline-planning and execution requirements.

The helper checks the user's cache, installs the pinned package there if absent,
and loads the actual upstream SKILL.md. Cache precedence is
`ZVIDEO_AGENT_CACHE_DIR` when set, then `XDG_CACHE_HOME/zvideo-agent-tools` when
`XDG_CACHE_HOME` is set on any platform, then `~/Library/Caches/ZVideoAgentTools`
on macOS or `~/.cache/zvideo-agent-tools` on Linux. Set
`ZVIDEO_AGENT_CACHE_DIR` to an absolute cache path to override it; the helper
rejects paths inside the repository. Run from the checkout root:

```sh
python3 "$ZVIDEO_SKILLS/zvideo-implementation/scripts/superpowers.py" ensure
python3 "$ZVIDEO_SKILLS/zvideo-implementation/scripts/superpowers.py" load using-superpowers
```

The bundle and temporary data live under the user's `superpowers` cache
directory, outside the repository. Every load checks the pinned installation.
Reuse bootstrap already completed
by zvideo-discovery in this task. Load only workflows appropriate to the prompt
with the same helper's `load <workflow>` command, then apply their guidance.
Superpowers has no standalone executable that performs the agent's work.

| User intent | Workflows to load and apply |
|---|---|
| New feature, behavior extension or architecture design | brainstorming, then writing-plans after scoped discovery; return the design and plan in chat |
| Refactor existing behavior | For implementation requests, use writing-plans and brainstorm when architecture choices are open. Plan-only refactors route through zvideo-technical-planning, which applies brainstorming after discovery and then writing-plans. |
| Bug or failing behavior | systematic-debugging before proposing or applying a fix; establish evidence and the cause |
| Authorized implementation | executing-plans and verification-before-completion; reuse an existing plan, and load test-driven-development when behavior changes need a regression test |
| Address reviewer feedback | receiving-code-review; retain the repository's required review/commit workflows |
| Read-only source or reuse question | Companion discovery workflow; do not force a design/implementation process |

When the user supplies a suspected cause or a suggested patch, treat it as a
hypothesis. Reproduce or locate the failure, trace the relevant source path and
confirm the cause before editing. If the evidence does not confirm the proposed
cause, explain the mismatch and continue diagnosis; do not apply the suggested
patch just to match the hypothesis. Once a fix is authorized and grounded, use
the affected-module and validation workflow below.

For a feature, extension, refactor or architecture plan, explain current
behavior with source references under both business behavior and technical
baseline; then show reuse candidates, proposed responsibilities and data flow,
relevant choices and tradeoffs, ordered implementation steps, validation and
material open questions. New architecture is welcome when justified by the
feature's needs. Keep the plan proportional and directly readable in this
conversation.

The adapter overrides upstream defaults that would save design/plan/ledger
files, create worktrees or commit automatically. Keep planning questions,
answers, plans and accepted decisions in the current chat while implementation
is in progress. After completion and verification, save only decisions reflected
in the code with their outcome. A plan set aside or abandoned before completion
creates no task record. Delegate through the configured Orca
workflow only when the criteria above are met.
If the helper fails, report its error; do not claim Superpowers was loaded.

## Preserve family contracts

- Populate ZCHBridge before Channel consumers run. Its zInstantService wiring
  injects related dependencies; extend that wiring rather than constructing
  parallel action handlers or dispatchers.
- Create authenticated dispatchers through
  ZCHNetworkAuthenDecorator.createOnZaloDispatcher().
- Preserve cache/config startup readiness and logout cleanup. Inspect the
  relevant ZCHCacheManager, ZCHConfigHelper and config-model contract.
- Preserve main-thread UI work, WebSocket observerQueue delivery, completion
  capture conventions, cancellation and state-reset behavior.
- Trace player interruption and ownership transfer across feed transitions
  before changing playback state or handler lifetime.

Use Swift for new code and match the local Objective-C style when editing
legacy files. Keep edits focused on the requested behavior. Apply existing
module instructions rather than adding parallel policy or configuration.

## Choose validation from the current build declarations

Before any ZBuck build or test, use the existing zaffected Skill when available,
or run scripts/ai/affected-modules.sh from the checkout root. Select the smallest
relevant module-level verification from its output and the current ZMODULE.

Use ./ZBuck.sh for builds and tests. A test target exists only when its module
declares tests in ZMODULE; a Tests directory or an older family guide is not
sufficient evidence. Do not guess targets or build the whole app for routine
module validation. For a module without a target, use the existing affected
module/host workflow and state what remains unverified.

Choose checks proportional to the change. Read-only impact analysis may use
existing repository tooling; keep edits inside the family. The scoped Skills
rollout does not change ZMODULE, BUCK, test-host, Xcode, dependency or CI
configuration, root instructions or global agent settings.

CodeGraph discovery follows the companion Skill's module-local helper, which
checks the pinned binary, installs it if absent and refreshes the relevant
module index. Graph results do not replace ZBuck affected-module analysis.

For an explicit code review, follow zcode-review-ios or zmr-review-ios as
required by the repository. For a requested commit, follow zcommit. These
Skills provide implementation guidance without replacing those workflows.

## Report the decision and actual verification

Include a concise Vertical/ZVideo Reuse Report, scaled to the task:

- Task and owning module/layer.
- Candidates checked: symbols, paths, callers/conformers and fit.
- Decision: what was reused, extended or created, and the reason.
- Superpowers: relevant workflows actually loaded, and the inline plan or
  implementation outcome; loading a workflow alone does not prove completion.
- Graphify, when used or attempted: module, actual queries/results, reused or
  rebuilt graph and reason, source freshness (including whether edits made it
  stale), existing HTML link, and parse/coverage limits or helper failure.
- Validation: source-search method; graph scope/freshness if used; affected
  modules; build/test commands and actual results, or not run.
- Remaining risks: lifecycle, dependency or coverage gaps.

Distinguish source inspection from successful execution; report only checks
actually run. Identify any work requiring changes outside this family as
separate scope rather than including it in the patch.
