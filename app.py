"""
Full-fledged version: a user pastes code or uploads a file, and gets a
complete multi-agent review (bugs, security, style, summary) back in the
browser. This is the demoable app - run with:

    streamlit run app.py
"""

import os

import streamlit as st

st.set_page_config(page_title="Multi-agent code reviewer", layout="wide")

# Streamlit Cloud secrets don't always auto-populate os.environ before
# other modules import - so we bridge it explicitly here, before importing
# anything that reads GROQ_API_KEY (main.py -> agents.py -> ChatGroq).
if "GROQ_API_KEY" not in st.secrets:
    st.error(
        "GROQ_API_KEY is not set in this app's Secrets. Go to Manage app > "
        "Settings > Secrets and add:\n\nGROQ_API_KEY = \"your_key_here\"\n\n"
        "Then reboot the app."
    )
    st.stop()

os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]

from main import review_code, baseline_review
from diff_utils import get_github_file_content

st.title("Multi-agent code reviewer")
st.caption(
    "Paste code, upload a file, or link a public GitHub file. Four specialist "
    "agents (bugs, security, style, summary) review it in parallel and merge "
    "into one report."
)

mode = st.radio("Input method", ["Paste code", "Upload a file", "GitHub link"], horizontal=True)

code = ""
if mode == "Paste code":
    code = st.text_area("Paste your code here", height=300, placeholder="def example():\n    pass")
elif mode == "Upload a file":
    uploaded = st.file_uploader("Upload a code file", type=["py", "js", "ts", "java", "go", "cpp", "c"])
    if uploaded is not None:
        code = uploaded.read().decode("utf-8", errors="ignore")
        st.code(code, language="python")
else:
    gh_url = st.text_input(
        "Paste a public GitHub file URL",
        placeholder="https://github.com/user/repo/blob/main/app.py",
    )
    if gh_url:
        try:
            code = get_github_file_content(gh_url)
            st.code(code, language="python")
        except Exception as e:
            st.error(str(e))

review_type = st.radio(
    "Review type",
    ["Multi-agent (bugs, security, style, summary)", "Baseline (single agent)"],
    horizontal=True,
)

if st.button("Run review", type="primary", disabled=not code.strip()):
    with st.spinner("Running agents..."):
        if review_type.startswith("Multi-agent"):
            result = review_code(code)
        else:
            result = baseline_review(code)
    st.markdown("---")
    st.markdown(result)

if not code.strip():
    st.info("Paste some code or upload a file, then click Run review.")