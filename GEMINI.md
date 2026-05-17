# Project GEMINI.md

This file provides context for Gemini CLI interactions within the `QAAgent-CrewAI-1phrase` project.

## Project Overview

**QAAgent-CrewAI-1phrase** is a multi-agent automation system designed for software QA. It utilizes **CrewAI** to orchestrate LLM-powered agents (Anthropic Claude and Google Gemini) to automate manual QA analysis tasks.

### Core Goals
-   **Requirement Transformation:** Convert vague BA/PO requirement tickets into structured, testable user stories with detailed acceptance criteria.
-   **Test Planning:** Automatically generate comprehensive test plans from refined user stories.
-   **Manual-to-Automation Transition:** Bridge the gap for manual testers moving into AI-assisted QA and end-to-end (E2E) automation.

### Current Technologies
-   **Framework:** CrewAI (Python)
-   **Models:** Anthropic Claude (default), Google Gemini
-   **Package Management:** `uv` (standard for CrewAI projects)
-   **OS Target:** macOS (Darwin)

## Directory & File Structure

-   `CLAUDE.md`: Instructional context for AI agents, outlining project commands and architecture.
-   `Crewai-plan.md`: A comprehensive step-by-step beginner guide/tutorial for building the QA agent crew.
-   `GEMINI.md`: (This file) Context and guidelines for Gemini CLI interactions.

## Expected Project Layout (To be built)

As per `CLAUDE.md` and `Crewai-plan.md`, the final structure will include:
```
qa-challenger/
├── .env                              # API keys (ANTHROPIC_API_KEY)
├── src/qa_challenger/
│   ├── config/
│   │   ├── agents.yaml               # Agent roles and backstories
│   │   └── tasks.yaml                # Task descriptions and expected outputs
│   ├── crew.py                       # Class wiring agents and tasks
│   └── main.py                       # Entry point for running the crew
└── output/                           # Generated MD documents
```

## Key Commands (Inside `qa-challenger/`)

| Command | Description |
| :--- | :--- |
| `crewai install` | Installs/syncs dependencies using `uv` |
| `crewai run` | Runs the full agent crew |
| `crewai run "ticket"` | Runs the crew with a custom requirement ticket |
| `crewai version` | Displays the current CrewAI CLI version |

## QA & Documentation Standards

-   **QA Report Naming:** Reports must follow a date-first structure: `QA/REPORTS/[YYYY-MM-DD]/v[Version]-[Feature|FULL_REGRESSION|SMOKE_TEST].md`.
-   **Report Management:** Always maintain a copy of the most recent report at `QA/REPORTS/LATEST_REPORT.md`.
-   **Accuracy:** Documentation must be 100% factually accurate to the current branch state. Never document features or selectors (e.g., `[data-testid]`) that do not yet exist in the codebase.
-   **Environments:** Verify all Node versions and CLI commands against the actual environment before documenting them.

## Memory & Learning Tracking

-   The user is a manual tester transitioning to AI-assisted QA. Use professional but accessible technical terminology.
-   Track learning progress and project evolution as it moves from plan to implementation.
