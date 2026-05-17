import os

import requests
from crewai.tools import tool


@tool("Read GitHub Pull Request Diff")
def read_github_pr(pr_url: str) -> str:
    """Read the diff/changes from a GitHub Pull Request.
    Input should be a GitHub PR URL like:
    https://github.com/owner/repo/pull/123
    Returns the list of changed files and their diffs."""
    try:
        parts = pr_url.rstrip("/").split("/")
        owner = parts[-4]
        repo = parts[-3]
        pr_number = parts[-1]

        api_url = f"https://api.github.com/repos/{owner}/{repo}/pulls/{pr_number}/files"
        headers = {"Accept": "application/vnd.github+json"}

        github_token = os.getenv("GITHUB_TOKEN")
        if github_token:
            headers["Authorization"] = f"Bearer {github_token}"

        response = requests.get(api_url, headers=headers, timeout=15)
        response.raise_for_status()
        files = response.json()

        result = f"## Pull Request #{pr_number} Changes\n\n"
        result += f"**Total files changed:** {len(files)}\n\n"

        for f in files:
            result += f"### {f['filename']}\n"
            result += f"- Status: {f['status']}\n"
            result += f"- Additions: +{f['additions']}\n"
            result += f"- Deletions: -{f['deletions']}\n"
            if f.get("patch"):
                result += f"```diff\n{f['patch']}\n```\n"
            result += "\n"

        return result
    except Exception as e:
        return f"Error reading PR: {str(e)}"
