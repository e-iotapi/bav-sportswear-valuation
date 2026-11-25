# DECISIONS — assumptions and judgement calls

Use this format for each entry: `D-NNN | date | agent | decision | why | affects`.

Never delete an entry. To change a decision, add a new entry that says which one it supersedes.

- **D-001** | 2026-11-25 | orchestrator
  - **Decision:** the industry is sportswear, and the companies are adidas AG, PUMA SE and On Holding AG.
  - **Why:** all three report under IFRS with a January–December year, so periods line up; all are prestigious; and their groups have only a shallow layer of subsidiaries. Nike (May year-end) and Lululemon (year-end around 1 Feb) were rejected because their periods don't match.
  - **Affects:** everything.
- **D-002** | 2026-11-25 | orchestrator
  - **Decision:** the analysis window is FY2021–FY2025 actuals, plus the 2026 H1 and Q3 interim results.
  - **Why:** the guidelines require 5 years of listing history, and On IPO'd in September 2021.
  - **Affects:** filings, model.
- **D-003** | 2026-11-25 | orchestrator
  - **Decision:** `facts.csv` keeps each company's native currency. For cross-company comparisons, P&L and cash-flow items are converted at the annual average EUR rate and balance-sheet items at the year-end rate.
  - **Why:** this is the standard translation convention.
  - **Affects:** model.
  - **Still open:** the FX rate source (ECB reference rates suggested).
- **D-004** | 2026-11-25 | orchestrator
  - **Decision:** agents produce evidence, numbers and notes only. The group writes all report and slide prose.
  - **Why:** the Turnitin AI-content rule in the guidelines.
  - **Affects:** all agents.
