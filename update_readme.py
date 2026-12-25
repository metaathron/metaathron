import json
import os
import re
import urllib.request

OWNER = os.environ["OWNER"]
# (topic, section title); a repo lands in the first matching section
SECTIONS = [
    ("home-assistant", "Home Assistant integrations"),
    ("tabby", "Tabby plugins"),
]
HIDDEN_TOPICS = {"personal"}


def fetch_repos():
    repos, page = [], 1
    while True:
        req = urllib.request.Request(
            f"https://api.github.com/users/{OWNER}/repos?per_page=100&page={page}",
            headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
        )
        with urllib.request.urlopen(req) as res:
            batch = json.load(res)
        if not batch:
            return repos
        repos += batch
        page += 1


groups = {title: [] for _, title in SECTIONS}
groups["Other"] = []
for repo in sorted(fetch_repos(), key=lambda r: r["name"].lower()):
    if repo["fork"] or repo["private"] or repo["name"].lower() == OWNER.lower():
        continue
    if HIDDEN_TOPICS.intersection(repo["topics"]):
        continue
    title = next((t for topic, t in SECTIONS if topic in repo["topics"]), "Other")
    desc = f" - {repo['description']}" if repo["description"] else ""
    groups[title].append(f"- [{repo['name']}]({repo['html_url']}){desc}")

body = "\n\n".join(
    f"## {title}\n\n" + "\n".join(items) for title, items in groups.items() if items
)

with open("README.md", encoding="utf-8") as f:
    readme = f.read()
readme = re.sub(
    r"(<!-- REPOS:START -->).*?(<!-- REPOS:END -->)",
    lambda m: f"{m[1]}\n{body}\n{m[2]}",
    readme,
    flags=re.S,
)
with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme)
