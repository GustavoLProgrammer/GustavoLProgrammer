import os
import re
import urllib.request
import json

USERNAME = "GustavoLProgrammer"
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

# 1. Busca eventos públicos recentes no GitHub
req = urllib.request.Request(
    f"https://api.github.com/users/{USERNAME}/events/public",
    headers={"User-Agent": "ai-pulse-bot"}
)
with urllib.request.urlopen(req) as resp:
    events = json.loads(resp.read().decode())

summaries = []
for ev in events[:15]:
    repo = ev.get("repo", {}).get("name", "")
    ev_type = ev.get("type", "")
    commits = [c.get("message", "") for c in ev.get("payload", {}).get("commits", [])]
    if commits:
        summaries.append(f"- {repo} ({ev_type}): {', '.join(commits)}")
    else:
        summaries.append(f"- {repo} ({ev_type})")

activity_text = "\n".join(summaries) or "Recent repository setup and back-end studies."

# 2. Gera o resumo técnico em inglês via Gemini API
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

# 3. Atualiza o README.md entre os marcadores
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
