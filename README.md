# Read It Later

Triage your Obsidian ReadItLater inbox in pull requests and act on the cards you approve.

RIL gathers saved links and supporting evidence. An agent groups related captures into a pull request so you can review them together. The PR body holds the cards and the conversation records the decisions.

## Try the CLI

With Nix flakes enabled, run:

```sh
nix run github:Castrozan/read-it-later -- --help
nix run github:Castrozan/read-it-later -- list --inbox /path/to/ReadItLater\ Inbox --limit 5
nix profile install github:Castrozan/read-it-later
```

Set `OBSIDIAN_HOME` to your vault directory to use its `ReadItLater Inbox` by default. Use `ril list --claimable` to see captures that another run has yet to claim. Run `ril propose --example` for a sample proposal document.

## Install the agent skill

In Claude Code:

```text
/plugin marketplace add Castrozan/read-it-later
/plugin install ril@read-it-later
```

In Codex:

```sh
codex plugin marketplace add Castrozan/read-it-later
codex plugin add ril@read-it-later
```

Install the CLI separately. The [skill](skills/ril/SKILL.md) describes the original maintainer workflow, with Lucas as the approver. Use that workflow as the reference when integrating RIL into your own agent setup.

## Review a group

`ril gather` collects the origin, existing groups, and coverage for pending captures. `ril propose` opens or updates a PR. Review the cards and reply in plain language. After you approve, `ril apply` uses that comment to determine which cards it may act on. It closes the PR once all cards settle.

The group commands use an authenticated GitHub or GitLab CLI and a Git checkout with `origin` pointing at the proposal repository. Supply the [shared Forge Python modules](https://github.com/Castrozan/.dotfiles/tree/main/agent-harness/agent-instructions/skills/development/forge/scripts) on `PYTHONPATH`. For Home Manager, use `homeManagerModules.default` and set `programs.ril.forgePythonPath`.

The optional `homeManagerModules.watcher` integrates with Clawde. It uses `ril probe` to detect pending captures and unanswered PR comments.

## Settle captures in conversation

`homeManagerModules.agent` declares an on-demand Clawde agent for macOS that asks about one capture at a time. A new capture starts it, at most twice a day; an open question keeps it silent; two idle hours stop it.

```sh
ril-agent start
ril-agent status
ril-agent use Gardas
ril-agent use clawde
ril-agent pause
```

`ril-agent use` picks what runs the agent: Clawde, whose own `clawde harness ril codex` moves it between local harnesses, or any A2A peer. Its queue, open question, verdicts and lessons live in `~/.local/state/ril-agent`, so every harness continues from the same place.

## Develop

Use `nix flake check` for the standalone CLI checks and tests. The [eval suite](__tests__/evals/) covers the agent skill separately.
