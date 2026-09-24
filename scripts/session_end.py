"""SessionEnd hook (/clear, exit, logout): two safety nets so nothing is silently lost.

1. If the session did real work (>= handoff_min_tokens) but the state file was not touched,
   leave a marker; session_start.py turns it into a warning in the next session.
2. Commit Claude's memory files (~/.claude/projects/*/memory) into a local git repo,
   so an overwritten or deleted memory can be restored. Only memory/ is tracked.
Prints nothing: output of SessionEnd hooks is not shown to anyone.
"""
import json
import os
import subprocess
import time

from common import (CACHE_DIR, find_state_file, load_config, load_session, project_root,
                    read_stdin_json, stale_flag_path)

PROJECTS = os.path.join(os.path.expanduser("~"), ".claude", "projects")
GITIGNORE = """# Chỉ theo dõi memory. Transcript (.jsonl) nặng và có thể chứa key, không đưa vào git.
/*
!/.gitignore
!/*/
/*/*
!/*/memory/
"""


def check_handoff(data, cfg):
    session = load_session(data.get("session_id"))
    started = session.get("started")
    tokens = int(session.get("tokens") or 0)
    if not started or tokens < cfg["handoff_min_tokens"]:
        return
    root = project_root(data)
    _, path = find_state_file(root, cfg)
    if not path or os.path.getmtime(path) >= started:
        return
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        with open(stale_flag_path(root), "w", encoding="utf-8") as f:
            json.dump({"ended": time.strftime("%d/%m/%Y %H:%M"), "tokens": tokens,
                       "reason": data.get("reason", "")}, f)
    except OSError:
        pass


def git(*args):
    return subprocess.run(["git", "-C", PROJECTS, *args], capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=20)


def commit_memory():
    if not os.path.isdir(PROJECTS):
        return
    if not os.path.isdir(os.path.join(PROJECTS, ".git")):
        with open(os.path.join(PROJECTS, ".gitignore"), "w", encoding="utf-8") as f:
            f.write(GITIGNORE)
        git("init", "-q")
        git("config", "core.autocrlf", "false")
    git("add", "-A")
    changed = git("diff", "--cached", "--name-only").stdout.split()
    if not changed:
        return
    names = sorted({p.split("/")[-1] for p in changed})
    summary = ", ".join(names[:5]) + (f" (+{len(names) - 5})" if len(names) > 5 else "")
    git("commit", "-q", "-m", f"memory {time.strftime('%d/%m/%Y %H:%M')}: {summary}")


def main():
    data = read_stdin_json()
    cfg = load_config()
    for step in (lambda: check_handoff(data, cfg), commit_memory):
        try:
            step()
        except Exception:
            pass


if __name__ == "__main__":
    main()
