"""
Day 1 starting point: get a diff to review, two ways.
1. From your own local git repo (no API keys needed) - use this first.
2. From a GitHub PR (needs a GITHUB_TOKEN) - add this once #1 works.
"""

import subprocess


def get_local_diff(repo_path: str = ".", against: str = "HEAD~1") -> str:
    """Grab the diff of the last commit in a local repo. Zero setup - run this
    inside any git repo you already have to get a real diff to test with."""
    result = subprocess.run(
        ["git", "-C", repo_path, "diff", against, "HEAD"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(f"git diff failed: {result.stderr}")
    return result.stdout


def get_github_file_content(github_url: str) -> str:
    """Fetch a single file's raw content from a GitHub URL, e.g.
    https://github.com/user/repo/blob/main/app.py
    Works for any public repo, no token needed."""
    import requests

    raw_url = (
        github_url.replace("github.com", "raw.githubusercontent.com")
        .replace("/blob/", "/")
    )
    response = requests.get(raw_url, timeout=10)
    if response.status_code != 200:
        raise RuntimeError(
            f"Could not fetch file (status {response.status_code}). "
            "Make sure it's a public repo file URL, e.g. "
            "https://github.com/user/repo/blob/main/path/to/file.py"
        )
    return response.text


def get_github_pr_diff(repo_name: str, pr_number: int, github_token: str) -> str:
    """Day 2 stretch: pull a diff directly from a GitHub PR."""
    from github import Github

    gh = Github(github_token)
    repo = gh.get_repo(repo_name)
    pr = repo.get_pull(pr_number)
    files = pr.get_files()

    diff_text = ""
    for f in files:
        diff_text += f"\n--- {f.filename} ---\n"
        diff_text += f.patch or "(binary or too large to show)"
    return diff_text