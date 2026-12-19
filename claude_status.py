"""Claude Code status line. Save only the reported quota windows for PSB."""
from datetime import datetime
import json
import os
from pathlib import Path
import sys
import time


def _parse_reset(value):
    if type(value) in (int, float):
        return float(value)
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return parsed.timestamp() if parsed.tzinfo is not None else None
        except (ValueError, OverflowError):
            return None
    return None


def main():
    payload = json.load(sys.stdin)
    limits = payload.get("rate_limits") or {}
    snapshot = {}
    labels = []
    now = time.time()
    for key, name in (("five_hour", "5h"), ("seven_day", "7d")):
        window = limits.get(key) or {}
        used = window.get("used_percentage")
        reset = _parse_reset(window.get("resets_at"))
        if (type(used) in (int, float) and 0 <= used <= 100
                and reset is not None and now < reset < now + 608401):
            snapshot[key] = {"used_percentage": used, "resets_at": reset}
            labels.append(f"{name} {100-used:.0f}% left")
    if snapshot:
        path = Path.home() / ".config" / "psb-claude-quota.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(f".{os.getpid()}.tmp")
        temp.write_text(json.dumps(snapshot), encoding="utf-8")
        os.replace(temp, path)
    print("  ".join(labels) or (payload.get("model") or {}).get("display_name", ""))


if __name__ == "__main__":
    main()
