#!/usr/bin/env python
import re
import sys
from datetime import date
from pathlib import Path
from qa_challenger.crew import QaChallengerCrew


def make_filename(ticket: str, suffix: str) -> str:
    """Generate a descriptive filename from the ticket content and today's date."""
    match = re.search(r'Feature:\s*(.+)', ticket, re.IGNORECASE)
    feature = match.group(1).strip() if match else "ticket"
    feature_slug = re.sub(r'[^\w]+', '_', feature).strip('_')
    today = date.today().strftime('%y-%m-%d')
    return f"{today}_{feature_slug}_{suffix}.md"


def run():
    """
    Run the QA Requirement Challenger crew.
    """
    # 1. Command line argument takes highest priority
    if len(sys.argv) > 1:
        ticket = " ".join(sys.argv[1:])
    # 2. Read from ticket.txt if it exists
    else:
        ticket_file = Path(__file__).parent.parent.parent / "ticket.txt"
        if ticket_file.exists():
            ticket = ticket_file.read_text(encoding="utf-8").strip()
        else:
            # 3. Fallback default (only used if ticket.txt is missing)
            ticket = """
Feature: User Login
Description: Users should be able to login to the system.
Priority: High
            """

    inputs = {
        "ticket": ticket,
        "today": date.today().strftime('%y-%m-%d'),
        "req_output_file": f"output/{make_filename(ticket, 'requirements(BA_PO)')}",
        "test_output_file": f"output/{make_filename(ticket, 'test_plan(QA_Planner)')}",
        "manual_output_file": f"output/{make_filename(ticket, 'manual_test_cases(Test_Writer)')}",
        "playwright_output_file": f"output/{make_filename(ticket, 'playwright_tests(Playwright_Gen)')}",
    }

    print("\n" + "=" * 60)
    print("🔍 REQUIREMENT CHALLENGER AGENT")
    print("=" * 60)
    print(f"\n📋 Analyzing ticket:\n{inputs['ticket']}")
    print("=" * 60 + "\n")

    result = QaChallengerCrew().crew().kickoff(inputs=inputs)

    print("\n" + "=" * 60)
    print("✅ ANALYSIS COMPLETE")
    print("=" * 60)
    print(f"\nRequirements saved to:   {inputs['req_output_file']}")
    print(f"Test plan saved to:      {inputs['test_output_file']}")
    print(f"Manual test cases:       {inputs['manual_output_file']}")
    print(f"Playwright scripts:      {inputs['playwright_output_file']}")

    return result


if __name__ == "__main__":
    run()
