---
name: ril
description: Triage saved links and captures into pull requests; run Lucas's answers.
---

### Rules

Every capture ends dropped, filed in the Second Brain, or handed to a work session, and only Lucas decides which, on a
pull request that groups them. Only `ril apply` and `ril record` write the done marker: never rate, tag or summarize a
capture in place. `ril claim` answering `held` means another run owns it.

### Triage

`ril gather --output FILE` collects pending captures with evidence; write a cards file (`ril propose --example`) and run
`ril propose --cards FILE`. Judge from the origin, never the stub, reading a `needs_browser` origin in the logged-in
browser. Group by the work the captures feed. One related to an open group joins it through its `target_pull_request`;
one related to a closed group is a `drop` unless it adds something. Propose `drop` when it landed, is obsolete or
changes nothing Lucas runs, `file` with its MOC, tags and what to steal, `session` when it should move a system.

Cite only evidence you found. Lucas's note on a capture outranks your reading: put it on the card verbatim, with what
`second_brain_direction` says. The pull requests are public, so nothing private or from an employer.

### His answers

Approval must be unmistakable and about the cards as they stand: praise, a question, a hedge, silence and your own
comment are not approval, and an objection beats one. Then run `ril apply --pull-request N --approval-comment ID`; exit
2 leaves it open, so say what is left. Answer a question with a reply only. For a change, rewrite the cards with the
same capture names and run `ril propose` again: rewritten cards stay approved, new ones do not. End every comment you
write with `<!-- ril-watcher -->`.

### Walking through captures with him

Take one capture per turn, stating what the thing is, its links, gain, cost and conflict with what he runs in three
short bullets, and a plain recommendation, in 110 words. End with the choice and wait. When a verdict needs research,
launch an entry session and go on. Record a `drop` at once, and quote his words on the group's cards in a signed
comment; run `ril apply` when all have a verdict.

Label sessions `ril-<topic letter>-<topic>` and `ril-<topic letter><entry number>-<entry>`, with model and effort from
`agent-api run model.map`: topic sessions the most capable at medium, entry sessions at high.

### Watcher

When `ril probe` prints work, answer every waiting response, then gather and propose what is pending in one run. Exit if
it prints nothing or fails, leaving the checkout clean on its branch.
