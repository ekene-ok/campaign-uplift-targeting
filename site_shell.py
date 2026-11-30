"""Shared masthead and footer for Ekene Okafor's portfolio apps.

Every app keeps its own colour and font; this file gives them the same frame, so a visitor
who lands on one can tell they belong together and find the others.
"""

GITHUB = "https://github.com/ekene-ok"
LINKEDIN = "https://linkedin.com/in/cnokafor"

# slug: (question, live app, colour)
APPS = {
    "health-ad-compliance-checker": ("Will this health ad pass?", "https://health-ad-compliance-checker.streamlit.app/", "#7048b6"),
    "customer-roi-model": ("What is the software worth to this customer?", "https://ekene-customer-roi.streamlit.app/", "#087349"),
    "market-entry-investment-case": ("Should a delivery app launch in Atlantic Canada?", "https://ekene-market-entry.streamlit.app/", "#c94f86"),
    "campaign-uplift-targeting": ("Is personalised targeting worth it?", "https://ekene-uplift-targeting.streamlit.app/", "#e0612e"),
}


def css(ink: str, muted: str, rule: str) -> str:
    """Styles for the masthead and footer. Drop inside the app's own <style> block."""
    return f"""
.stMarkdown p, .sub, .note, .why, .fix, .letter {{ text-wrap: pretty; }}
.note, .why, .letter, .stMarkdown p {{ max-width: 60ch; }}
.mast {{ display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; flex-wrap: wrap;
        padding-bottom: 0.7rem; margin-bottom: 1.6rem; border-bottom: 1px solid {rule}; font-size: 0.92rem; }}
.mast a {{ color: {ink}; font-weight: 600; text-decoration: none; }}
.mast a:hover, .mast a:focus-visible {{ text-decoration: underline; }}
.mast span {{ color: {muted}; }}
.foot {{ border-top: 1px solid {rule}; margin-top: 3rem; padding-top: 1.2rem; color: {muted}; font-size: 0.92rem; line-height: 1.55; }}
.foot a {{ color: {ink}; }}
.more {{ margin-top: 1.4rem; }}
.more .lead {{ color: {ink}; font-weight: 600; margin-bottom: 0.5rem; }}
.more a.app {{ display: flex; align-items: center; gap: 0.65rem; padding: 0.45rem 0; color: {ink}; text-decoration: none; }}
.more a.app:hover .q, .more a.app:focus-visible .q {{ text-decoration: underline; }}
.more .dot {{ width: 0.7rem; height: 0.7rem; border-radius: 50%; flex: none; }}
.more .q {{ font-size: 0.98rem; }}
"""


def masthead() -> str:
    return (f"<div class='mast'><a href='{GITHUB}'>Ekene Okafor</a>"
            f"<span>Revenue Growth &amp; Strategy Projects</span></div>")


def footer(slug: str, repo_link_text: str, note: str = "") -> str:
    others = "".join(
        f"<a class='app' href='{url}'><span class='dot' style='background:{colour}'></span><span class='q'>{q}</span></a>"
        for s, (q, url, colour) in APPS.items() if s != slug)
    note_html = f"<br>{note}" if note else ""
    return (f"<div class='foot'>Made by Ekene Okafor. Read the <a href='{GITHUB}/{slug}'>{repo_link_text}</a>, "
            f"or <a href='{LINKEDIN}'>connect on LinkedIn</a>.{note_html}"
            f"<div class='more'><div class='lead'>More projects</div>{others}</div></div>")
