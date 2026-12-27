---
name: ril
description: Triage the ReadItLater capture inbox into grouped pull requests and execute Lucas's answer. Use for RIL, saved links, captures.
---

### Outcome

Every capture ends dropped, filed in the Second Brain, or dispatched to a work session, and only Lucas decides which, on
a group pull request. Never summarize, rate or tag a capture in place. Only `ril apply` and `ril record` write the done
marker. `ril claim` answering `held` means another run owns the capture, so leave it; `already-done` means nothing more.

### The loop

`ril gather --output FILE` reads pending captures no open group lists, with origin and evidence. Write a cards file
(`ril propose --example` prints a valid one) and run `ril propose --cards FILE`. Lucas answers on the pull request;
`ril apply --pull-request N --approval-comment ID` executes the covered cards and closes it. Exit 2 leaves it open:
comment what is left and ask.

### Triage

Judge from the gathered origin, never the stub. A `needs_browser` origin is read through `chrome-devtools` in the
logged-in browser (click Allow on Chrome's remote debugging prompt with computer use), never WebFetch. A dead origin is
a `drop` whose reason says so.

Group by the work captures feed. A capture related to an `open_groups` entry joins it through its `target_pull_request`;
never open a second pull request on a topic. One related to a closed pull request is a `drop` unless the origin adds
something. `drop` when it landed, is obsolete, or moves nothing Lucas runs; `file` as reference, titled
`Creator - Subject` with its theme MOC, Tag Legend tags and what to steal; `session` when it should move a system.

Cite only evidence found, never invented coverage. Lucas's note goes on the card verbatim and outranks your reading.
Entries or MOCs stating his direction go in `second_brain_direction` on every card they bear on.

### Pull request conversation

Approval must be unmistakable and about the pull request as it stands; praise, a hopeful question or approval hedged on
a change not yet made are questions, an objection beats an approval, and silence or your own comment is never an answer.
Answer a question with a reply and change nothing else. When he changes cards, rewrite them with the same capture names
and rerun `ril propose` with the group's `target_pull_request`: a rewritten card keeps its approval, a newly added
capture does not. Sign every comment you write with a trailing `<!-- ril-watcher -->`.

### Sessions

Topic sessions walk captures with Lucas; an entry session owns one capture whose verdict needs long research or a trial.
Choose models from `agent-api run model.map` at each launch: topic sessions the most capable model at medium effort,
entry sessions at high, everything else cheaper at low to medium. Pass model and effort explicitly, since an omitted
effort silently takes the saved default. Label them `ril-<topic letter>-<topic>` and
`ril-<topic letter><entry number>-<entry>`. Never monitor a RIL session you launched.

### Walking captures with Lucas

In the session's own pane, take one capture at a time (duplicates form one entry), read its origin and evidence against
what he runs today, send one turn, and wait for his verdict before the next. Never bundle captures or show a table. Link
the entry's sources and open them in his Chrome only when he asks. Give a short plain take with a recommendation. When a
verdict needs research, launch an entry session and move on.

Read [the walkthrough turn](examples/walkthrough-turn.md) first and match it, changing only the facts: it opens with what
happened to the previous capture, gives three one-sentence bullets of at most 20 words (`Gain`, `Cost`, `Conflict` or
`Overlap`), closes with `I say <verdict>:` and one reason, then one bold question, in 110 words.

When a verdict changes a card, rewrite it. Run `ril apply` only once every card in the group has his verdict, passing a
comment that quotes his words per card without the marker. Meanwhile `ril record` a drop at once and leave file or
session cards; quote his words in a signed comment naming the card, since a bare unsigned "drop" reads as an answer on
the whole group.

### Unattended watcher run

`ril-watcher` wakes when `ril probe` prints work: a `response` line is an unanswered comment, a `capture` line pending
captures. Exit without acting when it prints nothing or fails. Answer every response before triaging, and gather and
propose all pending captures in one run. Leave the proposal checkout clean and on its branch.

Group pull requests are public: nothing private or employer-identifying in cards or comments.
