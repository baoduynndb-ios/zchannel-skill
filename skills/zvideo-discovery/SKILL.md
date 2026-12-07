---
name: zvideo-discovery
description: >
  Discover source, ownership, callers and reuse candidates for read-only
  questions in the Zalo iOS Vertical/ZVideo family (the nine ZChannel modules).
  Plan-only feature, extension, refactor or architecture requests use
  zvideo-technical-planning; its discovery stage applies CodeGraph and
  Superpowers brainstorming. Code-change requests use zvideo-implementation,
  which applies this workflow.
---

# Vertical/ZVideo Discovery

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


Select this Skill for read-only source questions; do not require the user to
name or invoke a Skill. For a plan-only feature, extension, refactor or
architecture request, select zvideo-technical-planning, which uses this
discovery workflow. For any requested code change, select
zvideo-implementation, which includes discovery before editing.

CodeGraph remains the default discovery tool. For a requested map/path, or
when planning or implementation needs graph traversal of architecture,
dependencies or a multi-component flow beyond focused discovery, select
[zvideo-graphify](../zvideo-graphify/SKILL.md#choose-the-tool) automatically.
The user does not need to name the tool. Follow its graph reuse and freshness
rules; do not build both indexes for routine lookups or repeat sufficient
evidence already gathered in this task.

## Scoped tool use

For plan-only feature, extension, refactor or architecture work, load the
Superpowers bootstrap once, complete CodeGraph and source discovery, then load
and apply `brainstorming` before handing the evidence and options to
zvideo-technical-planning. Before brainstorming asks questions, read the shared
[grilling workflow](../zvideo-technical-planning/references/grilling.md) and
[decision memory](../zvideo-technical-planning/references/decisions.md) unless
already read in this task. Keep brainstorming, questions, answers and the
evolving plan in the current chat as a temporary draft. Every question includes
a recommended answer; reuse applicable saved decisions, but do not create a
per-task planning file unless explicitly requested. Do not persist task decisions
during planning or while implementation is in progress. When the user chooses
to implement the plan, keep accepted question-and-answer decisions in chat.
After the relevant code is complete and verification outcome or limitation is
known, save only decisions reflected in the code, with their outcome and
verification. Plans set aside or abandoned before completion create no task
records. Keep unaccepted recommendations and assumptions in chat.
Brainstorm source-grounded designs and tradeoffs even
when the prompt suggests a direction; keep behavior-preserving refactors within
their stated invariants. The planner resolves remaining material choices with
the same grilling workflow before applying `writing-plans`, reusing the evidence
and brainstorming answers in the current chat instead of repeating the interview.

For code-change requests, load the bootstrap and follow the workflow selection
in zvideo-implementation; its brainstorming rule for implementation refactors
remains conditional on open architecture choices. Exact-symbol source questions
do not need design workflows. When implementation follows a plan in this
conversation, reuse the plan and loaded guidance.

```sh
python3 "$ZVIDEO_SKILLS/zvideo-implementation/scripts/superpowers.py" load using-superpowers
# After scoped CodeGraph and source discovery, for plan-only work:
python3 "$ZVIDEO_SKILLS/zvideo-implementation/scripts/superpowers.py" load brainstorming
```

It installs the pinned upstream package if absent and reads the actual bootstrap
with the user's [ZVideo adapter](../zvideo-implementation/references/superpowers-zvideo.md).
Apply that adapter before upstream defaults. Reuse workflows already loaded in
this task; do not load them twice. Source-only questions stay in discovery;
plan-only feature, extension, refactor and architecture requests continue
through zvideo-technical-planning, and code changes continue through
zvideo-implementation. Keep plans and decisions in chat until implementation is
complete and verification outcome or limitation is known; then save only
decisions reflected in the code. A plan set aside or abandoned before completion
does not create a task record.

## Scope and navigation

Vertical/ZVideo is a ZBuck group of nine peer directories under modules/:

| Module | Starting point |
|---|---|
| ZChannel | Entry points, view controllers, presenters, data handlers, bridge, cache and configuration |
| ZChannelCommon | Shared protocols, utilities, models and cell view models |
| ZChannelDomain | Domain models, persistence, repository interfaces and logging |
| ZChannelFeatures | Feed, ads, ZInstant, promotions, quota and feature DI |
| ZChannelVideoPlayer | Playback contracts, state, handlers and ownership transfer |
| ZChannelDesignSystem | Channel appearance and design helpers |
| ZChannelExternal | External feature entry points |
| ZChannelExternalApi | External API integration |
| ZChannelObjC | Objective-C bridges |

This bundle is maintained in the separate `zchannel-skill` repository. Use
the installed copies and their companion resources, rather than assuming a
module-local skill directory exists. Install all four through `npx skills add`
as documented in the bundle README. Preserve any existing module adapter links
unless the user explicitly requests migrating them.

Resolve the checkout root with git rev-parse --show-toplevel. Repository paths
below are relative to that root. Read docs/MODULE_MAP.md, the root AGENTS.md,
and applicable module AGENTS.md files. Confirm ownership and group membership
from the module's ZMODULE rather than inferring it from the ZCH prefix.

Keep source searches within these nine modules, starting with the owner and
expanding to relevant family modules. Use `zvideo-discovery/scripts/zrg.sh` in the installed skill bundle for recursive source
searches; it accepts only paths under these nine modules and rejects paths that
resolve outside their module. Pass the owner module's relevant source directory
first, then add another family module only when evidence points there. Do not
run repository-wide `rg`, `grep`, or equivalent source searches. Read-only
repository guidance and build metadata may supply context and can be read
directly. Identify any compatibility question requiring an outside-family
caller or contract as a coverage gap; keep the requested work inside the family.
Discovery preserves app source; its helpers may install scoped tools or refresh
their module-local data.

Stop once verified declarations and relevant callers answer the question. If a
focused query cannot establish a needed contract, report the gap and the
smallest next scope that could resolve it; do not widen to all nine modules or
the repository just to compensate for missing evidence.

Example, run from the checkout root:

```sh
"$ZVIDEO_SKILLS/zvideo-discovery/scripts/zrg.sh" \
  'ZCHPlayerController' modules/ZChannelVideoPlayer/Sources
```

## Find evidence before proposing reuse

1. Locate the behavior's entry point and state owner. Follow the relevant path
   through view/controller, presenter, data handler, model or player handler.
2. Ensure one initial module-local CodeGraph `explore` query has run for the
   owning module during this task. If a prior skill already ran it, reuse that
   output; otherwise run it. The command installs CodeGraph if absent and
   refreshes the named module's index. Do not repeat a successful query while
   the source is unchanged. Refresh that module only if relevant source changed
   or the earlier result became stale, and state why. Query another family
   module only when a graph result, declaration, import or caller points there.
   Confirm candidates and cross-module references with `zvideo-discovery/scripts/zrg.sh` in the installed skill bundle,
   starting with the owner module. Inspect Sources and Tests separately; a Tests
   directory does not establish a ZBuck test target.
3. Read candidate implementations and their actual use sites. Trace startup,
   reset, cancellation, interruption and ownership-transfer paths when relevant.
   For delegate or routing reuse, compare implementation behavior, not just
   method names: preserve guards, logging context, side effects, fallback
   lookup, completion behavior and current-item checks. For refactors, trace
   behavior-relevant callers and event sources, including events that do not
   originate from a single owning object. For every symbol used to support a
   reuse recommendation or architecture claim, verify its declaration and at
   least one relevant caller or consumer. Check the concrete type and how its
   value is used; a name alone does not establish that it carries the state or
   behavior the proposal needs. Mark unverified semantics as an assumption or
   coverage gap, not as current behavior.
4. Compare contract, visibility, dependency direction, state ownership, queue
   and lifecycle requirements. ZChannelCommon must remain foundational, without
   dependencies on other ZChannel modules.
5. For feature, extension, architecture or refactor plans, apply the
   technical-plan standard in the ZVideo adapter: roughly 80% technical design
   and 20% business framing. Keep the user outcome, behavior and acceptance
   criteria concise;
   spend most of the plan on source-backed current behavior, ownership and
   callers, reuse candidates, proposed contracts/state/data flow, module and
   file boundaries, relevant lifecycle/failure/concurrency/persistence/API
   concerns, implementation order and verification. Use repository paths and
   line references. Separate observed behavior from proposals, and mark
   assumptions and unresolved gaps instead of filling them with guesses.

Use these as starting points, then verify their current contracts:

| Concern | Candidates and location |
|---|---|
| Playback contracts and state | ZChannelVideoPlayer: ZCHPlayerController, ZCHPlayerControllerActionable, ZCHPlayerAudioController, ZCHFeaturePlayerController, ZCHPlayerControllerState |
| Playback model and options | ZChannelVideoPlayer: ZCHAbstractPlayerItem, ZCHPlayerItem, ZCHPlayerOptions, ZCHPlaySession, ZCHPlaybackState |
| Feed state and cell behavior | ZChannelFeatures: ZCHFeedVideoItemState, ZCHFeedItemVisibilityInterruption, ZCHFeedVideoItemUIConfiguration, ZCHFeedBaseCell, ZCHFeedCellLayoutContext |
| Shared cell model | ZChannelCommon: ZCHBaseCellViewModel |
| Dependency wiring | ZChannel: ZCHBridge; ZChannelFeatures: ZCHFeaturesDI |
| Authenticated requests | ZChannel: ZCHNetworkAuthenDecorator.createOnZaloDispatcher() |
| Cache and configuration | ZChannel: ZCHCacheManager, ZCHConfigHelper |

## CodeGraph

Use [colbymchenry/codegraph](https://github.com/colbymchenry/codegraph)
through this Skill's `scripts/codegraph.sh` from the checkout root. Start with
one focused `explore` query for the owning module unless a successful query for
that module already exists in this task; reuse that result. Rerun only if the
relevant source changed or the result became stale, and record why:

```sh
"$ZVIDEO_SKILLS/zvideo-discovery/scripts/codegraph.sh" explore ZChannelVideoPlayer 'ZCHPlayerController'
```

`explore` verifies the pinned v1.6.2 binary, installs or repairs it if absent
or mismatched, then syncs only the named module before querying. Installation
and per-module sync/query are serialized for concurrent workers. The wrapper
fixes the target path so query text cannot redirect CodeGraph to another module.
Avoid a separate `ensure` plus `prepare` plus `explore` sequence; it repeats
setup and index refresh work.
The helper downloads the official tagged installer and sets
`CODEGRAPH_INSTALL_DIR`, `CODEGRAPH_BIN_DIR` and `TMPDIR` under the user's
`ZVIDEO_AGENT_CACHE_DIR/codegraph` directory. Cache precedence is
`ZVIDEO_AGENT_CACHE_DIR` when set, then `XDG_CACHE_HOME/zvideo-agent-tools` when
`XDG_CACHE_HOME` is set on any platform, then `~/Library/Caches/ZVideoAgentTools`
on macOS or `~/.cache/zvideo-agent-tools` on Linux. The cache must remain outside
the repository so ZBuck cannot scan the installed bundle. It does not install
agent/MCP settings.
Use `prepare-all` only when the task genuinely needs graph data for the whole
family; do not initialize all nine indexes for an owner-module task.

Each module has its own `.codegraph` data directory inside that module. Query
the owner first, then relevant peer modules. Separate indexes cannot provide
cross-module call edges; use `zvideo-discovery/scripts/zrg.sh` in the installed skill bundle to check cross-module callers and
conformers. Verify important graph results against current source. If the
installer or index fails, report it and continue with `zvideo-discovery/scripts/zrg.sh` in the installed skill bundle. When an
index does not exist, the helper refuses initialization if CodeGraph would
disable its watcher and may install a Git hook outside the family. An existing
index can still be synced and queried with `CODEGRAPH_NO_WATCH=1`.

For plan-only feature, extension, refactor or architecture requests, continue with
[zvideo-technical-planning](../zvideo-technical-planning/SKILL.md). For requested
code changes, continue with [zvideo-implementation](../zvideo-implementation/SKILL.md).
For an explicit review request, use the repository's required zcode-review-ios
or zmr-review-ios workflow, according to the supplied reference.
