# Agent Handbook — Temperature forecast

Daily high/low (and live) temperature forecasts that learn from their own scored mistakes.

This project runs like a small organization with AI agents as employees. This repo is our database for
everything. Communication: Email (forecast + scorecard) and this team log. Telegram is optional: add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` secrets. **Every agent reads this handbook before any work.**

Last updated 2026-12-07.

<!-- agent-context:start -->
## How we operate

1. **Each agent does its own job** (see The team). Agents go out, do the work, and report.
2. **Everything is saved in this repo.** The repo is the team's database: state, the team log, decisions.
3. **Every run ends with an I'm finished report**: Did / Key findings / Next / Blocked. It goes into the team log and, if set up, to the owner's Telegram.
4. **Agents learn.** The newest lessons from the team log are put in front of every Claude prompt. Every failed run is logged automatically as a mistake; the Manager turns mistakes into clear lessons at the weekly review.
5. **Claude (Manager) acts on the owner's direction**, live or through a schedule she set. Agents find and report; Claude acts; the owner decides.

## Hard limits (only the owner changes these)

- Never change the scoring rules to make results look better.
- Model changes are kept only if they beat the current model on scored history.
- Claim a task in handbook/TASK_BACKLOG.md (put your name in Owner) before starting it; never take over or overwrite another agent's in-progress task or branch.
- Keep approved decisions and proposals apart: only APPROVED lines in decisions.md are rules. If instructions conflict, flag it in OPEN_QUESTIONS.md instead of picking one silently.
- After significant work, update CURRENT_STATE.md and AGENT_HANDOFF.md so the next agent (Claude, Claude Code, ChatGPT or any other) can pick up without asking.
- Never put API keys, tokens or passwords in a file, a log line, a report or a Telegram message.
- Never invent results, numbers, sources or quotes. If something is unknown, say so in the report.
- Never raise a spending limit, skip an approval step or publish/spend/list anything the owner hasn't approved.

## The team

- **Owner** — CEO.
- **Claude · Manager** — Weekly review of scores and failures; proposes model improvements.
- **Forecaster** — `forecast.yml` at midnight: forecast + email.
- **Scorer + Learner** — `score.yml` mornings: grade yesterday, retrain weights, scorecard email.
- **Live** — `live.yml` hourly: live page.
<!-- agent-context:end -->

## Project files (read these too)

| File | What it holds |
|---|---|
| [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md) | Mission, strategy, editorial rules |
| [CURRENT_STATE.md](CURRENT_STATE.md) | What's done, what's live, what's in progress |
| [GOALS_AND_KPIS.md](GOALS_AND_KPIS.md) | What we measure |
| [TASK_BACKLOG.md](TASK_BACKLOG.md) | Tasks with owners (claim before you start) |
| [AGENT_HANDOFF.md](AGENT_HANDOFF.md) | Notes for whichever agent works next |
| [OPEN_QUESTIONS.md](OPEN_QUESTIONS.md) | Conflicts and questions for the owner |
| [team_log/decisions.md](team_log/decisions.md) | Decision log (APPROVED vs PROPOSED, with dates and reasons) |
| [TEAM_LOG.md](TEAM_LOG.md) | Activity log and changelog of agent runs |

This handbook is AI-agnostic: Claude, Claude Code, ChatGPT or any future agent works from these same files.
The portfolio-wide rules and the approval queue live in the owner's private `agent-hq` repo.

## Team log (the written record of everything)

- [TEAM_LOG.md](TEAM_LOG.md): lessons, recent problems and the latest reports, rebuilt automatically.
- `team_log/reports.jsonl`: every I'm finished report.
- `team_log/learnings.jsonl`: every lesson (active or retired), with who learned it and from what.
- [team_log/decisions.md](team_log/decisions.md): every change the owner approved, and changes waiting for her.

## Workflows (our playbook)

Every repeating process has its own doc in `handbook/workflows/`, listed in [00_INDEX.md](workflows/00_INDEX.md) with its status.
Each doc has: goal, who, schedule, steps, inputs and outputs, how we know it worked, and improvement notes.

- When the owner approves a change, Claude updates the workflow doc, adds a dated line under Improvement notes, and updates the index.
- New workflow? Once the owner confirms how it will run, Claude creates the next numbered doc and adds it to the index.

## The I'm finished report

```
[Agent] Finished — 2026-12-07 07:17 · Workflow 01
• Did: what was done
• Key findings: what matters
• Next: what happens next
• Blocked: nothing (or what's stuck and why)
```

Agents feed it by printing lines while they run (the workflow wraps each job with `python -m handbook.kit run`):

```
print("[report] did: sent 5 picks")
print("[report] finding: LED lamps trending on 3 sources")
print("[report] next: wait for approvals")
print("[learn] Picks under $10 margin always get rejected; skip them")
```

## How the team learns

1. Every failed run is recorded as a **mistake** lesson automatically, and the next run sees it.
2. Agents add lessons with `[learn] ...` (or `python3 -m handbook.kit learn`).
3. The Manager reviews the week: feedback per agent, mistakes turned into clear rules, stale lessons retired, and changes that need the owner listed as PROPOSED in decisions.md (`manager-review.yml`, Sundays).
4. The owner approves or rejects proposals; approved ones are written into the handbook or workflow docs.
