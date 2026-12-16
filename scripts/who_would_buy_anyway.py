"""Who would have come anyway? Ranking customers by how likely they are to act, against what the contact causes.

Sales teams often send their effort to the customers most likely to buy. The randomised test shows how much of
that activity the contact actually causes. A model trained only on the no-email group predicts how likely each
customer is to visit with no email at all (5-fold cross-fitting, so no customer is scored by a model that saw
them). Customers are split into fifths by that likelihood, and for each fifth:
- visit rate with the men's email and with no email
- extra visits the email caused per 100 customers (uplift), with a 95% bootstrap interval
- share of visits after the email that would have happened anyway (no-email rate / email rate)
- how much a "results from contacted customers" report would overstate the email's effect (email rate / uplift)

Visits are used because purchases are too rare per fifth to read reliably, as elsewhere in this repo.
The same logic applies to account managers: a call to an account that was going to buy gets credit for the sale.

Writes results/who_would_buy_anyway.csv. Usage (repo root): python scripts/who_would_buy_anyway.py
"""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import KFold

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
SEED, BOOT = 42, 2000
FIFTHS = ["Least likely", "Second", "Middle", "Fourth", "Most likely"]


def baseline_likelihood(h):
    X = pd.get_dummies(h[["recency", "history", "mens", "womens", "newbie", "zip_code", "channel"]],
                       columns=["zip_code", "channel"], dtype=float)
    X["log_history"] = np.log1p(h.history)
    control = (h.segment == "No E-Mail").values
    p = np.zeros(len(h))
    for train, test in KFold(5, shuffle=True, random_state=SEED).split(h):
        fit = train[control[train]]
        model = LogisticRegression(max_iter=2000).fit(X.iloc[fit], h.visit.iloc[fit])
        p[test] = model.predict_proba(X.iloc[test])[:, 1]
    return p


def main():
    h = pd.read_csv(ROOT / "data" / "raw" / "hillstrom.csv")
    h = h[h.segment.isin(["Mens E-Mail", "No E-Mail"])].reset_index(drop=True)
    h["likelihood"] = baseline_likelihood(h)
    h["fifth"] = pd.qcut(h.likelihood.rank(method="first"), 5, labels=FIFTHS)
    rng = np.random.default_rng(SEED)

    rows = []
    for name, g in h.groupby("fifth", observed=True):
        t = g.loc[g.segment == "Mens E-Mail", "visit"].to_numpy()
        c = g.loc[g.segment == "No E-Mail", "visit"].to_numpy()
        boots = [rng.choice(t, len(t)).mean() - rng.choice(c, len(c)).mean() for _ in range(BOOT)]
        rows.append({"fifth": name, "customers": len(g), "visit_rate_email": round(t.mean(), 4),
                     "visit_rate_no_email": round(c.mean(), 4),
                     "extra_visits_per_100": round((t.mean() - c.mean()) * 100, 1),
                     "extra_low": round(np.percentile(boots, 2.5) * 100, 1),
                     "extra_high": round(np.percentile(boots, 97.5) * 100, 1),
                     "share_would_visit_anyway": round(c.mean() / t.mean(), 3),
                     "report_overstates_by": round(t.mean() / (t.mean() - c.mean()), 1)})
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "who_would_buy_anyway.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
