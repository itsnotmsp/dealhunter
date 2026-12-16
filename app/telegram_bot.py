import html
from datetime import datetime

import httpx

from app import config

API_URL = "https://api.telegram.org/bot{token}/{method}"


def _call(method, **params):
    if not config.TELEGRAM_BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing in .env")
    url = API_URL.format(token=config.TELEGRAM_BOT_TOKEN, method=method)
    data = httpx.post(url, json=params, timeout=15).json()
    if not data.get("ok"):
        raise RuntimeError(f"Telegram error: {data.get('description')}")
    return data["result"]


def find_chat_id():
    """Return the chat ID of the latest message sent to the bot."""
    for update in reversed(_call("getUpdates")):
        message = update.get("message")
        if message:
            return message["chat"]["id"]
    return None


def send_message(text):
    return _call(
        "sendMessage",
        chat_id=config.TELEGRAM_CHAT_ID,
        text=text,
        parse_mode="HTML",
    )


def format_deal_alert(name, platform, current_price, reference_price,
                      discount, score, label, url,
                      seller=None, promo_type=None, availability=None,
                      flags=None):
    esc = html.escape
    lines = [
        f"<b>{esc(label.upper())} DETECTED!</b>",
        "",
        f"<b>Product:</b> {esc(name)}",
        f"<b>Platform:</b> {esc(platform)}",
        "",
                "<b>Reference Price:</b> "
        + (f"฿{reference_price:,.0f}" if reference_price else "unknown"),
        f"<b>Current Price:</b> ฿{current_price:,.0f}",
        f"<b>Discount:</b> {discount}%",
        "",
        f"<b>Deal Score:</b> {score}/100",
    ]
    # Only show what is actually known
    if seller:
        lines.append(f"<b>Seller:</b> {esc(seller)}")
    if availability:
        lines.append(f"<b>Availability:</b> {esc(availability)}")
    if promo_type:
        lines.append(f"<b>Campaign:</b> {esc(promo_type)}")
    for flag in flags or []:
        lines.append(f"⚠️ {esc(flag)}")
    lines += [
        "",
        f'<a href="{esc(url)}">Open Product</a>',
        f"Detected: {datetime.now():%Y-%m-%d %H:%M}",
    ]
    return "\n".join(lines)


def send_deal_alert(**kwargs):
    return send_message(format_deal_alert(**kwargs))