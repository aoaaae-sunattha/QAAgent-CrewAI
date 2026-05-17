#!/usr/bin/env python
import re
import sys
from datetime import date
from pathlib import Path
from qa_retest.crew import QaRetestCrew


def make_filename(bug_ticket: str, suffix: str) -> str:
    """Generate a descriptive filename from the bug ticket and today's date."""
    match = re.search(r'Title:\s*(.+)', bug_ticket, re.IGNORECASE)
    if match:
        feature = match.group(1).strip()
    else:
        id_match = re.search(r'Bug[- ]?(?:ID)?:\s*(\S+)', bug_ticket, re.IGNORECASE)
        feature = id_match.group(1).strip() if id_match else "bug"
    feature_slug = re.sub(r'[^\w]+', '_', feature).strip('_')
    today = date.today().strftime('%y-%m-%d')
    return f"{today}_{feature_slug}_{suffix}.md"


def run():
    """
    Run the QA Re-test Verification crew.

    Input priority:
      1. CLI args:        crewai run "Bug title" "https://github.com/.../pull/123"
      2. Files:           bug_ticket.txt  (and optionally pr_url.txt)
      3. Fallback:        built-in example
    """
    project_root = Path(__file__).parent.parent.parent

    if len(sys.argv) > 1:
        bug_ticket = sys.argv[1]
        pr_url = sys.argv[2] if len(sys.argv) > 2 else "No PR URL provided"
    else:
        ticket_file = project_root / "bug_ticket.txt"
        if ticket_file.exists():
            bug_ticket = ticket_file.read_text(encoding="utf-8").strip()
        else:
            bug_ticket = (
                "Bug ID: BUG-000\n"
                "Title: Example bug\n"
                "Description: Something is broken.\n"
                "Priority: High"
            )

        pr_url_file = project_root / "pr_url.txt"
        pr_url = (
            pr_url_file.read_text(encoding="utf-8").strip()
            if pr_url_file.exists()
            else "No PR URL provided"
        )

    inputs = {
        "bug_ticket": bug_ticket,
        "pr_url": pr_url,
        "today": date.today().strftime('%y-%m-%d'),
        "retest_summary_file": f"output/{make_filename(bug_ticket, 'retest_summary(Analyzer)')}",
        "retest_cases_file": f"output/{make_filename(bug_ticket, 'retest_cases(RT_Writer)')}",
    }

    print("\n" + "=" * 60)
    print("🔄 RE-TEST VERIFICATION CREW")
    print("=" * 60)
    print(f"\n🐛 Bug ticket:\n{inputs['bug_ticket']}")
    print(f"\n🔗 PR URL: {inputs['pr_url']}")
    print("=" * 60 + "\n")

    result = QaRetestCrew().crew().kickoff(inputs=inputs)

    print("\n" + "=" * 60)
    print("✅ RE-TEST ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"\nRe-test summary saved to: {inputs['retest_summary_file']}")
    print(f"Re-test cases saved to:   {inputs['retest_cases_file']}")

    return result


if __name__ == "__main__":
    run()
