"""Build the web slide deck and the one-pager / dashboard canvas from the recalculated workbook.

    python design/build_design.py        (from the repository root, after build.ps1)

Every figure is read from output/CEAT_Financial_Valuation_Model.xlsx through the same helpers as the tearsheet.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "design"))

import corp_kit as K  # noqa: E402

import build_tearsheet as T  # noqa: E402
from build_tearsheet import (AF, CLOSE, CLOSE_TXT, DC, F, FI, FLOOR, METHODS, ND, NP, PATHS, PD, QUARTERS, ROW, SENS, TC,  # noqa: E402
                             TRANCHE, VS, action, cash, outcome, pct, price, v)

FOOT = "Public filings and market data to 6 Nov 2026 · financing terms and forecasts are analyst assumptions · not investment advice"
YEARS = [f"FY{y}E" for y in range(27, 32)]
ncd = ROW["ncd"]
cases = [[v(F, f"A{r}"), v(F, f"B{r}"), cash(v(F, f"C{r}")), cash(v(F, f"E{r}")), cash(v(F, f"H{r}"))] for r in range(4, 9)]
cases.append([f"NCD {cash(v(NP, 'B25'))}", v(NP, f"B{ncd}"), cash(v(NP, f"C{ncd}")), cash(v(NP, f"D{ncd}")), cash(v(NP, f"E{ncd}"))])
dcf, close_gap = v(ND, "B36"), v(ND, "B36") / CLOSE - 1
af = lambda r: [v(AF, c + str(r)) for c in "BCDEF"]  # noqa: E731
sales, ebitda, ocf, invcf, closing = af(4), af(5), af(13), af(14), af(16)
margin = [e / s for e, s in zip(ebitda, sales, strict=True)]
comps = [(nm, r) for nm, r in (("MRF", 5), ("Apollo", 6), ("JK Tyre", 7), ("CEAT", 8))]
comp_rows = [[nm] + [T.mult(v(TC, f"{c}{r}")) for c in "NOPQ"] for nm, r in comps] + \
            [["Peer median"] + [T.mult(v(TC, f"{c}17")) for c in "BCDE"]]
sens_rows = [[v(ND, f"D{r}"), pct(v(ND, f"E{r}")), pct(v(ND, f"F{r}")), pct(v(ND, f"G{r}")), price(v(ND, f"H{r}"))] for r in range(25, 33)]
val_bars = sorted([(f"{m} (P25 {lo:,.0f} · P75 {hi:,.0f})", mid, f"₹{mid:,.0f}", "blue") for m, lo, mid, hi in METHODS], key=lambda r: -r[1])
val_bars += [("Normalized DCF", dcf, price(dcf), "navy"), ("Close, 6 Nov 2026", CLOSE, CLOSE_TXT, "amber")]
path_rows = [[k] + [cash(x) for x in vals] for k, vals in PATHS.items()]
fc_rows = [["Sales"] + [f"{x:,.0f}" for x in sales], ["Operating EBITDA"] + [f"{x:,.0f}" for x in ebitda],
           ["EBITDA margin"] + [pct(x) for x in margin], ["Operating cash"] + [f"{x:,.0f}" for x in ocf],
           ["Investing cash"] + [f"{x:,.0f}" for x in invcf], ["Closing cash"] + [f"{x:,.0f}" for x in closing]]

slides = [
    {"type": "cover", "id": "cover", "eyebrow": "Expansion financing and valuation · NSE: CEATLTD",
     "title": ["CEAT Limited", "Capacity tranche funding"],
     "lede": f"Can CEAT pay for a {cash(TRANCHE)} capacity tranche on schedule without breaking a {cash(FLOOR)} cash floor? Valuation date 6 November 2026",
     "tag": "Independent public-information analysis · forecasts and financing terms are analyst assumptions"},
    {"type": "kpi", "id": "summary", "eyebrow": "Recommendation", "title": f"{outcome().capitalize()}: the tranche cannot be paid on time from internal cash",
     "cards": [("Self-funded on schedule", cash(v(F, "G4")), f"of the {cash(TRANCHE)} tranche"),
               ("First quarter below floor", v(F, "B4"), f"{cash(FLOOR)} cash floor"),
               ("Peak bridge on time", cash(v(F, "C4")), f"cash falls to {cash(v(F, 'E4'))} before it"),
               ("Normalized DCF", price(dcf), f"vs {CLOSE_TXT} close ({close_gap:+.1%})")],
     "points": [action(),
                f"Delay cuts the peak bridge to {cash(v(F, 'C5'))}, but the core plan still breaches the floor.",
                f"A {cash(v(NP, 'B25'))} five-year NCD at {v(NP, 'B27') * 100:.2f}% cuts the peak bridge to {cash(v(NP, f'C{ncd}'))}; it does not close the gap."]},
    {"type": "table", "id": "funding", "eyebrow": "Funding cases, 18 months to March 2028", "title": "Every case still needs a bridge facility",
     "header": ["Case", "First gap", "Peak bridge", "Cash before bridge (low)", "Peak loans"], "widths": [30, 14, 18, 22, 16], "hl": 0, "rows": cases,
     "points": [f"External adds an illustrative {cash(v(FI, 'B28'))} term issue; it leaves {cash(v(F, 'E6'))} at the base trough.",
                "Stress adds an eight-point commodity step, 40% recovery and 10% nonrenewal of residual debt. Peak loans exclude leases."]},
    {"type": "table", "id": "cashpath", "eyebrow": "Quarter-end cash before a bridge", "title": f"On time, cash first breaks the {cash(FLOOR)} floor in {v(F, 'B4')}",
     "header": ["Case"] + [str(q) for q in QUARTERS], "widths": [22] + [13] * 6, "hl": 0, "rows": path_rows,
     "points": ["Quarter-end cash from reported September balances; intra-quarter stress is not observable.",
                "Negative cash measures an unfunded requirement, not a balance the company could hold."]},
    {"type": "split", "id": "ncd", "eyebrow": "Sixth funding case · NCD", "title": f"A five-year NCD prices at {T.rate(v(NP, 'E21'))}–{T.rate(v(NP, 'F21'))}",
     "header": ["Tenor", "CCIL G-sec", "Spread (bp)", "Indicative coupon"], "widths": [18, 22, 28, 32], "hl": 1,
     "rows": [["3-year", T.rate(v(NP, "B20")), f"{v(NP, 'C20'):,.0f}–{v(NP, 'D20'):,.0f}", f"{T.rate(v(NP, 'E20'))}–{T.rate(v(NP, 'F20'))}"],
              ["5-year", T.rate(v(NP, "B21")), f"{v(NP, 'C21'):,.0f}–{v(NP, 'D21'):,.0f}", f"{T.rate(v(NP, 'E21'))}–{T.rate(v(NP, 'F21'))}"]],
     "side_cards": [("Case terms", f"{cash(v(NP, 'B25'))} at {v(NP, 'B27') * 100:.2f}%"),
                    ("Peak bridge", f"{cash(v(NP, 'C45'))} → {cash(v(NP, f'C{ncd}'))}"),
                    ("FY28 EBITDA / interest", T.mult(v(NP, f"G{ncd}"))),
                    ("Net debt / EBITDA FY28", T.mult(v(NP, f"H{ncd}")))]},
    {"type": "bars", "id": "valuation", "eyebrow": "Valuation, ₹ per share", "title": f"The normalized DCF sits {abs(close_gap):.1%} below the close",
     "rows": val_bars, "note": "FY26 peer multiples: median value per CEAT share, with the P25–P75 range in the label. Peers: MRF, Apollo, JK Tyre."},
    {"type": "table", "id": "dcf", "eyebrow": "Normalized DCF sensitivity", "title": f"{price(min(SENS))} to {price(max(SENS))} across eight one-way tests",
     "header": ["Test", "WACC", "Growth", "Incremental ROIC", "₹ / share"], "widths": [36, 16, 16, 16, 16], "hl": 0, "rows": sens_rows,
     "points": [f"Peer-beta WACC of {pct(v(PD, 'B20'))} gives {price(v(ND, 'H26'))}.",
                f"{v(ND, 'B32') / v(ND, 'B33') * 100:.0f}% of enterprise value is terminal value."]},
    {"type": "table", "id": "comps", "eyebrow": "Trading comparables, FY26", "title": f"Peer median EV / EBITDA of {T.mult(v(TC, 'C17'))}",
     "header": ["", "EV / sales", "EV / EBITDA", "EV / EBIT", "P / E"], "widths": [32, 17, 17, 17, 17], "hl": 3, "rows": comp_rows,
     "points": [f"Excluding MRF, Apollo or JK in turn gives {price(v(PD, 'C14'))}, {price(v(PD, 'C15'))} or {price(v(PD, 'C16'))} per CEAT share.",
                "The wide dispersion supports using the median and publishing the interval."]},
    {"type": "kpi", "id": "implied", "eyebrow": "What the close requires", "title": f"The market prices a {pct(v(ND, 'B42'))} FY31 EBITDA margin against {pct(v(ND, 'B38'))} in the base case",
     "cards": [("Implied FY31 margin", pct(v(ND, "B42")), f"base case {pct(v(ND, 'B38'))}"),
               ("Margin uplift", f"{v(ND, 'B41') * 10000:,.0f} bp", "phased through FY31"),
               ("FY31 UFCF required", cash(v(ND, "B43")), f"vs {cash(v(ND, 'B37'))} modeled"),
               ("Value at implied margin", price(v(ND, "B47")), f"close {CLOSE_TXT}")],
     "points": [f"The test holds sales and reinvestment on the same path; FY32 reinvestment rises to {cash(v(ND, 'B45'))}.",
                f"The original annual model would need {pct(v(ND, 'B51'))} against its {pct(v(DC, 'F7'))} base."]},
    {"type": "table", "id": "forecast", "eyebrow": "On-time forecast, ₹ crore", "title": f"Sales grow to ₹{sales[-1]:,.0f}cr by FY31E at a {pct(margin[-1])} margin",
     "header": ["", *YEARS], "widths": [30] + [14] * 5, "hl": 2, "rows": fc_rows,
     "points": ["Forecasts are analyst assumptions built on reported FY26 and H1 FY27 results; they are not company guidance."]},
    {"type": "recs", "id": "conditions", "eyebrow": "Release conditions", "title": "Hold the discretionary spend until funding is committed",
     "boxes": [("Before signing equipment orders", ["Documented term funding availability.", f"Monthly cash forecasts that clear the {cash(FLOOR)} floor.",
                                                    "Committed downside liquidity coverage.", "If any of these fails, hold the discretionary spend."]),
               ("Re-underwrite if", ["The Q3 raw-material basket rises more than the 3–3.5% management outlook.",
                                     "Collection or inventory days run above the modelled path."])]},
    {"type": "points", "id": "method", "dark": True, "eyebrow": "Methodology", "title": "A quarterly three-statement model built from filings",
     "points": ["660 inputs traced to filing, page, reporting unit and conversion; 82 dated sources.",
                "Quarterly cash path from reported September balances through March 2028, with six funding cases.",
                "Normalized DCF, trading comparables and a market-implied margin test, all live formulas in a 34-sheet workbook.",
                "NCD pricing from AA/AA+ tyre-sector issues over the CCIL zero-coupon curve.",
                "2,821 independent checks recompute the published figures."]},
]
K.deck(ROOT / "design" / "slides", "CEAT Limited - expansion financing and valuation", slides, FOOT,
       [("Decision", "cover"), ("Funding cases and NCD", "funding"), ("Valuation", "valuation"), ("Forecast and conditions", "forecast")])

kp = [("Self-funded on time", cash(v(F, "G4")), f"of {cash(TRANCHE)} tranche"), ("Peak bridge", cash(v(F, "C4")), "on-time schedule"),
      ("First breach", str(v(F, "B4")), f"{cash(FLOOR)} floor"), ("NCD coupon", f"{v(NP, 'B27') * 100:.2f}%", "5-year, top of range"),
      ("Normalized DCF", price(dcf), f"close {CLOSE_TXT}")]
short_cases = (["Case", "First gap", "Peak bridge"], [r[:3] for r in cases])
onepager = {"page_title": "CEAT funding decision summary", "h": 1200, "board": "Committee one-pager", "eyebrow": "CEAT Limited · Investment committee summary",
            "title": "Defer the capacity tranche: the funding plan is short", "subline": f"NSE: CEATLTD · valuation date 6 November 2026 · consolidated, ₹ crore",
            "rec_title": "Decision", "rec_lines": [(f"{outcome()}.", ""), ("Peak bridge:", f"{cash(v(F, 'C4'))} on time, {cash(v(F, 'C8'))} funded stress")],
            "kpis": kp,
            "left": [{"title": "Funding cases", "table": short_cases},
                     {"title": "NCD case", "table": (["Measure", "Value"], [["Size and coupon", f"{cash(v(NP, 'B25'))} at {v(NP, 'B27') * 100:.2f}%"],
                                                                            ["Peak bridge", f"{cash(v(NP, 'C45'))} → {cash(v(NP, f'C{ncd}'))}"],
                                                                            ["FY28 EBITDA / interest", T.mult(v(NP, f"G{ncd}"))]])}],
            "right": [{"title": "Value per share", "bars": [(lab.split(" (")[0], val, disp) for lab, val, disp, _ in val_bars]},
                      {"title": "What the close requires", "table": (["Measure", "Value"], [["FY31 EBITDA margin: base / implied", f"{pct(v(ND, 'B38'))} / {pct(v(ND, 'B42'))}"],
                                                                                           ["FY31 UFCF: modeled / required", f"{cash(v(ND, 'B37'))} / {cash(v(ND, 'B43'))}"],
                                                                                           ["WACC / growth / ROIC", f"{pct(v(ND, 'B24'))} / {pct(v(ND, 'B25'))} / {pct(v(ND, 'B26'))}"]])}],
            "risks_title": "Lowest quarter-end cash before a bridge",
            "risks": [(k, cash(min(vals)), f"{QUARTERS[vals.index(min(vals))]}") for k, vals in PATHS.items()],
            "boxes": [("Release conditions", f"Documented term funding · monthly forecasts clearing {cash(FLOOR)} · committed downside backstop"),
                      ("Assumptions", "Tranche, cash floor, bridge and financing terms are analyst assumptions, not company covenants")],
            "foot": FOOT}
dash = {"page_title": "CEAT model dashboard redesign", "h": 1400, "board": "Model dashboard redesign", "brand": "CEAT · Expansion financing model",
        "tag": "6 Nov 2026", "toggles": ["On time", "Delay", "External", "Stress"], "toggle_label": "Funding case",
        "nav": ["Funding Decision", "Cover & Dashboard", "Funding Inputs", "FY Forecast", "Normalized DCF", "Valuation Summary",
                "Trading Comps", "Peer Diagnostics", "NCD case", "Sources & Assumptions"],
        "side_note": ("Independent checks", "2,821 checks", "Every published figure recomputed from the evidence register"),
        "title": "Funding decision", "subline": f"{cash(TRANCHE)} capacity tranche · {cash(FLOOR)} cash floor · quarters to March 2028",
        "alert": (f"{outcome().capitalize()}.", f"{cash(v(F, 'G4'))} of the tranche is self-funded on time; first breach {v(F, 'B4')}."),
        "kpis": [("Peak bridge", cash(v(F, "C4")), "on time"), ("Delayed", cash(v(F, "C5")), "peak bridge"), ("Funded stress", cash(v(F, "C8")), "peak bridge"),
                 ("NCD case", cash(v(NP, f"C{ncd}")), "peak bridge"), ("Normalized DCF", price(dcf), f"{close_gap:+.1%} vs close"),
                 ("Implied margin", pct(v(ND, "B42")), f"FY31, base {pct(v(ND, 'B38'))}")],
        "chart": {"title": "Operating EBITDA, on-time case", "sub": f"₹ crore · margin {pct(margin[0])} in FY27E to {pct(margin[-1])} in FY31E",
                  "labels": YEARS, "ticks": YEARS, "series": [("Operating EBITDA", ebitda, K.BLUE)]},
        "rows": [[{"title": "Funding cases", "table": short_cases}, {"title": "Value per share", "bars": [(lab.split(" (")[0], val, disp) for lab, val, disp, _ in val_bars]}],
                 [{"title": "Trading comps, FY26", "table": (["", "EV / EBITDA", "P / E"], [[r[0], r[2], r[4]] for r in comp_rows])},
                  {"title": "NCD pricing", "table": (["Tenor", "G-sec", "Coupon"], [["3-year", T.rate(v(NP, "B20")), f"{T.rate(v(NP, 'E20'))}–{T.rate(v(NP, 'F20'))}"],
                                                                                   ["5-year", T.rate(v(NP, "B21")), f"{T.rate(v(NP, 'E21'))}–{T.rate(v(NP, 'F21'))}"]])}]],
        "foot": FOOT}
K.canvas(ROOT / "design" / "canvas", "CEAT - Committee One-Pager and Dashboard Design", onepager, dash)
print("built")
