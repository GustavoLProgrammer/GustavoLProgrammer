import os
import re
import urllib.request
import json

USERNAME = "GustavoLProgrammer"
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()

req = urllib.request.Request(
    f"https://api.github.com/users/{USERNAME}/events/public",
    headers={"User-Agent": "ai-pulse-bot"}
)
with urllib.request.urlopen(req) as resp:
    events = json.loads(resp.read().decode())

summaries = []
repos = []
for ev in events[:15]:
    repo = ev.get("repo", {}).get("name", "").split("/")[-1]
    if repo and repo not in repos:
        repos.append(repo)
    ev_type = ev.get("type", "")
    commits = [c.get("message", "") for c in ev.get("payload", {}).get("commits", [])]
    if commits:
        summaries.append(f"- {repo} ({ev_type}): {', '.join(commits)}")
    else:
        summaries.append(f"- {repo} ({ev_type})")

activity_text = "\n".join(summaries) or "Recent repository setup and back-end studies."
ai_output = None

if GEMINI_API_KEY.startswith("AIza"):
    try:
        prompt = (
            "You are an engineering portfolio assistant. Based on the recent GitHub activity below, "
            "write a concise 2-line professional summary in English highlighting the developer's current "
            "focus (Back-End, Python, Databases, Data Engineering) and recent repositories. "
            "Format strictly as:\n"
            "**Current Focus:** <1 short sentence>\n"
            "**Recent Highlight:** <1 short sentence>\n\n"
            f"Activity:\n{activity_text}"
        )
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={GEMINI_API_KEY}"
        payload = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
        ai_req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(ai_req) as resp:
            data = json.loads(resp.read().decode())
            ai_output = data["candidates"][0]["content"]["parts"][0]["text"].strip()
    except Exception as e:
        print(f"Gemini API fallback triggered: {e}")

if not ai_output:
    recent_list = ", ".join(f"`{r}`" for r in repos[:3]) or "`GustavoLProgrammer`"
    ai_output = (
        "**Current Focus:** Engineering Python back-end services, relational database models (MySQL/PostgreSQL), and automated workflows.\n"
        f"**Recent Highlight:** Active commits and repository improvements across {recent_list} with clean version control practices."
    )

with open("README.md", "r", encoding="utf-8") as f:
    readme = f.read()

updated = re.sub(
    r"(<!-- AI-PULSE-START -->).*?(<!-- AI-PULSE-END -->)",
    f"\\1\n{ai_output}\n\\2",
    readme,
    flags=re.DOTALL
)

with open("README.md", "w", encoding="utf-8") as f:
    f.write(updated)
