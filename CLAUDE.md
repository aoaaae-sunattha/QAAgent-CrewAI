# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A multi-agent CrewAI system for QA automation. Takes vague BA/PO requirement tickets and produces complete user stories with acceptance criteria, then generates detailed test plans. Built with Python + CrewAI + Google Gemini (primary) + Anthropic Claude (optional reviewer).

## Commands

All commands run from inside the `qa-challenger/` project directory.

```bash
crewai install          # Install/sync dependencies (uses uv under the hood)
crewai run              # Run the full agent crew
crewai version          # Check CrewAI version
```

Run with a custom ticket from the CLI:
```bash
crewai run "Feature: Password reset. Users can reset their password."
```

Alternatively, write the ticket to `qa-challenger/ticket.txt` and run `crewai run` with no arguments.

View outputs (filenames are date + feature slug):
```bash
ls output/
# e.g. output/26-04-13_Password_reset_requirements(BA_PO).md
# e.g. output/26-04-13_Password_reset_test_plan(QA_Planner).md
```

## Architecture

Two independent CrewAI projects. Run each from its own directory.

```
qa-challenger/          # New feature pipeline (Agents 1–4)
├── .env                # GOOGLE_API_KEY (required); ANTHROPIC_API_KEY (optional)
├── ticket.txt          # Alternative input: write ticket here, run crewai run
├── src/qa_challenger/
│   ├── config/
│   │   ├── agents.yaml
│   │   └── tasks.yaml
│   ├── tools/
│   │   ├── file_reader.py   # @tool — reads local files
│   │   └── github_tool.py   # @tool — reads GitHub PR diffs (needs GITHUB_TOKEN)
│   ├── crew.py
│   └── main.py
└── output/             # Date-stamped output files

qa-retest/              # Bug fix verification pipeline (Agents 5–6)
├── .env                # GOOGLE_API_KEY (required); ANTHROPIC_API_KEY (optional); GITHUB_TOKEN (optional)
├── bug_ticket.txt      # Alternative input for the bug description
├── pr_url.txt          # Alternative input for the GitHub PR URL
├── src/qa_retest/
│   ├── config/
│   │   ├── agents.yaml
│   │   └── tasks.yaml
│   ├── tools/
│   │   ├── file_reader.py
│   │   └── github_tool.py
│   ├── crew.py
│   └── main.py
└── output/
```

### New Feature Pipeline — qa-challenger (Sequential, all tasks `human_input: true`)

| # | Agent | LLM | Output file |
|---|-------|-----|-------------|
| 1 | `requirement_challenger` | Gemini 2.5 Pro (temp 0.5) | `<date>_<feature>_requirements(BA_PO).md` |
| 2 | `qa_planner` | Gemini 2.5 Pro (temp 0.5) | `<date>_<feature>_test_plan(QA_Planner).md` |
| 3 | `test_case_writer` | Claude / Gemini fallback (temp 0.3) | `<date>_<feature>_manual_test_cases(Test_Writer).md` |
| 4 | `playwright_generator` | Claude / Gemini fallback (temp 0.3) | `<date>_<feature>_playwright_tests(Playwright_Gen).md` |

**Agent 2 / Agent 3 boundary:** Agent 2 writes scenario-level test plans (what to test). Agent 3 writes step-level UI execution (exact clicks, exact URLs, exact field values). Never cross these boundaries.

### Re-test Pipeline — qa-retest (Sequential)

| # | Agent | LLM | Output file | `human_input` |
|---|-------|-----|-------------|---------------|
| 5 | `retest_analyzer` | Gemini 2.5 Pro (temp 0.3) | `<date>_<bug>_retest_summary(Analyzer).md` | no |
| 6 | `retest_case_writer` | Claude / Gemini fallback (temp 0.3) | `<date>_<bug>_retest_cases(RT_Writer).md` | yes |

Re-test cases use `RT-001` numbering (not `TC-001`) to distinguish them from the main suite.

### Key Patterns

- **Input priority (qa-challenger):** CLI arg → `ticket.txt` → hardcoded fallback
- **Input priority (qa-retest):** CLI args → `bug_ticket.txt` + `pr_url.txt` → hardcoded fallback
- **Dynamic output filenames:** `main.py` slugifies the feature/bug name and prepends `YY-MM-DD`. All paths are injected as template vars (`{req_output_file}`, `{manual_output_file}`, etc.) into `tasks.yaml`.
- **Tool import:** Always `from crewai.tools import tool` (not `from crewai import tool`)
- **Adding an agent:** `agents.yaml` → `tasks.yaml` → `@agent` + `@task` in `crew.py` → new filename key in `main.py` inputs

### Environment

- Python 3.10–3.13, package management via `uv`
- `GOOGLE_API_KEY` — required in both projects (Gemini)
- `ANTHROPIC_API_KEY` — optional; enables Claude for Agents 3, 4, 6; falls back to Gemini
- `GITHUB_TOKEN` — optional in qa-retest; needed for private repos
