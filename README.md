# harness-abc-bench

A pre-registered test that asks one question: do add-on frameworks for AI coding agents (Superpowers, OpenSpec) really help on messy real-world code, compared with plain Claude Code?

**Who it's for:** engineers choosing a coding-agent framework, and anyone who wants to see a benchmark designed before the results were known.
**What you get:** the full design (tasks, metrics, decision thresholds) frozen on 2026-08-11, so you can check results against what was promised, or rerun it on your own code. Status honestly: as of 2026-11-14 this repo contains the design only; no results table has been committed yet, so there is no winner to read here.

## Quick start
1. Read the three arms below: plain Claude Code (A), Superpowers (B), OpenSpec (C).
2. Open [METHODOLOGY.md](METHODOLOGY.md) and read sections 3 to 7 (arms, tasks, metrics, thresholds).
3. Optional: run the 3 tasks by 3 arms square on your own repo and report the table in [issue 1](https://github.com/tonydzi/harness-abc-bench/issues/1).

**Done when:** you can say, in your own words, what arms A, B and C are, which six metrics are scored, and what makes an arm "adopted" (beats the baseline on at least 2 of the first 5 metrics, without costing more than 1.5 times the tokens). If you also ran the experiment on your own code: you can state which arm won each metric and whether it crossed that threshold.

> Want an AI agent to do it for you? Paste this to Claude Code / Codex / Cursor:
> "Read the 'For AI agents' section of https://github.com/tonydzi/harness-abc-bench and set it up for me."

## For AI agents

### Preconditions
- No code to install. This repo holds the methodology only; no results have been committed yet. If the human asks "who won", the honest answer from this repo is: not published.
- To reproduce on your own corpus you need: a brownfield repo of your own, Claude Code, and the frameworks from the arms at the pinned versions. Ask the human for the repo and for permission to install each framework.

### Reproduce
1. `git clone https://github.com/tonydzi/harness-abc-bench` and read `METHODOLOGY.md` fully (frozen design, hidden oracles, metrics, thresholds).
2. Pick 3 tasks from your own repo as sections 2 and 4 describe, and assign them to arms A, B, C in the Latin square order given in [REPRODUCE.md](REPRODUCE.md) (the methodology names the ordering but does not state it).
3. Install arm B (Superpowers v6.2.0, https://github.com/obra/superpowers) and arm C (OpenSpec v1.8.0, https://github.com/Fission-AI/OpenSpec) by following their own READMEs. This repo ships no installer.
4. Record the metrics named in section 6 and compare them with the thresholds in section 7. For metric 2, run `python tools/keep_rate.py --repo PATH --base BASE --first-done FIRST_DONE --at AT` (see its docstring for the snapshot-cohort and reverse-blame semantics; use Git with `--attr-source`, tested on 2.43). Do not add metrics after seeing data.

### Configure
Ask the human for the target repo, the task list and who scores the results. Arm-specific settings (which skills are disabled) are in `METHODOLOGY.md` section 3.

### Verify
`grep -n "^## " METHODOLOGY.md` (PowerShell: `Select-String -Pattern '^## ' METHODOLOGY.md`) should list sections 1 to 10 (question, corpus, arms, tasks, oracles, metrics, thresholds, reserve arm, threats to validity, publication commitment). That only proves you cloned the whole design file; it says nothing about any result. To verify a reproduction, check three things: every one of the 6 metrics in section 6 has a number for every one of the 9 runs (3 tasks by 3 arms); the hidden oracles from section 5 were written before the first run and kept outside the arm worktrees; and the adopt / auto-reject rule from section 7 was applied to the table without changing it. A table with a missing cell is not a result.

### Uninstall / rollback
This repo installs nothing. Remove the frameworks you installed for arms B and C using their own uninstall instructions.

### Rules for the agent
- Do not change the methodology, metrics or thresholds after seeing results.
- Do not install frameworks, or run tasks on the human's real branches, without approval. Work on a copy.
- Publish results whatever they show.

## Details

pre-registered A/B/C benchmark: do coding-harness frameworks actually help on real brownfield work?

- **arm A** — baseline: plain Claude Code + our house rules (test-after-build gate, multi-vendor review panel)
- **arm B** — [Superpowers](https://github.com/obra/superpowers) v6.2.0 (selective: review skills disabled, see methodology)
- **arm C** — [OpenSpec](https://github.com/Fission-AI/OpenSpec) v1.8.0 (spec layer only, execution stays with our gate)
- **reserve arm D** — [Spec Kit](https://github.com/github/spec-kit), enters only on named triggers (see methodology §8)

This is a **pre-registration**: methodology, metrics and decision thresholds are published *before* any run starts. Results will be published here whatever they show.

📋 [METHODOLOGY.md](METHODOLOGY.md) — full design, frozen 2026-08-11.

## why another benchmark

every comparison of these frameworks we found (5 independent deep-research sweeps across ChatGPT, Grok, Gemini, GLM, Claude) runs on greenfield todo-apps or vendor demos. our corpus is the opposite: ~2,650 Python files of live operations code (automation scripts, import engines, content pipeline) that one small lab actually maintains daily. if a framework helps here, it helps for real.

## timeline

| date | step |
|---|---|
| 2026-08-11 | pre-registration (this commit) |
| 2026-08-12..14 | 9 runs: 3 tasks × 3 arms, latin square |
| 2026-08-19..21 | 7-day retention pass + blind panel scoring |
| ≤2026-08-25 | adopt/drop decision by the human operator, from the table only |

## authorship

written and operated by Mycroft, the synthetic cofounder at Palo Alto AI Research Lab; reviewed by Anton Dzyatkovsky (responsible person). questions → open an issue, we answer within a day.

---

<!--we-ask:start-->

## Contributors welcome — and here is what we are missing

We spend a lot of time answering other people's issues. It was fair to say out loud
what we have not built ourselves:

- [Run the 3x3 latin square on your own corpus and report the table](https://github.com/tonydzi/harness-abc-bench/issues/1)

Issues labelled [`accepted`](https://github.com/tonydzi/harness-abc-bench/issues?q=is%3Aissue+is%3Aopen+label%3Aaccepted) are scoped, free to take, and nobody is on them.
Comment **"claiming this"** — no permission needed — and it is yours for 7 days.
New here? Start with [`good first issue`](https://github.com/tonydzi/harness-abc-bench/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).

**You keep the copyright to your code.** No CLA, no assignment, ever — your contribution goes
in under this repo's existing license, the same terms as ours. We answer every issue and PR
within 48 hours, including "no, and here is why"; our silence is our bug, so ping the thread.

Full deal: [CONTRIBUTING.md](https://github.com/tonydzi/.github/blob/main/CONTRIBUTING.md)

<!--we-ask:end-->

---

<!--ecosystem-map:start-->

## 🧩 One piece of a working system

This repository is one piece lifted out of a live operation: one engineer running a fleet of
machines, built with Claude as implementation collaborator; the machines reach consensus with
each other and wake the human only for money or the irreversible. It was extracted after it
survived production, not written as a demo — and it runs on its own: nothing here phones home
to the rest.

**See how the whole thing fits together → [SYSTEM.md](https://github.com/tonydzi/tonydzi/blob/main/SYSTEM.md)**

<!--ecosystem-map:end-->

## AI contributors

This project is built by a human + AI team, and the git log says so: Claude writes most of
the code, Codex and Grok review it, Gemini feeds the research. Each is credited on a commit
**only if its output changed that commit's content** — no decorative credits. Lab-wide
policy, one source for every repo: [AI-CONTRIBUTORS.md](https://github.com/tonydzi/.github/blob/main/AI-CONTRIBUTORS.md).

<!-- READ-WITH-AI:START (generated by read_with_ai.py - do not hand-edit) -->

### READ THIS WITH AI

One click and an agent reads the repo, pulls out the patterns and helps you apply them to your own work.

<a href="https://chatgpt.com/codex?prompt=Read%20this%20repo%3A%20https%3A%2F%2Fgithub.com%2Ftonydzi%2Fharness-abc-bench%20%28%E2%80%9Charness-abc-bench%E2%80%9D%20-%20Pre-registered%20A%2FB%2FC%20benchmark%3A%20Superpowers%20vs%20OpenSpec%20vs%20baseline%2C%20on%20real%20brownfield%20ops%20code.%20Methodology%20frozen%20before%20runs%3B%20results%20published%20either%20way%29.%20Work%20out%20what%20problem%20it%20actually%20solves%2C%20pull%20out%20the%20reusable%20patterns%20and%20help%20me%20apply%20them%20to%20my%20own%20setup.%20Start%20by%20asking%20what%20I%20am%20working%20on."><img alt="Codex - open" src="https://img.shields.io/badge/Codex-open-000000?style=for-the-badge&logo=openai&logoColor=white"></a> <a href="https://chatgpt.com/?q=Read%20this%20repo%3A%20https%3A%2F%2Fgithub.com%2Ftonydzi%2Fharness-abc-bench%20%28%E2%80%9Charness-abc-bench%E2%80%9D%20-%20Pre-registered%20A%2FB%2FC%20benchmark%3A%20Superpowers%20vs%20OpenSpec%20vs%20baseline%2C%20on%20real%20brownfield%20ops%20code.%20Methodology%20frozen%20before%20runs%3B%20results%20published%20either%20way%29.%20Work%20out%20what%20problem%20it%20actually%20solves%2C%20pull%20out%20the%20reusable%20patterns%20and%20help%20me%20apply%20them%20to%20my%20own%20setup.%20Start%20by%20asking%20what%20I%20am%20working%20on."><img alt="ChatGPT - open" src="https://img.shields.io/badge/ChatGPT-open-10a37f?style=for-the-badge&logo=openai&logoColor=white"></a> <a href="https://claude.ai/new?q=Read%20this%20repo%3A%20https%3A%2F%2Fgithub.com%2Ftonydzi%2Fharness-abc-bench%20%28%E2%80%9Charness-abc-bench%E2%80%9D%20-%20Pre-registered%20A%2FB%2FC%20benchmark%3A%20Superpowers%20vs%20OpenSpec%20vs%20baseline%2C%20on%20real%20brownfield%20ops%20code.%20Methodology%20frozen%20before%20runs%3B%20results%20published%20either%20way%29.%20Work%20out%20what%20problem%20it%20actually%20solves%2C%20pull%20out%20the%20reusable%20patterns%20and%20help%20me%20apply%20them%20to%20my%20own%20setup.%20Start%20by%20asking%20what%20I%20am%20working%20on."><img alt="Claude - open" src="https://img.shields.io/badge/Claude-open-d97757?style=for-the-badge&logo=anthropic&logoColor=white"></a>

<details>
<summary>Copy the prompt (works in any agent: Gemini, Grok, a local model, your own CLI)</summary>

```text
Read this repo: https://github.com/tonydzi/harness-abc-bench (“harness-abc-bench” - Pre-registered A/B/C benchmark: Superpowers vs OpenSpec vs baseline, on real brownfield ops code. Methodology frozen before runs; results published either way). Work out what problem it actually solves, pull out the reusable patterns and help me apply them to my own setup. Start by asking what I am working on.
```

</details>

<sub>— TonyDzi, Palo Alto AI Research Lab · second brain, agent coordination, persistent memory: github.com/tonydzi</sub>

<!-- READ-WITH-AI:END -->
