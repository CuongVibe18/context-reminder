"""UserPromptSubmit hook: tell Claude once per threshold that the session is getting heavy.

The model cannot see the status line, so this is how it learns to suggest /ket-phien.
Prints nothing (adds no tokens) unless a threshold was just crossed.
"""
from common import load_config, load_session, read_stdin_json, save_session, utf8_stdout


def main():
    utf8_stdout()
    data = read_stdin_json()
    sid = data.get("session_id")
    if not sid:
        return
    cfg = load_config()
    state = load_session(sid)
    tokens = int(state.get("tokens") or 0)
    nudged = state.get("nudged", "")

    if tokens < cfg["warn_tokens"]:
        if nudged:
            state["nudged"] = ""
            save_session(sid, state)
        return

    level = "alert" if tokens >= cfg["alert_tokens"] else "warn"
    if nudged == level or (nudged == "alert" and level == "warn"):
        return
    state["nudged"] = level
    save_session(sid, state)

    if level == "alert":
        print(
            f"[context-reminder] Ngữ cảnh phiên này đã khoảng {tokens // 1000}k token, "
            "mỗi tin nhắn giờ tốn nhiều limit. Làm xong việc đang dở trong lượt này, "
            "rồi ở cuối câu trả lời đề nghị người dùng chạy /ket-phien và sau đó /clear. "
            "Đừng bắt đầu việc lớn mới trong phiên này."
        )
    else:
        print(
            f"[context-reminder] Ngữ cảnh phiên này đã khoảng {tokens // 1000}k token. "
            "Khi xong mốc việc hiện tại, nhắc ngắn một dòng rằng đây là lúc tốt để /ket-phien rồi /clear."
        )


if __name__ == "__main__":
    main()
