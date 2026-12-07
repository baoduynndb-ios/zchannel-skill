---
name: zvideo-technical-planning
description: >-
  Survey Vertical/ZVideo source and produce a complete, consistently structured
  inline business and technical plan. For every plan, use module-local
  CodeGraph and the relevant Superpowers planning workflow, ask questions with
  recommended answers, and reuse confirmed planning decisions. Add Graphify
  when architecture or dependency analysis needs graph traversal. Use for feature,
  extension, architecture and refactor plans within the nine ZChannel modules;
  exclude ZVideoFeedUI and unrelated product areas. Use zvideo-implementation
  when code changes are requested.
---

# ZVideo Technical Planning

## Installed locations

Resolve the loaded `SKILL.md` to its real path and set `ZVIDEO_SKILLS` to the
absolute directory containing the four installed `zvideo-*` skill folders.
Use that directory for bundled helpers and companion skills; keep the working
directory inside the target ZaloApp checkout. Helpers find that checkout through
`git rev-parse --show-toplevel`, or an explicit absolute `ZVIDEO_REPO_ROOT`.
Never infer the app checkout from the installation directory.

Before reading or saving task decisions, follow
[checkout decision storage](references/memory.md).
The bundled `references/decisions.md` is a seed; task decisions belong to the
selected checkout memory, never the installed bundle. Install all four skills
together so companion references resolve.


Use this Skill for codebase surveys and plan-only feature, extension,
behavior-preserving refactor or architecture requests within the Vertical/ZVideo
module family. Reply in the language of the user's prompt.
The user should be able to understand the business outcome, architecture and
file scope from the answer itself. If the user also requests implementation,
continue with [zvideo-implementation](../zvideo-implementation/SKILL.md) after
presenting the plan.

For every plan-only feature, extension, refactor or architecture request, run
the mandatory CodeGraph and Superpowers workflow below. Use the full output
template for a complete plan. Do not skip a required tool or evidence step to
make the response shorter; when the user explicitly requests a concise answer
or a different format, honor that request and keep only the relevant source
evidence, proposed behavior, assumptions and verification details.

## Resolve and remember planning decisions

Before brainstorming or asking planning questions, read
[the grilling workflow](references/grilling.md) and
[decision memory](references/decisions.md). Reuse those reads within the task
unless the files change. Look for applicable saved decisions before asking
again; check their scope and conditions against the current request and source.
Source-only discoveries are evidence, not user-approved requirements.

Every question to the user, including questions from Superpowers brainstorming,
must include a concrete recommended answer and a short reason. Use grilling to
resolve material choices from the source-grounded options before applying
`writing-plans`; do not run a second interview for choices already settled in
brainstorming or the current chat.

Handle questions, answers, brainstorming and the evolving plan in the current
chat as a temporary draft, using the language of the user's prompt. Do not
create per-task planning files unless explicitly requested. Do not persist task
decisions during planning or while implementation is in progress. When the user
chooses to implement the plan, keep accepted question-and-answer decisions in
chat. Only after the relevant code is complete and verification outcome or
limitation is known, save decisions reflected in the code to the checkout's
decision store selected by `references/memory.md`, with their implementation
outcome and verification.
Plans set aside or abandoned before completion create no task records. Keep
unaccepted recommendations, assumptions and deferrals in chat. Write saved
decision content in professional English, preserving meaning, scope and
certainty. Follow the grilling workflow and do not add another approval gate for
clearly accepted answers.

## Scope and survey ZVideo's existing implementation

Keep proposed code changes within these nine peer modules under `modules/`:
ZChannel, ZChannelCommon, ZChannelDomain, ZChannelFeatures,
ZChannelVideoPlayer, ZChannelDesignSystem, ZChannelExternal,
ZChannelExternalApi and ZChannelObjC. Do not include ZVideoFeedUI. If a required
contract crosses the family boundary, identify it as an external dependency or
coverage gap; do not propose changes outside the nine modules.

- Read the repository `AGENTS.md`, `docs/MODULE_MAP.md`, and the closest
  module-level `AGENTS.md` before tracing code. Confirm ownership and boundaries
  from the relevant `ZMODULE` files.
- Identify the relevant family modules and trace the real call path across UI
  or coordinator, domain or use case, repository, storage, network, startup and
  lifecycle boundaries as applicable. Follow an external dependency only when
  the in-scope flow crosses it; do not survey ZVideoFeedUI.
- Inspect actual model types, protocols, callers, retry/checkpoint behavior,
  cleanup and startup ordering when they constrain the design.
- Follow [zvideo-discovery](../zvideo-discovery/SKILL.md) for scoped source
  discovery. Ensure one initial focused CodeGraph query has run in the owning
  module during this task; reuse a successful query from discovery instead of
  repeating it while source is unchanged. Refresh only if relevant source
  changes or evidence becomes stale, and record why. Verify important graph
  claims against source and targeted searches. Expand only when evidence points
  to another family module; do not prepare all modules.
- Follow the [ZVideo Superpowers adapter](../zvideo-implementation/references/superpowers-zvideo.md)
  and load the required pinned workflows through the installed skill helper;
  its upstream bundle and temporary files stay in the user's
  cache outside the repository.
  Reuse workflows and discovery already completed in this task; do not repeat
  installation, indexing or loads that have already succeeded.
- Cite concrete repository paths and symbols. For every design-relevant API or
  state value, trace its declaration and concrete type through a producer or
  caller to a relevant consumer. Verify what the value represents and who owns
  it; a CodeGraph result or a suggestive name locates a symbol but does not
  establish its semantics. Separate **current behavior verified in code**,
  **proposed behavior**, and **unknowns requiring validation**. Do not invent a
  type or path; mark a suggested location as a candidate when it has not been
  confirmed.

Present the plan in the current conversation. Do not create per-task planning
files, other design documents, specifications, progress ledgers or
`docs/superpowers` directories unless explicitly requested. Keep unconfirmed
proposals out of the decision memory. Keep accepted task decisions in chat until
the relevant implementation is complete and its verification outcome or
limitation is known; then record only decisions reflected in the code. Plans
set aside or abandoned before completion create no task records. Keep the
reusable ZChannel responsibility taxonomy as organizational metadata so future
decisions can use the same area groupings.

## Mandatory planning tools

For every plan-only feature, extension, refactor or architecture request, use
both tools; mentioning them without running/loading them does not count.

1. Ensure the Superpowers bootstrap and `brainstorming` have been loaded and
   applied once for this plan. Discovery loads `brainstorming` after CodeGraph
   and source inspection; if it has not already done so, load it before
   `writing-plans`. Apply brainstorming to source-grounded options and tradeoffs
   for every plan, including refactors, without violating stated behavior
   invariants. Apply the shared grilling workflow to open material choices and
   resolve their answers in the current chat before finalizing dependent
   design. Load and apply `writing-plans` for every plan. Reuse successful
   loads rather than loading any workflow twice. Use the helper from the
   checkout root; its pinned bundle and temporary data live in the user's cache
   outside the repository:

   ```sh
   # Run only workflows not already loaded successfully in this task, in this order.
   python3 "$ZVIDEO_SKILLS/zvideo-implementation/scripts/superpowers.py" load using-superpowers
   python3 "$ZVIDEO_SKILLS/zvideo-implementation/scripts/superpowers.py" load brainstorming
   python3 "$ZVIDEO_SKILLS/zvideo-implementation/scripts/superpowers.py" load writing-plans
   ```

   Apply the adapter before upstream guidance. Reuse successful loads from this
   task; never claim a workflow was used unless its helper output was read and
   applied.
2. Ensure one initial focused CodeGraph `explore` query has run for the owning
   module across discovery, planning and implementation in this task. If
   discovery already ran it successfully, reuse that output while source is
   unchanged. Run the installed wrapper only if no successful query exists,
   or refresh when relevant source changes or evidence becomes stale; state the
   reason. The wrapper installs the pinned CodeGraph version when needed and
   refreshes only that module's index:

   ```sh
   "$ZVIDEO_SKILLS/zvideo-discovery/scripts/codegraph.sh" explore <OwnerModule> '<symbol or behavior query>'
   ```

   Select `<OwnerModule>` from the nine-module family based on source ownership;
   for a new capability, first locate the nearest integration point. Reuse the
   result and confirm relevant definitions/callers in source. Run another query
   only if evidence identifies a second owning module. Do not run `ensure`,
   `prepare` and `explore` as separate setup steps.
3. If either helper fails or a documented safety guard prevents its operation,
   report the exact failure in `Scope and Verification`, continue with scoped
   source inspection where possible, and do not claim the tool was used. Never
   bypass the helper's installation or scope guards.

Under `Scope and Verification`, include these two auditable lines in a full
plan. For a concise answer, retain them as short inline labels:

- `CodeGraph:` owner module; exact query; one relevant result (symbol/path or
  call edge) that informed the plan and was checked against source. If refreshed,
  state why. An install or version check alone is not evidence that CodeGraph
  was queried.
- `Superpowers:` workflows actually loaded and applied (`using-superpowers`,
  `writing-plans`, and `brainstorming` when applicable).

If a helper fails, replace its success line with the failed command/workflow and
the reported error. Never claim a tool was used based only on intended use or
installation.

## Select Graphify when the plan needs relationship analysis

Apply [zvideo-graphify](../zvideo-graphify/SKILL.md#choose-the-tool) automatically
when the plan needs a map or a path through several components to decide
architecture, dependency boundaries or an integration flow, and focused
discovery has not already answered that relationship question. An explicit
graph/map/path request also selects it. The user need not name Graphify.
Routine symbol/caller lookups keep the CodeGraph/source workflow above.

Follow the companion's graph reuse and freshness rules: start with the owner
module, reuse applicable discovery results, and build only missing or stale
graphs needed for the question. Check important edges against source and
trace cross-module boundaries with scoped source/CodeGraph; separate module
graphs do not establish a complete cross-module path. Generated HTML/report
artifacts stay in the tool cache and do not create planning files in the repo.

If Graphify was used or attempted, add a `Graphify:` line to `Scope and
Verification` with the module, actual or reused query/result (or failed command),
reuse or rebuild reason, source freshness and parse/coverage limits. Link
generated HTML when it exists.
Carry that evidence and the cache paths into implementation or worker briefs
so the next stage can reuse it. Report failures and use scoped source fallback
as described by the companion; Graphify supplements the mandatory tools above.

## Cover Business and Technical design

Present both dimensions. Default to roughly 80% technical design and 20%
business framing; this describes emphasis, not a word-count quota. Keep the
business view concise and let code-backed technical analysis make up most of the
plan. Separate observed behavior from proposed product behavior and assumptions.

- **Business:** state the user problem and outcome, observable behavior,
  applicable business rules, acceptance criteria and focused scenarios. For a
  behavior-preserving refactor, state the business behavior and invariants that
  must remain unchanged. Derive requirements from the prompt and available
  product context; mark missing decisions instead of inventing them.
- **Technical:** describe the current implementation with concrete modules,
  files, symbols and caller references. Identify ownership, reusable APIs,
  alternatives considered and why reuse or extension is unsuitable. Propose
  responsibilities, data/control flow, state ownership, interfaces,
  dependencies and the exact files or modules expected to change. Choose reuse
  or new abstractions based on responsibility, lifecycle and dependency
  boundaries; minimizing the number of classes or enums is not a goal.
- **Execution:** order implementation steps according to their dependencies and
  the technical decisions. Tie the steps to the business outcome, then list
  focused validation scenarios, unresolved risks and assumptions.

For larger work, make the relevant persistence and API contracts, state
transitions, recoverability, idempotency and failure paths concrete. Cover only
concerns that affect the feature, including:

- State ownership, persistence format, media lifetime, atomicity, versioning
  and cleanup.
- State transitions and the precise point data becomes recoverable after
  process termination.
- Upload checkpoints, retry/resume behavior, partial success and duplicate
  prevention/idempotency.
- Auth/session and app-startup ordering for restoration.
- Background execution and OS/SDK constraints; label proprietary or external
  behavior that cannot be verified in source.
- Failure paths and user-visible recovery actions.

For asynchronous workflows, show what is persisted before and after each
remotely visible action. Call out backend or platform dependencies explicitly.

## Common inline plan template

Use the same nine headings in the same order by default for a complete plan.
When the user explicitly asks for a shorter answer or another format, honor that
request instead of forcing all headings; preserve the source-backed current
behavior, proposed behavior, material assumptions and verification in the
requested shape. For a full plan, never merge, rename, reorder or omit headings;
state briefly under a heading when it does not apply. Use these exact labels
for English responses. For other response languages, translate them consistently
and preserve the structure and meaning. If the user has established preferred
translations in the conversation, reuse those exact labels.

1. `## Goal` — requested outcome, scope and business rules.
2. `## Current State` — source-backed owners, callers, behavior and contracts.
3. `### Current Flow` — current call/data flow, or the current gap for a new
   capability.
4. `## Proposed Design` — business acceptance criteria and technical design,
   including ownership, dependencies and reuse decisions.
5. `### Behavior to Preserve` — existing invariants. For a new capability,
   state compatibility constraints or explicitly say there is no legacy
   behavior to preserve.
6. `### Proposed Flow` — planned components, calls and relevant
   success/failure paths. Include the combined Mermaid flowchart when a diagram
   adds clarity or the user requests one.
7. `## Planned File Changes` — Add / Modify / Delete table with exact paths,
   responsibilities, callers and reasons.
8. `## Implementation Order` — implementation steps ordered by dependency.
9. `## Scope and Verification` — affected modules, verified targets, risks,
   assumptions and planned or completed checks; cite applicable decision IDs
   when they materially determine the design.

For full plans, keep these headings and their order stable across prompts.
Source evidence determines the content and depth; conditional details belong
under the relevant heading and must not replace this common outline.

Before sending a full plan, check all nine headings are present and in order,
the file table covers Add / Modify / Delete (including explicit none where
empty), the unified Current/Proposed Mermaid chart is present when a flowchart
is appropriate, and actual CodeGraph and Superpowers use is recorded. For a
concise or format-specific answer, check that it honors the requested shape and
still distinguishes verified behavior from proposal and unknowns. If the user
explicitly excludes a diagram, omit it.

## Adapt analysis to the requested work type

Classify the prompt as a new capability, an extension, a behavior-preserving
refactor, or a combination. Apply only the relevant checks:

- **New capability:** identify the nearest existing owner and integration
  points; define the new behavior, state, contracts and failure paths.
- **Extension:** trace current callers and contracts; show how the new behavior
  fits without unintentionally changing existing callers or stored data.
- **Refactor:** establish current behavior and ownership first. State which
  observable behavior must remain unchanged; map state, APIs, tracking,
  navigation and UI responsibilities only where they exist in the code.
  Compare reused interfaces by implementation and preserve relevant guards,
  side effects, fallback behavior, callback order and error handling.
- **Combined feature and refactor:** separate the user-visible capability from
  internal restructuring, then order the work so the new behavior and the
  preserved behavior can each be reviewed.

For every task type, prefer existing dependencies and contracts when their
responsibilities fit. Extend an interface only when source evidence shows the
current contract cannot express the required behavior. Respect module
dependency direction and keep feature-specific behavior in its owning layer.

## Represent flows at the right level

For a complete plan with a multi-step flow that benefits from a diagram, use one
Mermaid flowchart containing both the current and proposed flows. Keep the
`Current Flow` and `Proposed Flow` sections in a full plan, and place the
combined flowchart under `Proposed Flow`. If the user explicitly asks to omit a
diagram, or a diagram would add no clarity, honor that and summarize the flow in
text as needed. When a diagram is requested, it must be displayed as a rendered
flowchart; a raw Mermaid source block is not a completed diagram. Use the fenced
`mermaid` format expected by the chat renderer, then correct the source if the
result appears as code.

- Start the fenced code block with the Mermaid language tag and use `flowchart LR`
  as its first diagram line. Add clearly labeled `Current` and `Proposed`
  subgraphs. Each subgraph must contain the source-backed nodes and directed
  edges for its flow; neither may be empty. Keep each flow readable left-to-right;
  use top-to-bottom direction within a subgraph only when it improves clarity.
- Use conservative Mermaid flowchart syntax and simple ASCII identifiers. Declare
  titled subgraphs with a space between the ID and title brackets, for example
  `subgraph current [Current]` and `subgraph proposed [Proposed]`. Put localized
  text and punctuation in the title or node label, not in identifiers. Close each
  subgraph with `end`.
- Check that the exact Mermaid source parses with an available renderer or
  validator. If the host still displays source after parsing succeeds, use an
  available rendered flowchart output; never describe a visible source block as
  a rendered diagram.
- Keep a short textual summary under `Current Flow`, then a short proposed-flow
  summary and the combined chart under `Proposed Flow`. Do not create separate
  diagrams under these headings.
- Reuse consistent node names across both subgraphs so changed ownership and
  routes compare easily. Show only relevant components; never invent boxes to
  fill space.
- Use concise node labels, label arrows only when the relationship needs
  clarification, and minimize crossing edges. Preserve source symbol spelling
  for concrete types and APIs.
- Show important guards, decision points and failure paths when they affect the
  behavior or implementation order. Use distinct node shapes for decisions
  where useful; do not add decorative styling or generic components.
- For a new capability, show the current gap or nearest existing entry point in
  the `Current` subgraph and the new path in `Proposed`.
- Keep the exact component names, call direction and any detail that would make
  the diagram crowded in a short adjacent text description.

Do not use ImageGen or create a separate image for flow diagrams. Do not add a
second flowchart elsewhere in the plan.

## List every planned file

Include an **Add / Modify / Delete** table. For each file, show:

- Verified absolute or repository-relative path; if undecided, show the
  module/directory and mark the path as a candidate.
- The specific responsibility it owns.
- Which component calls or reads it and where it appears in the proposed flow.
- Why it needs to be added, or which existing behavior changes if modified.

Do not hide file scope behind phrases like “add a manager” or “update upload.”
If no new file is needed, state that and name the existing types that will own
the change. Keep new files consistent with the module boundaries and naming
conventions already in ZVideo. Do not list files outside the nine-module family
as planned changes.

## Finish with an actionable plan

At discovery start, note existing staged and unstaged changes. If unrelated
branch work affects `affected-modules.sh` output, distinguish branch-wide
impact from the requested change's file scope; do not attribute pre-existing
skill/setup changes to the feature or refactor. For a shared family contract,
include transitive dependers when relevant and identify test targets from the
current `ZMODULE` declarations.

Order implementation steps according to the proposed flow's dependencies. List
focused acceptance scenarios and relevant ZVideo modules or targets only when
verified. Respect repository build/test guidance; describe verification in the
plan, but do not run builds or tests for a plan-only request. Do not implement
unless the user requested implementation too. Ask only when a missing product
or architecture decision materially changes a sound design; always provide a
recommended answer. Reuse applicable confirmed decisions first. For minor open
details, state a bounded assumption and continue without saving it as a confirmed
answer. Keep unresolved material choices visible rather than presenting their
dependent design as settled.
