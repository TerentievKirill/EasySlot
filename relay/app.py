import os
from pathlib import Path

import requests
from flask import Flask, abort, request

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2048
TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHAT = os.environ["TELEGRAM_CHAT_ID"]
PHOTO = Path(__file__).with_name("emily.jpg").read_bytes()


@app.post("/api/example5/gift")
def deliver():
    if request.headers.get("Origin") != "https://example5.heartlab.app":
        abort(403)
    data = request.get_json()
    gift = data.get("gift") if isinstance(data, dict) else None
    if not isinstance(gift, str) or not gift.strip() or len(gift) > 100 or not gift.isprintable():
        abort(400)
    try:
        result = requests.post(
            f"https://api.telegram.org/bot{TOKEN}/sendPhoto",
            data={"chat_id": CHAT, "caption": f"🎄 Эмили и Квинки\n🎁 Эмили мечтает о подарке — {gift.strip()}"},
            files={"photo": ("emily.jpg", PHOTO, "image/jpeg")},
            timeout=(3, 10), allow_redirects=False,
        )
        if result.status_code == 200 and result.json().get("ok"):
            return "", 204
    except (requests.RequestException, ValueError):
        pass
    app.logger.warning("Telegram delivery failed")
    abort(502)
