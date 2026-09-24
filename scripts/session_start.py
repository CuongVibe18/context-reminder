"""SessionStart hook: after startup, /clear or compact, load the project's state file into context.

Also records when the session started (session_end.py uses it to tell whether /ket-phien ran)
and warns if the previous session ended without updating the state file.
"""
import json
import os
import time

from common import (find_state_file, load_config, load_session, project_root,
                    read_stdin_json, save_session, stale_flag_path, utf8_stdout)


def remember_start(sid):
    if not sid:
        return
    state = load_session(sid)
    if "started" not in state:
        state["started"] = time.time()
        save_session(sid, state)


def pop_stale_flag(root):
    path = stale_flag_path(root)
    try:
        with open(path, encoding="utf-8") as f:
            flag = json.load(f)
    except (OSError, ValueError):
        return None
    try:
        os.remove(path)
    except OSError:
        pass
    return flag


def main():
    utf8_stdout()
    data = read_stdin_json()
    remember_start(data.get("session_id"))
    if data.get("source") == "resume":
        return
    cfg = load_config()
    root = project_root(data)

    rel, path = find_state_file(root, cfg)
    if not path:
        return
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

    flag = pop_stale_flag(root)
    if flag:
        print(f"\n[context-reminder] CẢNH BÁO: phiên trước (kết thúc {flag.get('ended', '?')}, "
              f"khoảng {int(flag.get('tokens', 0)) // 1000}k token) đã đóng mà KHÔNG chạy /ket-phien, "
              f"nên `{rel}` ở trên có thể đã cũ. Ngay đầu câu trả lời đầu tiên, báo người dùng một dòng "
              "về việc này và gợi ý: mở lại phiên đó bằng `claude --resume` rồi chạy /ket-phien, "
              "hoặc kể lại những gì đã làm để cập nhật file.")


if __name__ == "__main__":
    main()
