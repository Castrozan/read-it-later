---
name: ril
description: Triage the ReadItLater capture inbox into grouped pull requests and execute Lucas's answer. Use for RIL, saved links, captures.
---

### Outcome

Every capture ends dropped, filed in the Second Brain, or dispatched to a work session, and only Lucas decides which, on
a group pull request. Never summarize, rate or tag a capture in place. A capture may already be covered.

A capture carries no marker while unworked, a live `status:: working` claim while one run holds it, and
`#agent-work-done` once recorded. One in an open group's cards awaits Lucas. Only `ril apply` and `ril record` write the
done marker. `ril claim` answering `held` means another run owns it, so leave it; `already-done` means nothing more.

### The loop

`ril gather --output FILE` reads every pending capture no open group lists, with origin and evidence. Write a cards file
(`ril propose --example` prints a valid one), and `ril propose --cards FILE` validates it and opens or extends group pull
requests. Lucas answers later; `ril apply --pull-request N --approval-comment ID` executes the covered cards and closes
the pull request.

### Triage judgment

Judge from the gathered origin, never the stub. An origin marked `needs_browser` is read through `chrome-devtools` in the
logged-in browser per the browser skill, clicking Allow on Chrome's remote debugging prompt with computer use per the
desktop skill; never WebFetch. A dead origin is a `drop` whose reason says so; never guess from a title.

Group by the work captures would feed, not platform: one group, one pull request, one bundle goal. Compare each capture
with `open_groups`: a related one joins that group by setting its `target_pull_request`, and the bundle goal grows to fit.
Never open a second pull request on a topic. A capture related to a closed pull request is a `drop` unless the origin
adds something new.

`drop` when the evidence shows it landed, is obsolete, or moves nothing Lucas runs. `file` when worth keeping as
reference: title `Creator - Subject`, its theme MOC, tags from the Tag Legend, and what to steal. `session` when it should
move a system: all session cards of a group share one session with host, done-when and constraints.

Cite only evidence found: commits, pull requests, existing tools by path, Second Brain entries. Lucas's own note goes on
the card verbatim and outranks your reading. Say whether it runs locally on chise. Never invent coverage to justify a
drop. An entry whose source matches the capture is covered evidence; an entry or MOC stating Lucas's direction goes in
`second_brain_direction` on every card it bears on.

### Pull request conversation

Approval must be unmistakable and about the pull request as it stands: praise, a positive-sounding question, or approval
hedged on a change not yet made are questions. An objection beats an approval in the same comment. Silence, a reaction
or your own comment is never an answer. Answer a question with a reply and change nothing else.

When Lucas changes cards, rewrite them with the same capture names and run `ril propose` with the group's
`target_pull_request`. A rewritten card keeps its approval; a newly added capture is not covered by an older approval.
Sign every comment you write with a trailing `<!-- ril-watcher -->`. Run `ril apply` after applying per-card changes: it
skips done captures, records each only after its action is confirmed, launches one Claude session per bundle, and closes
the pull request when every card settles. Exit 2 leaves it open: comment what is left and ask.

### Sessions

An inbox session groups every pending capture into topics, merges duplicates and launches one topic session per topic
Lucas picks, each in its own workspace; it decides no capture. A topic session owns one topic and walks its captures with
him. An entry session owns one capture whose verdict needs long research or a trial, launched as a tab in the topic's
workspace per the orchestrate skill; its brief asks for the work as a graph, each node on the cheapest capable model.
Label them `ril-<topic letter>-<topic>` and `ril-<topic letter><entry number>-<entry>`. Never monitor a RIL session you
launched.

Choose models from `agent-api run model.map` at each launch. Topic sessions run the most capable model at medium effort,
entry sessions that model at high; everything else runs a cheaper model at low to medium. Pass model and effort
explicitly: an omitted effort silently takes the saved default.

### Walking captures with Lucas

In a topic session, in its own pane, take captures one at a time across the topic's groups: read the origin and evidence
against what he runs today, since a card may be weeks stale; send one turn and wait for his verdict; then the next. Never
bundle several captures or show a group's table. Captures that duplicate or complete each other form one entry. Link its
sources in the turn and open nothing in his Chrome unless he asks; when an origin can only be read there, say so. When a
verdict needs long research, launch an entry session and move on.

Read [the walkthrough turn](examples/walkthrough-turn.md) before the first capture and match its fields, order and
sizes, changing only the facts. Open with what happened to the previous capture and any session still running (not on
the first turn). Number entries across the walkthrough, link the thing and its source, and say what it is in one
sentence. Give three bullets of one sentence, at most 20 words each: `Gain` (any claimed number and what it was measured
on), `Cost` on his systems, and `Conflict` with something he runs or another capture, or `Overlap` when he already has
part of it. Close with `I say <verdict>:` and one reason, then one bold question naming every verdict open. Add nothing
after it, within 110 words.

When his verdict changes a card, rewrite it. Run `ril apply` once only when every card in the group has his verdict: post
his words for each card verbatim as a pull request comment without the marker, then pass that comment's id. While cards
remain undecided, record a drop at once with `ril record` and leave file or session cards for the final apply. Quote his
words in a signed comment naming the card and those still open, since a bare unsigned "drop" reads as an answer on the
whole group.

### Unattended watcher run

`ril-watcher` wakes when `ril probe` prints work: a `response` line is an unanswered comment on an open group, a `capture`
line means pending captures no group lists. Exit without acting when the probe prints nothing or fails. Answer every
response before triaging captures, and gather and propose all pending captures in one run. Leave the proposal checkout
clean and on its branch; `ril propose` works in its own worktree.

Group pull requests and cards are public. Lucas's capture notes may appear; anything private or employer-identifying
must not, and the commit guard rejects employer names.
