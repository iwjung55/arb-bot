"""Alerts: Telegram and/or Discord webhook, with per-pair rate limiting."""
from __future__ import annotations

import logging
import time

import requests

log = logging.getLogger(__name__)


class Alerter:
    def __init__(self, cfg: dict):
        a = cfg.get("alerts", {}) or {}
        self.tg_token = a.get("telegram_bot_token") or ""
        self.tg_chat = a.get("telegram_chat_id") or ""
        self.discord = a.get("discord_webhook_url") or ""
        self.cooldown = int(a.get("min_seconds_between_alerts", 60))
        self._last: dict[str, float] = {}

    def send(self, key: str, text: str) -> None:
        now = time.time()
        if now - self._last.get(key, 0) < self.cooldown:
            return
        self._last[key] = now
        log.info("ALERT %s", text)
        try:
            if self.tg_token and self.tg_chat:
                requests.post(
                    f"https://api.telegram.org/bot{self.tg_token}/sendMessage",
                    json={"chat_id": self.tg_chat, "text": text}, timeout=10)
            if self.discord:
                requests.post(self.discord, json={"content": text}, timeout=10)
        except Exception:
            log.exception("Alert delivery failed")
