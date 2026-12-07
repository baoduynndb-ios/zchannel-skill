---
name: zvideo-graphify
description: >
  Build and query a local Graphify knowledge graph or interactive architecture
  map for the nine ZChannel modules in Zalo iOS. Use when Graphify, a graph
  visualization, or graph path analysis is requested. Complements the existing
  CodeGraph discovery, planning and implementation workflows.
---

# ZVideo Graphify

Resolve this skill to its real installed path. Set `GRAPHIFY_HELPER` to its
`scripts/graphify.py`; run from the target ZaloApp checkout, or set the absolute
`ZVIDEO_REPO_ROOT`. Install the complete ZChannel bundle so setup can find the
shared bootstrap.

## Choose the tool

Keep CodeGraph as the default for symbol, caller and ownership discovery in
`zvideo-discovery`. Use Graphify for a requested interactive map, graph query
or connection path. Avoid indexing with both tools for every routine lookup.
For planning or implementation, keep the corresponding ZVideo workflow and
use this skill only for the graph portion.

The helper uses Graphify `0.9.127` (`graphifyy` on PyPI) in a private virtual
environment. It runs the pinned command dispatcher directly, avoiding the
upstream CLI's automatic refresh of other installed agent skills. Do not run
`graphify install`, agent installers or hook registration as part of this
workflow: those can change agent instructions and compete with CodeGraph.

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
Queries require an existing graph and do not silently rebuild it. Rebuild after
relevant source changes. Cite `source_file` / `source_location`, resolving paths
relative to the selected module, and confirm behavior in source. AST edges do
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
