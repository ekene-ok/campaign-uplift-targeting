"""README charts in the portfolio chart style: one message per chart, one highlight colour, short direct labels."""
from pathlib import Path
import sys
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
import brand_style as b

ROOT = Path(__file__).resolve().parents[1]
RES, OUT = ROOT / "results", ROOT / "charts"
OUT.mkdir(exist_ok=True)
HL = b.PROJECT["campaign-uplift-targeting"]
SRC = "Kevin Hillstrom MineThatData email test, 64,000 customers; policy results on a held-out 30%"

# Chart 1: one email does almost all the work
pol = pd.read_csv(RES / "policy_comparison.csv").set_index("policy")
base = pol.loc["Email nobody", "visits_per_1000"]
keys = ["Womens email to everyone", "Mens email to everyone", "Model picks the email, everyone"]
vals = [pol.loc[k, "visits_per_1000"] - base for k in keys]
gain = pd.read_csv(RES / "is_the_difference_real.csv").iloc[0]
fig, ax = b.chart(height=4.0, label_in=1.75)
b.hbar(ax, ["Women's email", "Men's email", "Model picks"], vals, {1}, lambda v: f"+{v:.0f}", HL,
       sublabels=["sent to everyone", "sent to everyone", "best email for each person"], room=0.45)
b.titles(fig, "Sending one email to everyone gets almost all the lift",
         f"Extra site visits per 1,000 customers, against no email. The model's extra {gain.estimate:.0f} could be noise")
b.credit(fig, SRC)
b.note_after(ax, f"+{vals[1]:.0f}", "one email, no model needed")
b.save(fig, OUT / "01_one_email_does_the_work.png")

# Chart 2: what a targeting model adds over the best choice without one
be = pd.read_csv(RES / "breakeven_curve.csv")
v = float(pd.read_csv(RES / "value_per_visit.csv").iloc[0, 0])
be["cost"] = be.cost_per_contact_in_visits * v
be = be[be.cost <= 1.6]
be["no_model"] = be.net_visits_send_all.clip(lower=0) * v   # email everyone, or skip once that loses money
be["model"] = be.net_visits_targeted * v
cross = be.iloc[0].net_visits_send_all / 1000 * v
fig, ax = b.chart(height=4.6, label_in=0.45, xaxis=True, right_in=0.4)
ax.fill_between(be.cost, be.no_model, be.model, where=be.model >= be.no_model, color=HL, alpha=0.15, linewidth=0)
ax.plot(be.cost, be.no_model, color=b.CONTEXT, linewidth=2.2)
ax.plot(be.cost, be.model, color=HL, linewidth=2.4)
ax.axvline(cross, color=b.HAIRLINE, linewidth=1)
ax.text(cross + 0.03, 760, f"${cross:.2f}: a mass\nsend stops paying", fontsize=9.5, color=b.MUTED, va="top")
ax.text(0.3, 640, "With the model", fontsize=b.VALUE, color=HL)
ax.text(0.06, 330, "Without a model", fontsize=b.VALUE, color=b.MUTED)
ax.set_xlim(0, 1.6)
ax.set_ylim(0, 880)
ax.set_xticks([0, 0.5, 1.0, 1.5])
ax.set_xticklabels(["$0", "$0.50", "$1.00", "$1.50"])
ax.set_yticks([400, 800])
ax.set_yticklabels(["$400", "$800"])
ax.set_xlabel("Cost per contact", fontsize=9.5, color=b.MUTED)
b.line_axes(ax)
b.titles(fig, "Picking who to contact adds little, whatever a contact costs",
         "Net revenue per 1,000 customers. Shaded: the extra from contacting only those a model picks")
b.credit(fig, SRC)
b.save(fig, OUT / "02_when_targeting_pays.png")
print("charts saved")

# Chart 3: a discount sent to recent buyers mostly pays for orders that were coming anyway
pp = pd.read_csv(RES / "promo_payback.csv").set_index("months_since_last_purchase")
rows = ["Recent: 1 to 6 months", "Lapsed: 7 to 12 months"]
anyway = [1 - pp.loc[r, "share_of_orders_caused"] for r in rows]
cost = [pp.loc[r, "discount_cost_per_extra_order"] for r in rows]
fig, ax = b.chart(height=3.4, label_in=2.0)
b.hbar(ax, ["Bought in last 6 months", "Last bought 7 to 12 months ago"], anyway, {0}, lambda v: f"{v:.0%}", HL,
       sublabels=[f"20% off costs ${c:.0f} per extra order" for c in cost], xmax=1.0, room=0.1)
b.titles(fig, f"Over half of recent buyers' orders would have happened without the email",
         "Share of orders after the men's email that would have come anyway, against the no-email group")
b.credit(fig, "Kevin Hillstrom MineThatData email test, men's email and no-email groups, 42,613 customers")
b.save(fig, OUT / "03_discount_waste_by_recency.png")

# Chart 4: the customers most likely to act are the ones a contact gets the most unearned credit for
w = pd.read_csv(RES / "who_would_buy_anyway.csv").iloc[::-1].reset_index(drop=True)
fig, ax = b.chart(height=4.2, label_in=2.4)
b.hbar(ax, list(w.fifth), list(w.share_would_visit_anyway), {0}, lambda v: f"{v:.0%}", HL, xmax=1.0, room=0.1,
       sublabels=[f"{r.extra_visits_per_100:.1f} extra visits per 100 emailed" for r in w.itertuples()])
b.titles(fig, "For customers most likely to visit, two-thirds of visits would have come anyway",
         "Share of visits after the men's email that would have happened without it, by likelihood to visit")
b.credit(fig, "Kevin Hillstrom MineThatData email test, men's email and no-email groups, 42,613 customers")
b.save(fig, OUT / "04_who_would_buy_anyway.png")
