# ZVideo planning decision memory

Seed for the checkout's ZVideo decision store, including its record schema,
standing planning workflow rule and ZChannel responsibility taxonomy. Follow
[checkout decision storage](memory.md) to find existing task records and select
the writable store. Never add task history to this installed seed. Maintain
the checkout store using [the grilling workflow](grilling.md). Keep task questions, answers,
brainstorming and plans in the current chat while planning and implementation
are in progress. Save task decisions here only after the relevant code is
complete and its verification outcome or limitation is known. Plans set aside
or abandoned before completion do not create task records.

## Language and editorial standards

Write all decision content in professional English, including questions,
recommendations, agreed answers, rationales and source summaries. Keep exact
identifiers such as symbols, paths, ticket keys and timezones unchanged.
Conversation with the user follows the language of their prompt.

- Rewrite conversational questions as clear, self-contained decision questions.
  Name the relevant behavior, component or scope instead of relying on pronouns
  or context from the chat.
- Rewrite recommendations as concrete proposed answers. Rewrite agreed answers
  as explicit decision statements, resolving acknowledgments such as "yes" to
  the proposal they clearly accept.
- Use concise, neutral wording and consistent terminology. Remove filler and
  correct grammar without adding requirements, rationale or technical claims.
- Preserve scope, exceptions, conditions, negation and certainty. Keep the
  distinction between a requirement, a preference, a proposal and a deferral.
- Summarize non-English source statements in English and label them as translated
  summaries; do not present edited translations as verbatim quotations.

Polishing or translating an existing record preserves its ID, status and
original confirmation date when the decision itself is unchanged. A substantive
change follows the replacement rules below. Clarify an ambiguous meaning before
recording it; include a recommended interpretation in that question.

## Record format and reuse

Use `ZVP-0000` for general planning workflow rules. Use stable IDs `ZVP-0001`
onward for implemented task decisions scoped to a responsibility area,
incrementing the highest issued area-decision number; never reuse an issued ID.
A confirmed workflow change updates ZVP-0000. Add a task decision only after
the user accepts it, requests implementation, the relevant code reflects it,
and its verification outcome or limitation is known. Each task decision contains:

- **Status:** implemented or superseded. `implemented` means the code reflects
  the decision and verification is recorded; `superseded` means an implemented
  replacement exists. Link a replacement when present.
- **Kind and scope:** standing area rule or task decision; name the relevant
  feature/ticket, modules and applicability conditions. A task answer stays
  task-specific unless the user explicitly makes it a shared rule.
- **Area:** one primary responsibility area from the taxonomy below, plus related
  areas when the decision crosses boundaries. Store it once under its primary
  area heading.
- **Question:** the decision that was asked or directly specified by the user.
- **Recommendation:** the answer proposed at the time, or "not separately
  proposed" for a direct user instruction.
- **Agreed answer:** the user's accepted choice, including exceptions or limits.
- **Rationale:** only a reason the user stated or explicitly accepted; otherwise
  say it was not provided.
- **Confirmed on and source:** date in the user's timezone and a retrievable
  ticket/document/chat reference when available; otherwise a concise English
  source summary and context, marked as translated when appropriate. Do not
  invent a source identifier or a verbatim quotation.
- **Implementation outcome:** briefly describe the behavior or technical choice
  actually implemented and the changed files or commit.
- **Verification:** record the actual verification result or limitation.
- **Supersedes:** an earlier ID when this is a replacement.

Reuse implemented records only within matching scope and conditions. Plans and
decisions still in progress remain in chat and are not reusable records.
Superseded records are history. Prefer the current explicit user request to an
older answer and preserve replacement history. Reuse an identical existing
answer instead of creating duplicates.

## Confirmed general rule

### ZVP-0000 — General ZVideo planning rules

- **Status:** confirmed.
- **Kind and scope:** standing workflow rule for ZVideo planning, including
  brainstorming, clarification and planning within implementation requests,
  across conversations and agents.
- **Question:** What standing rules should govern planning questions, chat
  language and persistent planning decisions?
- **Recommendation:** Group general workflow rules under ZVP-0000 and give each
  task-specific decision its own sequential ZVP ID.
- **Agreed answer:**
  1. Include a concrete recommended answer and a brief rationale with every
     user-facing planning question.
  2. Handle planning questions, recommendations, answers, brainstorming and
     plan revisions in the current chat as a temporary draft. Review relevant
     decisions before asking again. Do not create per-task planning files unless
     explicitly requested. Keep task decisions in chat throughout planning and
     implementation. After the code is complete and verification outcome or
     limitation is known, save only accepted question-and-answer decisions
     reflected in the code, with their outcome and verification. Direct answers
     and selected options count as accepted unless marked tentative or deferred.
     Plans set aside or abandoned before completion create no task records.
     Keep unanswered recommendations, assumptions and deferred choices in chat.
  3. Write every saved decision in concise, professional English. Edit questions,
     recommendations and answers for clarity while preserving the user's intent,
     scope, conditions and certainty.
  4. Conduct chat exchanges in the language of the user's prompt.
  5. Keep these standing rules together under ZVP-0000. Give task-specific
     or area-wide decisions distinct, sequential IDs starting at ZVP-0001.
  6. Organize ZChannel decisions by responsibility area so each area can hold
     its own decisions and name related areas for cross-area contracts. Keep the
     reusable taxonomy in this file as organizational metadata; it does not
     assert that a proposed behavior has been implemented. Keep unresolved
     questions and proposed plans in the current chat, not in this decision file.
- **Rationale:** Consistent planning should build on the user's confirmed
  preferences and decisions.
- **Confirmed on and source:** 2026-11-11, Asia/Ho_Chi_Minh; user clarifications
  in this conversation. Translated summary: Keep answered planning questions as
  a draft in chat. Do not save decisions when a plan is only being planned,
  selected for implementation, set aside or abandoned before completion. Save
  accepted question-and-answer decisions only after the relevant code is complete
  and verification outcome or limitation is known.

## ZChannel responsibility taxonomy

Use these eight areas to organize ZChannel decisions by responsibility. This is
a planning taxonomy, not a claim that the proposed responsibilities or boundaries
are already implemented. A responsibility area may span multiple ZBuck modules.
Keep separate decisions under their primary area and name related areas when a
contract crosses boundaries. Revise the taxonomy when the user changes it.

### A1 — ViewController and UI

Rendering, view lifecycle, user-visible feedback and UI actions.

### A2 — ViewModel and cell behavior

Per-item state, presentation data, interactions and view-model delegates.

### A3 — Presenter and screen orchestration

Screen state, data requests, view-model creation and coordination.

### A4 — List and DataHandler

Sections, pagination, insertion, removal, reindexing and list publication.

### A5 — Domain models and use cases

Content contracts, business operations and model ownership.

### A6 — Data access and infrastructure

Stores, network, auth, cache, database and configuration.

### A7 — Playback and media lifecycle

Player state, autoplay, interruption and media ownership.

### A8 — Navigation and integration

Routing, entry points, bridge wiring and external integrations.
