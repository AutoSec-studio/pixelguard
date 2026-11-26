#!/usr/bin/env python3
"""
PixelGuard Sentinel Lite - Free E-Commerce Advertising Pixel Healthcheck.
Lightweight watchdog that verifies Meta (Facebook) Pixel & Google Tags and pings Telegram if broken.

Upgrade to PixelGuard Sentinel PRO ($10 Lifetime) for:
- Multi-store & multi-URL continuous monitoring
- Meta, Google Analytics 4, GTM & TikTok Pixel detection
- Duplicate pixel ID injection alerts (prevent double-counting)
- SQLite WAL audit history & anti-spam cooldowns
- Docker Compose, Slack & Outgoing Webhooks (n8n / Make)
Whop: https://whop.com/autosec
Payhip: https://payhip.com
"""

from __future__ import annotations

import os
import re
import sys
import time
from datetime import datetime
import requests
from dotenv import load_dotenv

load_dotenv()

TARGET_STORE_URL = os.getenv("STORE_URL", "https://httpbin.org/html")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
CHECK_INTERVAL_SECONDS = int(os.getenv("CHECK_INTERVAL_SECONDS", "1800"))


def send_telegram(msg: str) -> None:
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        print(f"  [ALERT] Telegram not configured. Message: {msg}")
        return
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": msg, "parse_mode": "HTML"}
    try:
        requests.post(url, json=payload, timeout=8)
    except Exception as exc:
        print(f"  ❌ Telegram error: {exc}")


def audit_store() -> None:
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"[{timestamp}] Auditing store pixels: {TARGET_STORE_URL}...")
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    try:
        resp = requests.get(TARGET_STORE_URL, headers=headers, timeout=15)
        html = resp.text

        meta_found = bool("fbevents.js" in html or "connect.facebook.net" in html or "fbq('init'" in html)
        google_found = bool("googletagmanager.com" in html or "gtag(" in html)

        print(f"  • Meta Pixel:   {'🟢 Detected' if meta_found else '🚨 MISSING'}")
        print(f"  • Google Tag:   {'🟢 Detected' if google_found else '🚨 MISSING'}")

        if not meta_found:
            send_telegram(
                f"🚨 <b>[CRITICAL] Meta Pixel Missing on Store</b>\n\n"
                f"• <b>URL:</b> {TARGET_STORE_URL}\n"
                f"• <b>Issue:</b> Facebook Pixel tracking script is missing or broken.\n"
                f"• <b>Impact:</b> Paid ads are running blind without conversion tracking.\n"
                f"• <b>Time:</b> {timestamp}"
            )
    except Exception as exc:
        print(f"  ❌ Connection error: {exc}")


def main() -> None:
    print("=" * 65)
    print("🎯  PixelGuard Sentinel LITE v1.0.0 (Open-Core)")
    print("    Free E-Commerce Ad Pixel & Tracking Conversion Watchdog")
    print("=" * 65)
    print(f"• Store:    {TARGET_STORE_URL}")
    print(f"• Interval: Every {CHECK_INTERVAL_SECONDS} seconds")
    print("=" * 65)
    print("Press Ctrl+C to stop.\n")

    while True:
        try:
            audit_store()
            time.sleep(CHECK_INTERVAL_SECONDS)
        except KeyboardInterrupt:
            print("\nStopping PixelGuard Lite. Goodbye!")
            sys.exit(0)


if __name__ == "__main__":
    main()
