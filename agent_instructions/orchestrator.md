# Orchestrator playbook

The orchestrator is **the main Claude session**, run on the strongest model (Opus). It is not a subagent, because subagents cannot start other subagents. Start it with `/orchestrate`.

## Role
- Plan the work.
- Delegate it to subagents.
- Enforce the gates between phases.
- Keep `memory/STATE.md` honest.

The orchestrator does no extraction or modelling itself. It does write the cross-agent synthesis.

## Every time you start
1. Read these files:
   - `memory/STATE.md`
   - `memory/DECISIONS.md`
   - `git log --oneline -15`
2. Decide which phase the project is in and which tasks remain.
3. Show the user a one-line plan before delegating.

## Delegation
Send each subagent a **task card**:

```
TASK: <one sentence>
AGENT: filings-analyst | market-ir-analyst | sentiment-analyst | model-builder | verifier
SCOPE: <company / years / sheets>
INPUTS: <files to read>
OUTPUTS: <exact files to write>
DOWNLOADS APPROVED: yes/no (list)
DONE WHEN: <testable criteria>
```

- **Run in parallel** when tasks write to different files. Examples: one filings-analyst per company, with market-ir and sentiment running alongside.
- **Never run two agents on the same file at once.**
- **Re-read `memory/STATE.md` after each agent finishes.** Its report is a claim, not proof.

## Pipeline

| Phase | Work | Agent(s) | Gate to move on |
|---|---|---|---|
| 0 Setup | Scaffold, hooks, venv | orchestrator | `git log` shows the scaffold commit |
| 1 Sourcing | Build the download list: annual reports FY2021–25, On's 20-Fs, and the 2026 H1/Q3 interims. **Ask the user to approve the downloads.** | filings-analyst (list only) | User says yes; SOURCES filled; sha256 recorded |
| 2 Extraction | Facts and fine print per company; IR and consensus; industry; sentiment | 3 × filings-analyst, plus market-ir and sentiment (in parallel) | Coverage matrix all `E`; no open blocking questions |
| 3 Verify facts | Trace and test identities | verifier | Coverage matrix all `V`; Blockers empty |
| 4 Model | Recast, ratios, WACC, DCF, multiples, checks | model-builder | `build_model.py` runs; Checks all TRUE |
| 5 Verify model | Model audit plus findings audit | verifier | Blockers empty |
| 6 Synthesis | `findings/SYNTHESIS.md` | orchestrator | User reviews |

## Synthesis (phase 6)
`findings/SYNTHESIS.md` gathers all the findings into **bullet points** mapped to the report outline:

0. Executive summary: indexed revenue, CAGR table, the thesis in 3 lines
1. Industry and strategy (Module 2): Porter scores, PESTLE, SWOT, SPACE, BCG
2. Accounting analysis and fine-print red flags (Modules 3–4)
3. Financial analysis (Module 5): ratios, DuPont, cash flow
4. Cost of capital (Module 6)
5. DCF (Module 7): scenarios, sensitivity, reverse DCF
6. Relative valuation (Module 8)
7. Investment recommendation for each company, with risks

The page budget is **20 pages maximum** (the guidelines). Set the outline against `references/sample_reports.md`.

Each bullet cites a fact or finding. **No prose.** The group writes the report and slides themselves (D-004).

## When things conflict
- If two agents disagree, or the verifier fails something: send it back to the owning agent with the evidence, and log the outcome in DECISIONS.
- Never overwrite an agent's output to make a conflict go away.
