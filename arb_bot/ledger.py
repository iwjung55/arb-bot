"""Trade ledger: every bet/transaction appended to trades.csv,
exportable to trades.xlsx with summary stats.

Columns capture what the difference was and the expected gain:
- price_a / price_b: the two prices involved (arb legs, or buy price + fair)
- difference: the mispricing captured (arb: 1 - total cost; EV: fair - price)
- expected_gain: expected profit in dollars for the whole position
"""
from __future__ import annotations

import csv
import datetime as dt
import logging
import os
import threading

log = logging.getLogger(__name__)

FIELDS = ["timestamp", "type", "pair", "detail", "platform_a", "price_a",
          "platform_b", "price_b", "difference", "contracts", "stake_usd",
          "expected_gain_usd", "edge_pct", "win_prob_pct", "mode", "status"]


class Ledger:
    def __init__(self, csv_path: str = "trades.csv"):
        self.csv_path = csv_path
        self._lock = threading.Lock()
        if not os.path.exists(csv_path):
            with open(csv_path, "w", newline="") as f:
                csv.DictWriter(f, FIELDS).writeheader()

    def record(self, **row) -> None:
        row.setdefault("timestamp",
                       dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"))
        with self._lock, open(self.csv_path, "a", newline="") as f:
            csv.DictWriter(f, FIELDS).writerow(
                {k: row.get(k, "") for k in FIELDS})

    def record_arb(self, opp, contracts: int, mode: str, status: str) -> None:
        pa, pb = opp.direction.split("+")
        self.record(
            type="arbitrage", pair=opp.pair_name, detail=opp.direction,
            platform_a=pa, price_a=round(opp.poly_price, 4),
            platform_b=pb, price_b=round(opp.kalshi_price, 4),
            difference=round(1 - opp.cost_per_pair, 4),
            contracts=contracts,
            stake_usd=round(contracts * opp.cost_per_pair, 2),
            expected_gain_usd=round(contracts * opp.edge, 2),
            edge_pct=round(opp.edge * 100, 2), win_prob_pct=100,
            mode=mode, status=status)

    def record_ev(self, bet, mode: str, status: str) -> None:
        self.record(
            type="ev_bet", pair=bet.pair_name,
            detail=f"buy {bet.side} on {bet.platform}",
            platform_a=bet.platform, price_a=round(bet.price, 4),
            platform_b="fair_value", price_b=round(bet.fair_prob, 4),
            difference=round(bet.difference, 4), contracts=bet.contracts,
            stake_usd=bet.stake_usd,
            expected_gain_usd=round(bet.contracts * bet.ev_per_contract, 2),
            edge_pct=round(bet.ev_per_contract * 100, 2),
            win_prob_pct=round(bet.fair_prob * 100, 1),
            mode=mode, status=status)

    def rows(self) -> list[dict]:
        with self._lock, open(self.csv_path, newline="") as f:
            return list(csv.DictReader(f))

    def summary(self) -> dict:
        rows = self.rows()
        f = lambda r, k: float(r[k] or 0)
        return {
            "total_trades": len(rows),
            "arb_trades": sum(r["type"] == "arbitrage" for r in rows),
            "ev_bets": sum(r["type"] == "ev_bet" for r in rows),
            "total_staked": round(sum(f(r, "stake_usd") for r in rows), 2),
            "expected_gain": round(sum(f(r, "expected_gain_usd") for r in rows), 2),
        }

    def export_xlsx(self, path: str = "trades.xlsx") -> str:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        from openpyxl.utils import get_column_letter

        rows, s = self.rows(), self.summary()
        wb = Workbook()

        ws = wb.active
        ws.title = "Summary"
        ws.append(["Metric", "Value"])
        for k, v in s.items():
            ws.append([k.replace("_", " ").title(), v])
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E79")
        ws.column_dimensions["A"].width = 24
        ws.column_dimensions["B"].width = 14

        wt = wb.create_sheet("Trades")
        wt.append([h.replace("_", " ").title() for h in FIELDS])
        for c in wt[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="1F4E79")
        money = {"stake_usd", "expected_gain_usd"}
        for r in rows:
            wt.append([float(r[k]) if k in money and r[k] else r[k] for k in FIELDS])
        for i, h in enumerate(FIELDS, 1):
            col = get_column_letter(i)
            wt.column_dimensions[col].width = max(12, len(h) + 4)
            if h in money:
                for cell in wt[col][1:]:
                    cell.number_format = '"$"#,##0.00'
        wt.freeze_panes = "A2"
        wt.auto_filter.ref = wt.dimensions

        wb.save(path)
        log.info("Exported %d trades to %s", len(rows), path)
        return path
