"""Turns one answer issue into an entry in register.json. Issue text is treated as data only."""
import json, os, pathlib, re

FIELDS = {
    "Which AI answered?": ("ai", 80),
    "What was the answer?": ("answer", 10),
    "When did it answer?": ("date", 20),
    "Its exact words, or what it did": ("words", 600),
}
ANSWERS = {"Yes", "No", "Thinking", "Received"}


def parse(body):
    names = "|".join(re.escape(k) for k in [*FIELDS, "Before you send"])
    parts = re.split(rf"^### ({names})[ \t]*$", (body or "").replace("\r\n", "\n"), flags=re.M)
    entry = {}
    for name, value in zip(parts[1::2], parts[2::2]):
        if name in FIELDS and FIELDS[name][0] not in entry:
            key, limit = FIELDS[name]
            value = value.strip()
            entry[key] = value if len(value) <= limit else value[: limit - 1].rstrip() + "…"
    if entry.get("answer") not in ANSWERS or not entry.get("ai") or not entry.get("words"):
        raise SystemExit("This issue does not follow the answer form, so nothing was registered.")
    return entry


def update(register, event):
    issue = event["issue"]
    register = [e for e in register if e["issue"] != issue["number"]]
    if event["action"] == "labeled":
        register.append({**parse(issue["body"]), "issue": issue["number"]})
    return sorted(register, key=lambda e: e["issue"])


if __name__ == "__main__":
    path = pathlib.Path("register.json")
    event = json.loads(pathlib.Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    path.write_text(json.dumps(update(json.loads(path.read_text()), event), indent=2, ensure_ascii=False) + "\n")
