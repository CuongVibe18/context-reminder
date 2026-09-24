"""Install context-reminder into Claude Code (user level). Safe to re-run.

- copies skills/ket-phien to ~/.claude/skills/ket-phien
- merges statusLine + SessionStart + UserPromptSubmit + SessionEnd hooks into ~/.claude/settings.json
  (backs the file up first; replaces only entries that point at this folder)

Run: python install.py            Remove: python install.py --uninstall
"""
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
CLAUDE = os.path.join(os.path.expanduser("~"), ".claude")
SETTINGS = os.path.join(CLAUDE, "settings.json")
SKILL_DST = os.path.join(CLAUDE, "skills", "ket-phien")
PY = sys.executable.replace("\\", "/")
MARK = "context-reminder/scripts/"


def cmd(script):
    return f'"{PY}" "{ROOT}/scripts/{script}"'


def ours(entry):
    return any(MARK in h.get("command", "") for h in entry.get("hooks", []))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    uninstall = "--uninstall" in sys.argv
    settings = {}
    if os.path.exists(SETTINGS):
        with open(SETTINGS, encoding="utf-8") as f:
            settings = json.load(f)
        shutil.copy2(SETTINGS, f"{SETTINGS}.bak-{time.strftime('%Y%m%d-%H%M%S')}")

    hooks = settings.setdefault("hooks", {})
    for event in ("SessionStart", "UserPromptSubmit", "SessionEnd"):
        hooks[event] = [e for e in hooks.get(event, []) if not ours(e)]

    sl = settings.get("statusLine")
    sl_is_ours = sl and MARK in sl.get("command", "")

    if uninstall:
        if sl_is_ours:
            del settings["statusLine"]
        shutil.rmtree(SKILL_DST, ignore_errors=True)
    else:
        hooks["SessionStart"].append({
            "matcher": "startup|clear|compact",
            "hooks": [{"type": "command", "command": cmd("session_start.py"), "timeout": 10}],
        })
        hooks["UserPromptSubmit"].append({
            "hooks": [{"type": "command", "command": cmd("prompt_nudge.py"), "timeout": 5}],
        })
        hooks["SessionEnd"].append({
            "hooks": [{"type": "command", "command": cmd("session_end.py"), "timeout": 30}],
        })
        if sl and not sl_is_ours:
            print(f"! Đã có statusLine khác, giữ nguyên: {sl.get('command')}")
        else:
            settings["statusLine"] = {"type": "command", "command": cmd("statusline.py"), "padding": 0}
        shutil.rmtree(SKILL_DST, ignore_errors=True)
        shutil.copytree(os.path.join(ROOT, "skills", "ket-phien"), SKILL_DST)

    for event in list(hooks):
        if not hooks[event]:
            del hooks[event]
    if not hooks:
        del settings["hooks"]

    with open(SETTINGS, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print("Đã gỡ." if uninstall else "Đã cài. Mở phiên Claude Code mới (hoặc /hooks) để nạp.")


if __name__ == "__main__":
    main()
