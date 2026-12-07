---
name: zvideo-graphify
description: >
  Build and query a local Graphify knowledge graph or interactive architecture
  map for the nine ZChannel modules in Zalo iOS. Use for requested Graphify
  maps or paths, and during ZVideo planning or implementation when architecture,
  dependency or multi-component flow analysis needs graph traversal beyond a
  focused symbol lookup. Complements the CodeGraph discovery workflows.
---

# ZVideo Graphify

Resolve this skill to its real installed path. Set `GRAPHIFY_HELPER` to its
`scripts/graphify.py`; run from the target ZaloApp checkout, or set the absolute
`ZVIDEO_REPO_ROOT`. Install the complete ZChannel bundle so setup can find the
shared bootstrap.

## Choose the tool

Keep CodeGraph as the default for symbol, caller and ownership discovery in
`zvideo-discovery`. Select Graphify from the task's analysis needs; the user
does not need to name Graphify or invoke this skill manually.

| Analysis need | Tool choice |
| --- | --- |
| A focused declaration, caller, owner or small local fix | CodeGraph and scoped source reads; no additional Graphify build |
| A requested graph/map/path, or an architecture, dependency or multi-component flow question that needs graph traversal and is not already answered by focused discovery | Apply this Graphify companion to the relevant module and query the relationship |

During planning or implementation, keep that skill as the parent workflow;
its required CodeGraph and Superpowers steps still apply. Reuse a sufficient
result already gathered in this task rather than running both tools again
for the same answer.
Graph results locate relationships; verify design- or behavior-relevant claims
against current declarations and use sites.

The helper uses Graphify `0.9.127` (`graphifyy` on PyPI) in a private virtual
environment. It runs the pinned command dispatcher directly, avoiding the
upstream CLI's automatic refresh of other installed agent skills. Do not run
`graphify install`, agent installers or hook registration as part of this
workflow: those can change agent instructions and compete with CodeGraph.

## Reuse graphs between planning and implementation

Use `location MODULE` to resolve the graph's real cache paths. Reuse a graph
and relevant query results from discovery or planning when they cover the
current question and checkout, and no relevant source has changed since they
were built. A transition to implementation or a worker handoff alone is not a
reason to rebuild. A file's existence, a tool version or a successful `check`
does not establish source freshness.

If the graph is missing, relevant source changed, or freshness cannot be
established, run `build MODULE` before the next graph query. Include uncommitted
edits when deciding whether results are stale. After editing relevant code,
treat the earlier graph/results as stale; rebuild only when another query or an
updated map is needed. Do not rebuild after every edit or refresh all nine
modules. Keep artifacts outside the checkout through the bundled helper.

When passing graph evidence to a worker, include the checkout and module,
absolute helper/skill and graph paths, build/reuse state and source freshness,
exact queries and relevant results, source references, and any parse warnings
or coverage gaps. Workers reuse this evidence while it remains applicable;
a graph from another checkout is not interchangeable.

When Graphify contributes to a plan or implementation report, identify the
module, query and result that informed it, whether the graph was reused or
rebuilt and why, and any freshness or parse limitations. Link the HTML when
it was generated and still exists; `location` alone does not create it. A build
or version check alone is not evidence of a relationship query. On helper
failure, report the command and error, continue with scoped CodeGraph/source
inspection where possible, and leave unanswered graph requests or coverage
gaps explicit. Graphify does not replace affected-module analysis or tests.

## Build one owner module

```sh
python3 "$GRAPHIFY_HELPER" check
python3 "$GRAPHIFY_HELPER" build ZChannelVideoPlayer
python3 "$GRAPHIFY_HELPER" location ZChannelVideoPlayer
```

`build` prepares a missing runtime automatically, then runs code-only local
AST extraction and `cluster-only --no-label` for the report and HTML. It
excludes `.codegraph`, generated folders and build output.
No model key or semantic API is needed. Graphs, HTML and extraction caches live
under the user tool cache, keyed by checkout and module, outside the app repo.
CodeGraph's module-local index is separate. `location` prints the graph, HTML
and report paths without creating them; link the HTML when the user wants a
visual artifact. Use `build MODULE --force` for a full AST rescan.

Choose the owner module from ZChannel, ZChannelCommon, ZChannelDomain,
ZChannelFeatures, ZChannelVideoPlayer, ZChannelDesignSystem, ZChannelExternal,
ZChannelExternalApi or ZChannelObjC. Start there and build another peer only
when the question needs it. Each graph covers one module; a missing cross-module
edge does not prove there is no dependency. Trace peers with scoped CodeGraph
and source reads rather than claiming a complete app-wide graph.

## Query and validate

```sh
python3 "$GRAPHIFY_HELPER" query ZChannelVideoPlayer 'Player playback' --budget 3000
python3 "$GRAPHIFY_HELPER" path ZChannelVideoPlayer 'Player' 'Controller'
python3 "$GRAPHIFY_HELPER" explain ZChannelVideoPlayer 'Player'
```

Use symbol names or labels found in the graph for queries; Graphify's local
matcher does not translate Vietnamese questions or supply semantic synonyms.
Queries require an existing graph and do not silently rebuild it. Apply the
freshness rules above before querying after relevant source changes. Cite
`source_file` / `source_location`, resolving paths relative to the selected
module, and confirm behavior in source. AST edges do
not establish runtime dispatch, threading or lifecycle semantics in Swift/ObjC.

`check` is read-only, including when the runtime is missing. `ensure` installs
the runtime without indexing source. Both setup entrypoints run it during
normal bundle setup. Use the same `ZVIDEO_AGENT_CACHE_DIR` as the other tools
when selecting a custom cache. Missing supported Python is installed through
Homebrew on macOS; other platforms require Python 3.11.5–3.14 on PATH or in
`ZVIDEO_GRAPHIFY_PYTHON`.

Upstream: [Graphify](https://github.com/Graphify-Labs/graphify).
This is a scoped adapter; document/media extraction and upstream global hooks
are outside this workflow.
