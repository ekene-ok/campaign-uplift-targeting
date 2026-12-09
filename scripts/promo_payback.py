"""If the email carried a discount, who would it be worth giving it to?

A discount is paid on every order from the people who get it, including orders they would have placed anyway.
The randomised test shows how many orders the men's email caused in each group (against the no-email group),
so it shows how much of a discount would go to orders that were coming regardless.

For each group of customers, by months since their last purchase:
- incremental orders per 1,000 customers (men's email minus no email)
- share of orders after the email that it actually caused
- discount cost per extra order, if every buyer got 20% off
- break-even discount: the largest discount the extra spend could pay for at a 40% margin

Assumption, stated plainly: the email's effect is taken as observed. A real discount would likely lift response
further, so these costs are an upper bound on the waste, and the comparison between groups is the useful part.
The test tracked two weeks, so it cannot show whether orders were pulled forward from later; see the README.

Usage (repo root):  python scripts/promo_payback.py
"""
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
DISCOUNT, MARGIN, BOOT, SEED = 0.20, 0.40, 2000, 42
GROUPS = {"Recent: 1 to 6 months": (1, 6), "Lapsed: 7 to 12 months": (7, 12), "1 to 3 months": (1, 3), "4 to 6 months": (4, 6), "7 to 9 months": (7, 9), "10 to 12 months": (10, 12)}


def measure(t, c):
    ct, cc, st, sc = t.conversion.mean(), c.conversion.mean(), t.spend.mean(), c.spend.mean()
    extra = ct - cc
    return {"incremental_orders_per_1000": extra * 1000,
            "share_of_orders_caused": extra / ct if ct else np.nan,
            "discount_cost_per_extra_order": DISCOUNT * st / extra if extra > 0 else np.nan,
            "breakeven_discount": MARGIN * (st - sc) / st if st else np.nan}


def main():
    rng = np.random.default_rng(SEED)
    con = duckdb.connect()
    h = con.execute(f"SELECT recency, segment, conversion, spend FROM read_csv_auto('{ROOT / 'data/raw/hillstrom.csv'}') "
                    "WHERE segment IN ('Mens E-Mail', 'No E-Mail')").df()
    rows = []
    for name, (lo, hi) in {"All customers": (1, 12), **GROUPS}.items():
        g = h[(h.recency >= lo) & (h.recency <= hi)]
        t, c = g[g.segment == "Mens E-Mail"], g[g.segment == "No E-Mail"]
        est = measure(t, c)
        boots = [measure(t.sample(len(t), replace=True, random_state=rng.integers(1e9)),
                         c.sample(len(c), replace=True, random_state=rng.integers(1e9))) for _ in range(BOOT)]
        b = pd.DataFrame(boots)
        row = {"months_since_last_purchase": name, "customers": len(g)}
        for k, v in est.items():
            row[k] = round(v, 4)
            row[k + "_low"] = round(b[k].quantile(0.025), 4)
            row[k + "_high"] = round(b[k].quantile(0.975), 4)
        rows.append(row)
    # Is the gap between recent and lapsed customers real? Bootstrap the difference in share of orders caused
    def split(lo, hi):
        g = h[(h.recency >= lo) & (h.recency <= hi)]
        return g[g.segment == "Mens E-Mail"], g[g.segment == "No E-Mail"]
    (rt, rc), (lt, lc) = split(1, 6), split(7, 12)
    diffs = []
    for _ in range(BOOT):
        r = measure(rt.sample(len(rt), replace=True, random_state=rng.integers(1e9)), rc.sample(len(rc), replace=True, random_state=rng.integers(1e9)))
        l = measure(lt.sample(len(lt), replace=True, random_state=rng.integers(1e9)), lc.sample(len(lc), replace=True, random_state=rng.integers(1e9)))
        diffs.append(l["share_of_orders_caused"] - r["share_of_orders_caused"])
    d = pd.Series(diffs)
    gap = measure(lt, lc)["share_of_orders_caused"] - measure(rt, rc)["share_of_orders_caused"]
    pd.DataFrame([{"comparison": "Lapsed minus recent: share of orders caused", "estimate": round(gap, 4),
                   "low": round(d.quantile(0.025), 4), "high": round(d.quantile(0.975), 4)}]).to_csv(OUT / "promo_payback_gap.csv", index=False)
    print(f"gap {gap:.3f} ({d.quantile(0.025):.3f} to {d.quantile(0.975):.3f})")
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "promo_payback.csv", index=False)
    show = ["months_since_last_purchase", "customers", "incremental_orders_per_1000", "share_of_orders_caused",
            "share_of_orders_caused_low", "share_of_orders_caused_high", "discount_cost_per_extra_order",
            "discount_cost_per_extra_order_low", "discount_cost_per_extra_order_high", "breakeven_discount"]
    print(out[show].to_string(index=False))


if __name__ == "__main__":
    main()
