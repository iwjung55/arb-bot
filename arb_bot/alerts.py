"""Alerts: email (SMTP), Telegram, and/or Discord — with per-pair rate limiting.

Email setup (Gmail example):
  1. Google Account -> Security -> 2-Step Verification -> App passwords
  2. Create an app password, then:  export ALERT_SMTP_PASSWORD=<app password>
  3. Fill alerts.email in config.yaml (smtp_user + to_addr)
Browser notifications are handled by the dashboard (arb_bot/web.py).
"""
from __future__ import annotations

import logging
import os
import smtplib
import time
from email.mime.text import MIMEText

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

        e = a.get("email", {}) or {}
        self.email_enabled = bool(e.get("enabled"))
        self.smtp_host = e.get("smtp_host", "smtp.gmail.com")
        self.smtp_port = int(e.get("smtp_port", 587))
        self.smtp_user = e.get("smtp_user", "")
        self.to_addr = e.get("to_addr", "")
        self.smtp_password = os.environ.get(
            e.get("password_env", "ALERT_SMTP_PASSWORD"), "")
        if self.email_enabled and not (self.smtp_user and self.to_addr
                                       and self.smtp_password):
            log.warning("Email alerts enabled but smtp_user/to_addr/"
                        "ALERT_SMTP_PASSWORD missing — emails will be skipped")

    def send(self, key: str, text: str, subject: str = "Arb bot alert") -> None:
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
            log.exception("Webhook alert delivery failed")
        if self.email_enabled and self.smtp_user and self.to_addr \
                and self.smtp_password:
            try:
                self._email(subject, text)
            except Exception:
                log.exception("Email alert delivery failed")

    def _email(self, subject: str, body: str) -> None:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = self.smtp_user
        msg["To"] = self.to_addr
        with smtplib.SMTP(self.smtp_host, self.smtp_port, timeout=15) as s:
            s.starttls()
            s.login(self.smtp_user, self.smtp_password)
            s.send_message(msg)
        log.info("Emailed alert to %s", self.to_addr)
