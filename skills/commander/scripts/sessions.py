"""Read-only view of local Claude Code sessions.

python sessions.py                  list open sessions
python sessions.py read <name>      last messages of sessions whose name contains <name>
python sessions.py projects         folders with Claude Code history, newest first
python sessions.py herdr            path of the Herdr `hc` program, or nothing
python sessions.py names                        the user's nicknames
python sessions.py names add <nickname> <what>  save or change one
python sessions.py names remove <nickname>      delete one
"""
import datetime
import glob
import json
import os
import shutil
import sys

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude")
# Outside ROOT and the plugin folder, so it survives updates and reinstalls.
NAMES = os.path.expanduser("~/.claude-commander/names.json")


def records(path):
    with open(path, encoding="utf-8", errors="replace") as h:
        for line in h:
            try:
                yield json.loads(line)
            except ValueError:
                continue


def sessions():
    for f in glob.glob(f"{ROOT}/sessions/*.json"):
        try:
            with open(f, encoding="utf-8") as h:
                yield json.load(h)
        except (OSError, ValueError):
            continue


def messages(session_id):
    for path in glob.glob(f"{ROOT}/projects/*/{session_id}.jsonl"):
        for d in records(path):
            if d.get("type") not in ("user", "assistant") or d.get("isMeta"):
                continue
            content = d["message"]["content"]
            if isinstance(content, str):
                content = [{"type": "text", "text": content}]
            for c in content:
                if c.get("type") == "text":
                    yield d["type"], c["text"]


def projects():
    seen = {}
    paths = glob.glob(f"{ROOT}/projects/*/*.jsonl")
    for path in sorted(paths, key=os.path.getmtime, reverse=True):
        cwd = next((d["cwd"] for d in records(path) if d.get("cwd")), None)
        if cwd and cwd not in seen and os.path.isdir(cwd):
            seen[cwd] = datetime.date.fromtimestamp(os.path.getmtime(path))
    return seen


def herdr():
    local = os.environ.get("LOCALAPPDATA", "")
    default = os.path.join(local, "Programs", "herdr-core", "herdr-core.exe")
    return shutil.which("hc") or (default if local and os.path.isfile(default) else None)


def names(args):
    try:
        with open(NAMES, encoding="utf-8") as h:
            saved = json.load(h)
    except FileNotFoundError:
        saved = {}
    if not args:
        for nickname, what in saved.items():
            print(f"{nickname} = {what}")
        if not saved:
            print("no nicknames yet")
        return
    if args[0] == "add" and len(args) == 3:
        saved[args[1]] = args[2]
    elif args[0] == "remove" and len(args) == 2 and args[1] in saved:
        del saved[args[1]]
    else:
        sys.exit(__doc__)
    os.makedirs(os.path.dirname(NAMES), exist_ok=True)
    with open(NAMES, "w", encoding="utf-8") as h:
        json.dump(saved, h, ensure_ascii=False, indent=2)
    print("saved")


command, query = (sys.argv[1:2] or [""])[0], " ".join(sys.argv[2:]).lower()
if command == "names":
    names(sys.argv[2:])
elif command == "projects":
    for cwd, day in projects().items():
        print(f"{cwd} | last used {day}")
elif command == "herdr":
    print((herdr() or "").replace(os.sep, "/"))
elif command == "read" and query:
    for s in sessions():
        name = s.get("name", "?")
        if query in name.lower():
            print(f"== {name} | {s.get('status', '?')} | {s.get('cwd')}")
            for role, text in list(messages(s["sessionId"]))[-6:]:
                print(f"[{role}] {text[:800]}")
elif not command:
    for s in sessions():
        print(f"{s.get('name', '?')} | {s.get('status', '?')} | {s.get('cwd')}")
else:
    sys.exit(__doc__)
