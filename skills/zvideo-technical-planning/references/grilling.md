# Grilling and decision memory

Use this workflow during ZVideo planning, including planning within an
implementation request. It complements source discovery and Superpowers
brainstorming; it does not start another interview or repeat completed work.
The interview model is adapted from Matt Pocock's
[grilling](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md).
No upstream skill installation is required.

## Establish what remains undecided

Follow [checkout decision storage](memory.md), then read the bundled
[decision schema and defaults](decisions.md) and any existing checkout records
before asking questions. All writes below target that checkout store. Reuse saved decisions
only when their scope and conditions match. Mention the relevant ID when a saved
decision materially shapes the plan. A stored requirement says what was agreed,
not what the current source already implements; verify source claims through
discovery.

## Keep planning in the current chat

Use the current conversation as the working draft for brainstorming, questions,
answers and the evolving plan. Whenever the user answers a decision question or
selects an option, reflect the question, recommendation and user's answer in chat
as a draft for a possible implementation record. Keep unanswered recommendations,
assumptions, factual discoveries and deferrals distinct from accepted answers.
Do not create a separate per-task planning file unless the user explicitly asks
for one. While planning, keep task-specific decisions out of `decisions.md` and
other persistent files. For plan-only requests, keep the result in chat and
leave task decisions out of the decision memory.

Separate unknowns into facts the agent can investigate, choices requiring the
user's judgment, and minor implementation details the agent can propose. Read
available source and context for facts instead of asking the user to look them
up. When a fact is unavailable, state the evidence gap rather than inventing an
answer. Continue independent discovery while a dependent choice is pending.

Start with choices that change observable behavior, acceptance criteria, module
or state ownership, public contracts, persistence, lifecycle, recovery or scope.
Skip dimensions unrelated to the requested change. When the user asks for deep
grilling, also challenge relevant assumptions with counterexamples, alternatives
and failure scenarios.

## Ask with a recommendation every time

Every user-facing question in this workflow, including clarification and
brainstorming questions, must include:

- A stable question ID within the conversation and the decision to make.
- A concrete recommended answer, clearly labeled, with a short reason and the
  main consequence or tradeoff. When prior memory supports it, cite its ID.
- Alternatives when they help the user choose. Mark the recommended option in
  a question UI and include its actual substance, not just an option label.

Use concise, professional, decision-oriented wording in the language of the
user's prompt. Make the choice and its consequences clear without unnecessary
jargon.

Recommend conditionally when evidence is incomplete, and explain the condition.
For a missing fact, recommend how to verify it or how to proceed pending that
verification; do not disguise a guessed fact as a recommended answer.

For example, a question may ask whether an interrupted upload must survive app
termination. Its recommendation should say which behavior to choose, why, and
that durable recovery entails persisted checkpoints and media cleanup rules.
Those are proposed requirements until the user accepts them.

Map choices by dependency. Ask independent questions together; prefer one to
three focused questions per round. A question that depends on an unanswered
choice belongs in a later round. Wait for the user's answer before treating a
recommendation as accepted or finalizing dependent design. Proceed with work
that does not depend on the answer.

An explicit acceptance is enough; do not request a second confirmation. Map a
short answer such as "yes" only when its referent is clear. With multiple open
questions, do not treat an ambiguous acknowledgment as agreement to all of them.
Ask a targeted clarification with the proposed interpretation as the recommended
answer. Silence and elapsed time do not accept a recommendation.

## Reflect answers in chat

After each answered round, briefly reflect the agreed result in the chat.
Consolidate the discussion without adding unstated requirements or rationale.
Keep recommendations, confirmed answers, assumptions and deferrals distinct.
Write saved decision records in professional English, regardless of the
conversation's language. Apply the editorial rules in [decisions.md](decisions.md)
when recording decisions; preserve intent, scope, conditions and certainty.
Editorial changes alone do not replace a decision or require renewed approval.
If ambiguity would change a decision's meaning, ask for clarification with a
recommended interpretation.

A current explicit user instruction takes precedence over older memory. Reuse a
saved answer only within matching scope and conditions. Do not broaden a
task-specific answer into a standing rule without the user's agreement. If a
new accepted answer replaces an existing decision, keep the replacement in the
chat draft while implementation is underway. Once code implements it and its
verification outcome is known, add the new record with the prior ID in
`Supersedes` and mark the old record `superseded`. If implementation is abandoned
before completion, do not add the replacement; retain the older implemented
record.

Update ZVP-0000 when the user changes the planning workflow itself. Maintain the
reusable ZChannel responsibility taxonomy in `decisions.md` as organizational
metadata; it does not claim that product behavior has been implemented. Store
task decisions under one primary responsibility area, name related areas for
cross-area contracts, and assign sequential ZVP IDs. Repetition alone does not
establish a broader architectural rule; ask with a recommendation before
recording a proposed scope as standing policy.

## Save decisions after implementation

When the user chooses to implement the plan just discussed, continue to keep the
question-and-answer decisions in the chat draft while the work is in progress.
A user's answer to a decision question or selected option counts as acceptance
unless they mark it tentative or deferred. A direct implementation request
establishes acceptance only for requirements it states or decisions the user
clearly selected. Do not save unanswered recommendations, assumptions or
deferred choices. Planning-only, brainstorming, exploratory, or abandoned tasks
do not create task records in `decisions.md`. Do not copy the full brainstorm,
transcript or implementation plan into the decision memory.

Only after the relevant code is complete and its actual verification outcome or
limitation is known, save decisions reflected in the implementation to
`decisions.md`. Record the question, recommendation, agreed answer, accepted
rationale, scope, confirmation source/date, implemented outcome, changed files
and verification using the file's schema. Allocate the ZVP ID at this point and
use status `implemented`. Do not create a record for a plan that was set aside or
an implementation abandoned before completion. Reuse implemented decisions only
within matching scope and conditions. Re-read `decisions.md` before changing it
to preserve concurrent edits. Never store credentials, sensitive personal data
or a raw transcript.

## Finish the planning round

Stop when the material decisions needed for an actionable plan are settled, or
the user has explicitly deferred them with a bounded assumption or follow-up.
Record a deferral as a deferral, not as acceptance of the underlying proposal.
Keep remaining uncertainty visible in the plan. Show the decision IDs used or
added where relevant to the design and verification.

Present the plan in chat. Reuse existing implementation authorization; do not
add a final design approval solely because the upstream interview does so. For
plan-only work, stop after the plan and leave task decisions out of the decision
memory. If the user requests implementation, keep decisions in the chat draft
until the code is complete; then save only decisions reflected in the code with
their implementation outcome and verification.
