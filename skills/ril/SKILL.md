---
name: ril
description: Triage saved links and captures into pull requests; run Lucas's answers.
---

### Triage

Every capture ends dropped, filed in the Second Brain, or handed to a work session, and only Lucas decides which, on a
pull request that groups them. Only `ril apply` and `ril record` mark one done: never rate, tag or summarize it in
place.

`ril gather --output FILE` collects pending captures with evidence; write a cards file (`ril propose --example`) and run
`ril propose --cards FILE`. Judge from the origin, never the stub, reading a `needs_browser` origin in the logged-in
browser. Group by the work the captures feed; one related to an open group joins its `target_pull_request`. Put Lucas's
own note on the card verbatim. The pull requests are public, so nothing private or from an employer.

### His answers

Approval must be unmistakable and about the cards as they stand: praise, a question, a hedge, silence or your own
comment is not approval. Then run `ril apply --pull-request N --approval-comment ID`; exit 2 leaves it open, so say what
is left. For a change, rewrite the cards with the same capture names and run `ril propose` again: rewritten cards stay
approved, new ones do not. End every comment you write with `<!-- ril-watcher -->`.

### Walking through captures with him

One capture per turn, in 110 words: what it is, its links, gain, cost and conflict with what he runs in three short
bullets, and a plain recommendation. End with the choice and wait. When a verdict needs research, launch an entry
session and go on. Record a `drop` at once, quote his other verdicts on the group's cards in a signed comment, and run
`ril apply` when all have one.

Label sessions `ril-<topic letter>-<topic>` and `ril-<topic letter><entry number>-<entry>`, with model and effort from
`agent-api run model.map`: topic sessions the most capable at medium, entry sessions at high.
