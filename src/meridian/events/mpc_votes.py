"""Read individual preferred Bank Rate levels from the Bank Rate Decisions sheet."""

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import load_workbook


def dissents(choices: np.ndarray, decision: float, previous: float) -> dict[str, int]:
    """Count preferred levels relative to today's decision and to the previous level (percent)."""
    v = np.round(choices[np.isfinite(choices)], 6)
    d, p = round(decision, 6), round(previous, 6)
    hawks, doves = int((v > d).sum()), int((v < d).sum())
    return {
        "n_members": len(v),
        "votes_for_hike": int((v > p).sum()),
        "votes_for_cut": int((v < p).sum()),
        "votes_for_hold": int((v == p).sum()),
        "dissent_hawkish": hawks,
        "dissent_dovish": doves,
        "split": hawks - doves,
    }


def parse(path: Path, membership: dict | None = None) -> pd.DataFrame:
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        rows = iter(book["Bank Rate Decisions"].values)
        names_row = next(r for r in rows if "Current members" in r and "Past members" in r)
        names = {
            i: " ".join(str(c).split())
            for i, c in enumerate(names_row)
            if c and c not in ("Past members", "Current members")
        }
        header = next(r for r in rows if "Bank Rate" in r)
        col = header.index("Bank Rate")
        prior = 100 * float(next(rows)[col])
        out = []
        for row in rows:
            if not isinstance(row[col - 1], date):
                continue
            day = pd.Timestamp(row[col - 1])
            decision = 100 * float(row[col])
            votes = {
                name: round(100 * float(row[i]), 6)
                for i, name in names.items()
                if isinstance(row[i], (int, float))
            }
            if not votes:
                raise ValueError(f"No individual rate votes for {day.date()}")
            stats = dissents(np.array(list(votes.values())), decision, prior)
            types = {"internal": [], "external": []}
            for name, vote in votes.items():
                periods = (membership or {}).get(name, [])
                role = next(
                    (s["role"] for s in periods if str(s["from"]) <= str(day.date()) <= str(s["to"])),
                    None,
                )
                if role:
                    types[role].append(vote)
            out.append(
                dict(
                    meeting_date=day,
                    decision_bp=round(100 * (decision - prior), 6),
                    bank_rate_after=decision,
                    **stats,
                    **{"vote_" + k: v for k, v in votes.items()},
                    **{
                        k + "_split": dissents(np.asarray(v), decision, prior)["split"]
                        if sum(map(len, types.values())) == len(votes)
                        else np.nan
                        for k, v in types.items()
                    },
                )
            )
            prior = decision
    finally:
        book.close()
    return pd.DataFrame(out).sort_values("meeting_date").reset_index(drop=True)
