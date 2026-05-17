# QA Agent — CrewAI Automation System

A multi-agent AI system for QA automation. Two **completely independent** pipelines — they share no code, no state, and no dependency on each other. Run whichever you need:

| When | Run |
|---|---|
| You have a **new feature** ticket | `cd qa-challenger && crewai run` |
| You have a **bug fix** to verify | `cd qa-retest && crewai run` |

- **qa-challenger** — turns vague feature tickets into user stories, test plans, manual test cases, and Playwright scripts
- **qa-retest** — verifies bug fixes by analysing GitHub PR diffs and generating targeted re-test cases

---

## Quick Start

### New Feature Pipeline
```bash
cd qa-challenger
crewai install        # first time only
crewai run            # uses ticket.txt or fallback example
```

Or pass a ticket directly:
```bash
crewai run "Feature: Password reset. Users can reset their password via email."
```

### Bug Fix Re-test Pipeline
```bash
cd qa-retest
crewai install        # first time only
crewai run            # uses bug_ticket.txt + pr_url.txt
```

Or pass via CLI:
```bash
crewai run "Bug ID: BUG-042 Title: Login button unresponsive on Safari" "https://github.com/org/repo/pull/123"
```

---

## Input Methods

### qa-challenger
| Priority | Method |
|---|---|
| 1 | CLI argument: `crewai run "Feature: ..."` |
| 2 | File: `qa-challenger/ticket.txt` |
| 3 | Hardcoded fallback (User Login example) |

### qa-retest
| Priority | Method |
|---|---|
| 1 | CLI arguments: `crewai run "<bug>" "<pr_url>"` |
| 2 | Files: `qa-retest/bug_ticket.txt` + `qa-retest/pr_url.txt` |
| 3 | Hardcoded fallback (BUG-000 example) |

---

## Agent Duties

### qa-challenger — New Feature Pipeline (Sequential)

| # | Agent | LLM | Duty | Human Review |
|---|---|---|---|---|
| 1 | **Requirement Challenger** | Gemini 2.5 Pro | Takes a vague BA/PO ticket. Identifies gaps, missing info, and ambiguities. Produces a complete user story with acceptance criteria, edge cases, error scenarios, and open questions for the BA/PO. | Yes |
| 2 | **QA Planner** | Gemini 2.5 Pro | Takes the user story. Produces a scenario-level test plan covering every AC, edge case, error scenario, security probe, and performance note. Ends with a Coverage Matrix mapping each requirement to its TC(s) — any gap is flagged UNCOVERED. | Yes |
| 3 | **Test Case Writer** | Gemini 2.5 Pro | Takes the test plan. Writes step-by-step manual test cases with exact UI actions, exact test data, and exact expected results. Minimum 15 test cases. | Yes |
| 4 | **Playwright Generator** | Gemini 2.5 Pro | Takes the manual test cases. Generates TypeScript Playwright scripts using the Page Object Model pattern. Outputs two files: `[feature].page.ts` and `[feature].spec.ts`. | No (auto) |

**Agent 2 / Agent 3 boundary:** Agent 2 defines *what* to test (scenario level). Agent 3 defines *how* to test it (exact clicks, exact URLs, exact values). Never cross this boundary.

### qa-retest — Bug Fix Verification Pipeline (Sequential)

| # | Agent | LLM | Duty | Human Review |
|---|---|---|---|---|
| 5 | **Retest Analyzer** | Gemini 2.5 Pro | Takes a bug ticket + GitHub PR URL. Reads the actual code diff. Produces a structured re-test summary: bug summary, root cause, what changed (plain English), reproduction steps, verification plan, regression risk areas, and re-test scope. | No (auto) |
| 6 | **Retest Case Writer** | Gemini 2.5 Pro | Takes the re-test summary. Writes targeted verification test cases (RT-001, RT-002...) in three categories: Fix Verification, Boundary Testing, and Regression Check. | Yes |

---

## Output Files

All outputs are saved to the `output/` directory inside each project, with date-stamped filenames.

### qa-challenger/output/
```
YY-MM-DD_<feature>_requirements(BA_PO).md
YY-MM-DD_<feature>_test_plan(QA_Planner).md
YY-MM-DD_<feature>_manual_test_cases(Test_Writer).md
YY-MM-DD_<feature>_playwright_tests(Playwright_Gen).md
```

### qa-retest/output/
```
YY-MM-DD_<bug>_retest_summary(Analyzer).md
YY-MM-DD_<bug>_retest_cases(RT_Writer).md
```

---

## Environment Variables

Create a `.env` file inside each project directory:

```env
# Required — both projects
GOOGLE_API_KEY=your_gemini_api_key

# Optional — needed for private GitHub repos (qa-retest only)
GITHUB_TOKEN=your_github_token
```

> All agents run on **Google Gemini 2.5 Pro** (temperature 0.3). No other API key is required.

---

## Project Structure

```
QAAgent-CrewAI-1phrase/
├── qa-challenger/              # New feature pipeline (Agents 1–4)
│   ├── .env                    # GOOGLE_API_KEY (required)
│   ├── ticket.txt              # Optional: write ticket here
│   ├── pyproject.toml
│   └── src/qa_challenger/
│       ├── config/
│       │   ├── agents.yaml     # Agent roles, goals, backstories
│       │   └── tasks.yaml      # Task prompts, output formats
│       ├── tools/
│       │   ├── file_reader.py  # Read local files
│       │   └── github_tool.py  # Read GitHub PR diffs
│       ├── crew.py             # Agent + task wiring
│       └── main.py             # Entry point, filename generation
│
├── qa-retest/                  # Bug fix verification pipeline (Agents 5–6)
│   ├── .env                    # GOOGLE_API_KEY (required); GITHUB_TOKEN (optional)
│   ├── bug_ticket.txt          # Optional: write bug description here
│   ├── pr_url.txt              # Optional: write PR URL here
│   ├── pyproject.toml
│   └── src/qa_retest/
│       ├── config/
│       │   ├── agents.yaml
│       │   └── tasks.yaml
│       ├── tools/
│       │   ├── file_reader.py
│       │   └── github_tool.py
│       ├── crew.py
│       └── main.py
│
└── README.md
```

---

## Using These Agents on Other Projects

The agents are **project-agnostic** — they only need a ticket as input. You can use them on any project without moving any files.

### Workflow

```
Your other project (VS Code)
  ↓  identify a feature or bug
  ↓  write the ticket text
QAAgent terminal
  ↓  crewai run "ticket text"
  ↓  agents generate output/
Your other project
  ↓  copy .spec.ts + .page.ts into your test folder
  ↓  run npx playwright test
```

### Option 1 — Two Terminals in VS Code

```bash
# Terminal 1: your other project
cd /path/to/other-project

# Terminal 2: QA agents
cd /path/to/QAAgent-CrewAI-1phrase/qa-challenger
crewai run "Feature: User can filter products by category"
```

### Option 2 — Shell Aliases (Recommended for Daily Use)

Add to your `~/.zshrc`:

```bash
alias qa-feature='cd /path/to/QAAgent-CrewAI-1phrase/qa-challenger && crewai run'
alias qa-bug='cd /path/to/QAAgent-CrewAI-1phrase/qa-retest && crewai run'
```

Then from any project terminal:

```bash
qa-feature "Feature: Password reset via email"
qa-bug "Bug ID: BUG-042 Title: Login button unresponsive on Safari" "https://github.com/org/repo/pull/123"
```

---

## Tech Stack

- Python 3.10–3.13
- [CrewAI](https://github.com/crewAIInc/crewAI) >= 0.119.0
- Google Gemini 2.5 Pro (all agents, temperature 0.3)
- Package management: `uv` (via `crewai install`)
