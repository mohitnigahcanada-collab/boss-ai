#!/home/mohit/langgraph-env/bin/python
"""Push notification when Boss mission completes or needs help."""
import os
import json
import urllib.request
import urllib.parse
from datetime import datetime

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
WEBHOOK_URL = os.getenv("BOSS_WEBHOOK_URL", "")


def _send_telegram(message: str) -> bool:
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return False
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = json.dumps({
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "Markdown"
    }).encode()
    try:
        req = urllib.request.Request(url, data=payload,
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5)
        return True
    except Exception:
        return False


def _send_webhook(payload: dict) -> bool:
    if not WEBHOOK_URL:
        return False
    data = json.dumps(payload).encode()
    try:
        req = urllib.request.Request(WEBHOOK_URL, data=data,
                                     headers={"Content-Type": "application/json"})
        urllib.request.urlopen(req, timeout=5)
        return True
    except Exception:
        return False


def notify_done(goal: str, result: str, office: str, mission_id: str) -> None:
    """Fire-and-forget: notify human that a mission completed."""
    ts = datetime.now().strftime("%H:%M:%S")
    short_result = result[:200] + "..." if len(result) > 200 else result
    msg = (
        f"✅ *Boss Mission Done* [{ts}]\n"
        f"*Goal:* {goal[:100]}\n"
        f"*Office:* {office}\n"
        f"*Mission:* `{mission_id}`\n"
        f"*Result:* {short_result}"
    )
    payload = {
        "event": "mission_complete",
        "mission_id": mission_id,
        "goal": goal,
        "office": office,
        "result": result,
        "timestamp": ts
    }
    _send_telegram(msg)
    _send_webhook(payload)


def notify_stuck(goal: str, reason: str, mission_id: str) -> None:
    """Fire-and-forget: notify human that a mission needs attention."""
    ts = datetime.now().strftime("%H:%M:%S")
    msg = (
        f"⚠️ *Boss Needs Help* [{ts}]\n"
        f"*Goal:* {goal[:100]}\n"
        f"*Mission:* `{mission_id}`\n"
        f"*Reason:* {reason[:200]}"
    )
    payload = {
        "event": "mission_stuck",
        "mission_id": mission_id,
        "goal": goal,
        "reason": reason,
        "timestamp": ts
    }
    _send_telegram(msg)
    _send_webhook(payload)


if __name__ == "__main__":
    print("notifier.py loaded OK — Telegram/webhook will fire when env vars are set.")
