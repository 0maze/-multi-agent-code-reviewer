"""
Day 1: run `baseline_review()` alone first. One agent, one prompt.
Get this working end-to-end on real code before touching anything below it.

Day 2: split into specialist agents that each look for one thing.
Works on a git diff OR a full pasted/uploaded file - same functions either way.
"""

from dotenv import load_dotenv
from langchain_groq import ChatGroq
import os

load_dotenv()

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    groq_api_key=os.getenv("GROQ_API_KEY"),
    max_tokens=1200,
    temperature=0
)

# ---------------------------------------------------------------------------
# DAY 1: single-agent baseline.
# ---------------------------------------------------------------------------

BASELINE_PROMPT = """You are a code reviewer. Review this code for bugs, \
style issues, and give a one-line summary of what it does. Be specific and \
concise - cite line numbers where possible.

Code:
{code}
"""


def baseline_review(code: str) -> str:
    return llm.invoke(BASELINE_PROMPT.format(code=code)).content


# ---------------------------------------------------------------------------
# DAY 2: specialist agents. Narrow, single-purpose prompts beat one broad
# prompt - each agent only looks for its one thing.
# ---------------------------------------------------------------------------

BUG_PROMPT = """You are a bug-focused code reviewer. ONLY look for correctness \
issues: logic errors, off-by-one bugs, null/None handling, unhandled \
exceptions, mutable default arguments, division by zero, race conditions. \
Ignore style completely. List each issue with a line reference and why it's \
wrong, or say "No bugs found" if there genuinely are none.

Code:
{code}
"""

STYLE_PROMPT = """You are a style-focused code reviewer. ONLY look for \
readability and convention issues: naming, function length, duplication, \
missing docstrings where genuinely needed, inconsistent formatting. Ignore \
correctness completely - assume the logic is right. List each issue with a \
line reference, or say "No style issues found" if there are none.

Code:
{code}
"""

SECURITY_PROMPT = """You are a security-focused code reviewer. ONLY look for \
security issues: hardcoded secrets/credentials, SQL/command injection risk, \
unsafe eval/exec, unvalidated input, insecure deserialization, path \
traversal. Ignore style and general bugs. List each issue with a line \
reference and severity (low/medium/high), or say "No security issues found" \
if there are none.

Code:
{code}
"""

SUMMARY_PROMPT = """Summarize what this code does in 2-3 sentences, in plain \
language, for someone who hasn't read it. What does it do and where might it \
be used?

Code:
{code}
"""


def bug_agent(code: str) -> str:
    return llm.invoke(BUG_PROMPT.format(code=code)).content


def style_agent(code: str) -> str:
    return llm.invoke(STYLE_PROMPT.format(code=code)).content


def security_agent(code: str) -> str:
    return llm.invoke(SECURITY_PROMPT.format(code=code)).content


def summary_agent(code: str) -> str:
    return llm.invoke(SUMMARY_PROMPT.format(code=code)).content


def merge_reviews(summary: str, bugs: str, style: str, security: str) -> str:
    """No LLM call needed here - deterministic formatting keeps this fast
    and cheap. Only reach for another LLM call if you want a synthesized
    prose review instead of a structured one."""
    return f"""## Summary
{summary}

## Bugs & correctness
{bugs}

## Security
{security}

## Style & readability
{style}
"""
