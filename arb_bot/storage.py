"""Persistence for the tracker: SQLite by default, Postgres when
DATABASE_URL is set.

Render's free-tier disk is wiped on every deploy/restart, so for durable
cloud history point DATABASE_URL at a free hosted Postgres (Neon,
Supabase, ...). Locally the default SQLite file (arbbot.db) is durable.

Tables:
  samples      one row per tracked pair per minute — the "data book"
  episodes     one row per opportunity episode (peak edge, duration)
  edge_series  best edge per minute — long-run chart
"""
from __future__ import annotations

import logging
import sqlite3
import threading

log = logging.getLogger(__name__)

SCHEMA = [
    """CREATE TABLE IF NOT EXISTS samples(
        ts TEXT NOT NULL, pair TEXT NOT NULL,
        poly_yes REAL, poly_no REAL, kalshi_yes REAL, kalshi_no REAL,
        cost REAL, edge REAL)""",
    "CREATE INDEX IF NOT EXISTS idx_samples_ts ON samples(ts)",
    """CREATE TABLE IF NOT EXISTS episodes(
        pair TEXT NOT NULL, combo TEXT NOT NULL, first TEXT NOT NULL,
        last TEXT, peak_edge REAL, peak_cost REAL, live INTEGER,
        PRIMARY KEY(pair, combo, first))""",
    """CREATE TABLE IF NOT EXISTS edge_series(
        ts TEXT PRIMARY KEY, best_edge REAL)""",
]


class Store:
    """Thread-safe (single lock) tiny persistence layer. All statements are
    written in SQLite style with `?` placeholders and translated for
    Postgres, whose driver uses `%s`."""

    def __init__(self, url: str):
        self.pg = url.startswith(("postgres://", "postgresql://"))
        self._lock = threading.Lock()
        if self.pg:
            import psycopg2  # deferred: only needed with DATABASE_URL
            self.con = psycopg2.connect(url)
            self.con.autocommit = True
        else:
            self.con = sqlite3.connect(url, check_same_thread=False)
        for stmt in SCHEMA:
            self._exec(stmt)
        log.info("Store ready (%s)", "postgres" if self.pg else url)

    def _exec(self, sql: str, args: tuple = (), many: list | None = None):
        if self.pg:
            sql = sql.replace("?", "%s")
        with self._lock:
            cur = self.con.cursor()
            if many is not None:
                cur.executemany(sql, many)
            else:
                cur.execute(sql, args)
            if not self.pg:
                self.con.commit()
            return cur

    # ---------- writes ----------

    def save_samples(self, ts: str, rows: list[dict]) -> None:
        vals = [(ts, r["pair"], r["poly_yes"], r["poly_no"],
                 r["kalshi_yes"], r["kalshi_no"], r["cost"], r["edge"])
                for r in rows]
        self._exec("INSERT INTO samples VALUES(?,?,?,?,?,?,?,?)", many=vals)

    def save_edge(self, ts: str, edge: float | None) -> None:
        self._exec("INSERT INTO edge_series VALUES(?,?) "
                   "ON CONFLICT(ts) DO NOTHING", (ts, edge))

    def save_episode(self, ep: dict) -> None:
        self._exec(
            """INSERT INTO episodes(pair,combo,first,last,peak_edge,peak_cost,live)
               VALUES(?,?,?,?,?,?,?)
               ON CONFLICT(pair,combo,first) DO UPDATE SET
                 last=excluded.last, peak_edge=excluded.peak_edge,
                 peak_cost=excluded.peak_cost, live=excluded.live""",
            (ep["pair"], ep["combo"], ep["first"], ep["last"],
             ep["peak_edge"], ep["peak_cost"], int(ep["live"])))

    # ---------- reads ----------

    def load_edge_series(self, limit: int = 500) -> list[tuple]:
        cur = self._exec("SELECT ts, best_edge FROM edge_series "
                         "ORDER BY ts DESC LIMIT ?", (limit,))
        return list(reversed(cur.fetchall()))

    def load_episodes(self, limit: int = 300) -> list[dict]:
        cur = self._exec(
            "SELECT pair,combo,first,last,peak_edge,peak_cost FROM episodes "
            "ORDER BY first DESC LIMIT ?", (limit,))
        return [{"pair": p, "combo": c, "first": f, "last": l,
                 "peak_edge": pe, "peak_cost": pc, "live": False}
                for (p, c, f, l, pe, pc) in cur.fetchall()]

    def sample_rows(self, since_ts: str):
        return self._exec(
            "SELECT ts,pair,poly_yes,poly_no,kalshi_yes,kalshi_no,cost,edge "
            "FROM samples WHERE ts >= ? ORDER BY ts", (since_ts,)).fetchall()

    def sample_count(self) -> int:
        return self._exec("SELECT COUNT(*) FROM samples").fetchone()[0]
