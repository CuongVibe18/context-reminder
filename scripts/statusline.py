"""Status line: repo @ branch, context tokens, 5h/7d limits, cache state, hint to /ket-phien.

Also records the latest token count per session so prompt_nudge.py can read it.
"""
import hashlib
import os
import subprocess
import time

from common import load_config, load_session, read_stdin_json, save_session, utf8_stdout

GREEN, YELLOW, RED, DIM, RESET = "\033[32m", "\033[33m", "\033[31m", "\033[2m", "\033[0m"
GRAY, MARK = "\033[90m", "\033[1;95m"
BAR_WIDTH = 20
# 256-color codes that stay readable on a dark background; each repo gets one by name.
REPO_COLORS = (39, 208, 170, 118, 214, 81, 205, 149, 141, 45, 203, 226)


def repo_label(cwd):
    """'name @ branch' in a color fixed per repo; folder name alone outside git."""
    if not cwd:
        return ""
    name, branch = os.path.basename(cwd.rstrip("\\/")) or cwd, ""
    try:
        out = subprocess.run(
            ["git", "-C", cwd, "rev-parse", "--show-toplevel", "--abbrev-ref", "HEAD"],
            capture_output=True, text=True, timeout=1,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        if out.returncode == 0:
            top, branch = (out.stdout.splitlines() + ["", ""])[:2]
            name = os.path.basename(top.rstrip("\\/")) or name
    except (OSError, subprocess.SubprocessError):
        pass
    code = REPO_COLORS[int(hashlib.md5(name.lower().encode()).hexdigest(), 16) % len(REPO_COLORS)]
    label = f"\033[1;38;5;{code}m📁 {name}{RESET}"
    if branch:
        label += f" {DIM}@ {branch}{RESET}"
    return label


def k(n):
    if n >= 1_000_000:
        return f"{n / 1_000_000:g}M"
    return f"{n / 1000:.0f}k" if n >= 1000 else str(n)


def bar(tokens, window, alert, color):
    """Fill = real share of the window; remaining in gray; ┃ marks the /ket-phien threshold."""
    eighths = min(BAR_WIDTH * 8, round(tokens * BAR_WIDTH * 8 / window))
    full, part = divmod(eighths, 8)
    mark = min(BAR_WIDTH - 1, int(alert * BAR_WIDTH / window))
    cells = []
    for i in range(BAR_WIDTH):
        if i == mark:
            cells.append(f"{MARK}┃")
        elif i < full:
            cells.append(f"{color}█")
        elif i == full and part:
            cells.append(f"{color}{' ▏▎▍▌▋▊▉'[part]}")
        else:
            cells.append(f"{GRAY}░")
    return "".join(cells) + RESET


def pct_color(p):
    return RED if p >= 90 else YELLOW if p >= 70 else GREEN


def reset_clock(ts):
    if not ts:
        return ""
    t = time.localtime(ts)
    same_day = time.strftime("%d", t) == time.strftime("%d")
    return time.strftime("%H:%M" if same_day else "%d/%m %H:%M", t)


def main():
    utf8_stdout()
    data = read_stdin_json()
    cfg = load_config()
    warn, alert = cfg["warn_tokens"], cfg["alert_tokens"]

    model = (data.get("model") or {}).get("display_name", "?")
    cw = data.get("context_window") or {}
    tokens = int(cw.get("total_input_tokens") or 0)
    pct = cw.get("used_percentage")

    if data.get("session_id"):
        state = load_session(data["session_id"])
        state["tokens"] = tokens
        save_session(data["session_id"], state)

    window = int(cw.get("context_window_size") or 0)
    if not window:
        window = round(tokens * 100 / pct) if pct else 200000

    color = RED if tokens >= alert else YELLOW if tokens >= warn else GREEN
    ctx = f"{color}ctx {k(tokens)}{RESET}{DIM}/{k(window)}{RESET} {bar(tokens, window, alert, color)}"
    if pct is not None:
        ctx += f" {color}{pct:.0f}%{RESET}"
    ws = data.get("workspace") or {}
    repo = repo_label(ws.get("project_dir") or ws.get("current_dir") or data.get("cwd"))
    parts = ([repo] if repo else []) + [model, ctx]

    rl = data.get("rate_limits") or {}
    for key, label in (("five_hour", "5h"), ("seven_day", "7d")):
        w = rl.get(key)
        if w and w.get("used_percentage") is not None:
            p = w["used_percentage"]
            parts.append(f"{pct_color(p)}{label} {p:.0f}%{RESET}  {DIM}↻ {reset_clock(w.get('resets_at'))}{RESET}")

    cache = data.get("prompt_cache") or {}
    if cache and cache.get("warm") is False and tokens >= warn:
        parts.append(f"{YELLOW}cache nguội: tin tới ghi lại ~{k(tokens)}{RESET}")

    if tokens >= alert:
        parts.append(f"{RED}→ /ket-phien rồi /clear{RESET}")
    elif tokens >= warn:
        parts.append(f"{YELLOW}→ sắp tới lúc /ket-phien{RESET}")

    print(" │ ".join(parts))


if __name__ == "__main__":
    main()
