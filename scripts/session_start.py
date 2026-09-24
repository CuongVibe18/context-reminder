"""SessionStart hook: after startup, /clear or compact, load the project's state file into context."""
import os

from common import load_config, read_stdin_json, utf8_stdout


def main():
    utf8_stdout()
    data = read_stdin_json()
    if data.get("source") == "resume":
        return
    cfg = load_config()
    root = os.environ.get("CLAUDE_PROJECT_DIR") or data.get("cwd") or os.getcwd()

    for rel in cfg["state_files"]:
        path = os.path.join(root, rel)
        if not os.path.isfile(path):
            continue
        with open(path, "rb") as f:
            raw = f.read()
        limit = cfg["max_inject_bytes"]
        text = raw[:limit].decode("utf-8", errors="ignore")
        print(f"[context-reminder] Trạng thái phiên trước, nạp tự động từ `{rel}`. "
              "Đã có sẵn ở đây, không cần Read lại file này.\n")
        print(text)
        if len(raw) > limit:
            print(f"\n[... bị cắt ở {limit // 1000} KB. File dài {len(raw) // 1000} KB, "
                  "đọc phần còn lại chỉ khi cần. Nên rút gọn file trạng thái ở lần /ket-phien tới.]")
        return


if __name__ == "__main__":
    main()
