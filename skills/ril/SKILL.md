---
name: ril
description: Triage the ReadItLater capture inbox into one pull request per topic group and execute Lucas's answer on it. Use for RIL, saved links, the capture inbox, or a ril-group pull request.
---

### Outcome

Every capture ends dropped, filed in the Second Brain, or dispatched to a work session, and only Lucas decides which, on
a group pull request. Never summarize, rate or tag a capture in place: an annotated capture reads as worked while
nothing changed. Captures are inputs, so a session may still conclude its capture was already covered.

### Queue states

A capture carries no marker while unworked, a live `status:: working` claim while one run holds it, and
`#agent-work-done` once recorded. A capture listed in an open pull request's card data is awaiting Lucas. Only `ril apply`
and `ril record` write the done marker; never hand-edit it. `ril claim` answering `held` means another run owns that
capture, so leave it, while `already-done` means it needs nothing more.

### The loop

1\) `ril gather --output FILE` reads every pending capture no open group lists, with its origin and evidence; 2) you
write a cards file and `ril propose --cards FILE` validates it, then opens or extends group pull requests; 3) Lucas
answers on the pull request later; 4) `ril apply --pull-request N --approval-comment ID` executes the covered cards and
closes the pull request. `ril propose --example` prints a valid cards document; copy its shape rather than recalling it.

### Reading origins

Judge a capture from its gathered origin, never from the stub. An origin marked `needs_browser` is login-walled,
client-rendered or image-only: read it through `chrome-devtools` in the logged-in browser per the browser skill, and
when Chrome asks to allow the remote debugging connection, click Allow with computer use per the desktop skill. Never
use WebFetch, whose summarizer alters the text. A dead origin is a `drop` whose reason says so, never a guess from the
title.

### Triage judgment

Group captures by the work they would feed, not by platform; one group becomes one pull request and one bundle goal.
`drop` when the evidence shows it already landed, is obsolete, or moves nothing Lucas runs. `file` when it is worth
keeping as reference: draft the entry with a title shaped `Creator - Subject`, its theme MOC, tags from the Tag Legend
and what to steal. `session` when it should move a system (dotfiles, kira AI First, avatar, media workers, private
APIs); all session cards of a group share one session with its host, done-when and constraints.

### Card evidence

Cite only what gather or your own reading found: commits, pull requests, existing tools by path, Second Brain entries.
Lucas's own note on a capture outranks your reading of it and goes on the card verbatim. Say whether it runs locally on
chise. Never invent coverage to justify a drop.

### Grouping and deduplication

Before opening a group, compare every capture with `open_groups` from gather. A capture related to an open group joins
it: set that group's `target_pull_request`, keep its topic slug and title, and extend its bundle goal so the related
notes build one complete piece of work. Never open a second pull request on a topic that already has one. A capture a
closed pull request already decided is a `drop` unless the origin brings something new.

### Second Brain

Gather emits the Second Brain index: every MOC and every entry with its theme and source URL. An entry whose source
matches the capture is covered evidence. An entry or MOC that states Lucas's direction, such as his workflows note for
agent work, goes in `second_brain_direction` on every card it bears on, and shapes the proposed action.

### Pull request conversation

Lucas answers in plain language with no syntax to remember. Approval must be unmistakable and about the pull request as
it stands; praise for the idea, a positive-sounding question, or approval hedged on a change not yet made are questions.
An objection beats an approval in the same comment. Silence, a reaction, or your own comment is never an answer. Answer
a question in a reply and change nothing else.

### Per card changes

When Lucas changes cards ("drop 3", "file 2", "session on kira"), rewrite those cards with the same capture names and
run `ril propose` with the group's `target_pull_request`. A rewritten card keeps its place under his approval, while a
newly added capture is not covered by any approval older than it. Sign every comment you write with a trailing `<!--
ril-watcher -->` so it never reads as his and never wakes the gate.

### Applying

Run `ril apply` with the id of the approving comment, after applying any per-card changes from that comment. It skips
captures already done, records each capture only after its action is confirmed, launches one Claude session per bundle,
and closes the pull request only when every card settles. Exit 2 leaves it open: comment what is left, such as captures the approval
does not cover or a failed card, and ask. Rerunning after a fix is safe.

### Session types

Lucas reviews the backlog live through three types of session. The inbox session groups every pending capture into
topics, merging duplicates, and launches one topic session per topic he picks, each in a workspace of its own; it
decides no capture. A topic session owns one topic and walks its captures with him.

An entry session owns one capture whose verdict needs long research or a trial, through to its verdict and applying. Its
topic session launches it as a tab in the topic's workspace, and the orchestrate skill governs both launches. Label a
topic `ril-<topic letter>-<topic>` and an entry `ril-<topic letter><entry number>-<entry>`.

### Walking captures with Lucas

In a topic session, take the captures one at a time across every group of the topic: 1) read the capture's origin and
its evidence against what Lucas runs today, since a card may be weeks stale; 2) open its links in his browser; 3) send
one turn shaped like the template below and wait; 4) carry out his verdict, then send the next turn. Never show him a
group's table or two captures in one turn.

When a verdict needs long research or a trial, launch an entry session and move on to the next capture without waiting
for it.

### Walkthrough turn template

Lucas approved this turn as the format. Match its fields, their order, its sentence sizes and its fixed wording:

```markdown
mcpfs is dropped and recorded. Zhuge Liang's Code Mode research, still running, is now a tab here: `ril-a1-code-mode`.

**Entry 3: [pxpipe](https://github.com/teamchong/pxpipe)** ([tweet](https://x.com/bebuu_ai/status/2120782516038865270), both open in your browser). A local proxy that turns Claude Code's long context into images, which cost fewer tokens.

- **Gain:** the tweet claims $42.21 down to $6.06, measured on the older Fable 5.
- **Cost:** every session depends on an always-running proxy, and its README admits exact names can be misread.
- **Conflict:** Code Mode doesn't work through a proxy.

I say drop it: misread names are poison for coding. **Drop it, file it as a reference, or trial it in one isolated session?**
```

### Walkthrough turn fields

Open with what happened to the previous capture and any session still running, and leave that line out on the first
turn. Number entries across the whole walkthrough, link the thing and its source, and say what it is in one sentence.

Give exactly three bullets of one sentence, at most 20 words each: `Gain`, with a claimed number and what it was
measured on; `Cost`, on his systems; then `Conflict` with something he runs or another capture, or `Overlap` when he
already has part of it. Close with `I say <verdict>:` and one reason, then one bold question naming every verdict open
to him. Add nothing after the question, and keep the turn within 110 words.

### Settling walkthrough verdicts

Rewrite the decided card as above when his verdict changes it. `ril apply` executes every card its approval covers, so
run it only once each card in the group has his verdict: post his words for each card verbatim as a pull request comment
without the marker, then pass that comment's id.

While other cards in the group are undecided, record a drop at once with `ril record` and leave a file or session card
for that final apply. Quote his words in a signed comment naming the card and the ones still open, because a bare "drop"
without the marker reads as an answer on the whole group.

### Unattended watcher run

The `ril-watcher` wakes when `ril probe` prints work: a `response` line is an unanswered comment on an open group, a
`capture` line means pending captures no group lists. Exit without acting when the probe prints nothing or fails. Answer
every response before triaging captures; gather and propose all pending captures in one run. Leave the proposal checkout
clean and on its branch; `ril propose` works in its own worktree.

### Public repository

Group pull requests and their cards are public. Lucas's capture notes may appear; anything private or employer-identifying
must not, and the commit guard rejects employer names.
