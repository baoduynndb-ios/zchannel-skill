# Checkout decision storage

Read the bundled [decisions.md](decisions.md) for standing workflow rules,
record format and responsibility taxonomy. It is a distribution seed, not a
mutable task log. Never save task history in an installed skill directory.

Resolve the target ZaloApp checkout from the current working directory with
`git rev-parse --show-toplevel`, or use the explicit absolute `ZVIDEO_REPO_ROOT`.
Use this checkout's decision store:

1. If `modules/ZChannel/.agents/skills/zvideo-technical-planning/references/decisions.md`
   already exists as a regular file in this checkout, use it to preserve existing
   records. Resolve it first: a link into a global installed bundle is not a
   checkout store.
2. Otherwise use `.agents/zvideo/decisions.md` under the checkout root. If it does
   not exist, read the bundled seed during planning. Create the checkout file
   from the seed only when a completed implementation has an accepted decision
   to save, or the user explicitly requests a standing-rule update.

Before writing, verify that the store's resolved path is inside the target
checkout and outside the resolved installed skill directories. Re-read it to
preserve concurrent edits. Do not overwrite an existing store with the seed.
Keep task decisions in chat until the relevant code is complete and its actual
verification outcome or limitation is known, following [grilling.md](grilling.md).
If the store is unavailable or conflicts with local instructions, report the
limitation and keep the draft in chat.

References to “decision memory” or saving `decisions.md` in this bundle mean
the selected checkout store. Relative Markdown links to the bundled seed remain
useful for its schema and standing defaults; they do not authorize editing it.
