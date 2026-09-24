"""Shared helpers: config, stdin JSON, per-session token cache."""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_DIR = os.path.join(tempfile.gettempdir(), "context-reminder")

DEFAULTS = {
    "warn_tokens": 80000,
    "alert_tokens": 120000,
    "state_files": ["docs/TRANG-THAI.md", "TRANG-THAI.md", ".claude/handoff.md"],
    "max_inject_bytes": 16000,
}


def load_config():
    cfg = dict(DEFAULTS)
    try:
        with open(os.path.join(ROOT, "config.json"), encoding="utf-8") as f:
            cfg.update(json.load(f))
    except (OSError, ValueError):
        pass
    return cfg


def read_stdin_json():
    try:
        return json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    except ValueError:
        return {}


def utf8_stdout():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except AttributeError:
        pass


def _session_path(session_id):
    safe = "".join(c for c in (session_id or "unknown") if c.isalnum() or c in "-_")
    return os.path.join(CACHE_DIR, safe + ".json")


def load_session(session_id):
    try:
        with open(_session_path(session_id), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_session(session_id, data):
    try:
        os.makedirs(CACHE_DIR, exist_ok=True)
        with open(_session_path(session_id), "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError:
        pass
