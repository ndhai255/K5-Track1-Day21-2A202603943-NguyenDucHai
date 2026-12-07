"""Gọi một model Claude qua Claude Code CLI ở chế độ headless.
Mỗi lần gọi là một phiên MỚI (không lưu session, không tool, không MCP, cwd là thư mục rỗng)
=> tương đương mở một cửa sổ chat mới, model không đọc được file nào trong repo (không lộ ground truth)."""
import subprocess, tempfile

def ask(system_prompt: str, user_msg: str, model: str, timeout: int = 600) -> str:
    with tempfile.TemporaryDirectory() as empty:
        cmd = ["claude", "-p", "--model", model, "--tools", "", "--strict-mcp-config",
               "--no-session-persistence", "--disable-slash-commands",
               "--setting-sources", "", "--system-prompt", system_prompt, "--", user_msg]
        r = subprocess.run(cmd, cwd=empty, capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0:
        raise RuntimeError(f"claude CLI failed ({r.returncode}): {r.stderr[-2000:]}")
    return r.stdout.strip()
