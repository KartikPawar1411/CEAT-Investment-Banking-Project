# Working capital and transaction banking

This note asks how much of the ₹551cr on-time peak bridge working capital can fund. It covers the cash conversion cycle, supplier finance and receivables discounting. Research date: 1 December 2026. The model's valuation date (6 November 2026), the six existing cases and the decision are unchanged.

## Result

**Working capital narrows the gap but does not close it.** Selling ₹270cr of receivables from Q3 FY27 cuts the peak bridge from ₹551cr to ₹285cr. Cash before a bridge still falls to −₹184cr in Q4 FY27, against a ₹100cr floor. That agrees with the existing decision, DEFER / RESIZE FUNDING, which this work does not alter.

### Cash conversion cycle, days

| | FY22 | FY23 | FY24 | FY25 | FY26 | Sep-26 | Model mature |
|---|---|---|---|---|---|---|---|
| Inventory (DIO) | 79 | 56 | 61 | 63 | 69 | 77 | 72 |
| Receivables (DSO) | 45 | 42 | 39 | 46 | 43 | 38 | 38 |
| Payables (DPO) | 131 | 112 | 123 | 121 | 132 | 115 | 108 |
| **Cycle** | **−6** | **−14** | **−23** | **−13** | **−21** | **0** | **2** |
| DPO excl. supplier's credit | | | | 121 | 113 | | |

- **Year columns** use year-end balances over 365 days of flow.
- **Sep-26** uses September balances over Q2 flow × 92 days, which is the model's opening.
- Inventory and payable days are measured on material cost, including purchases and the change in inventory.

Suppliers have funded CEAT's cycle for five years. By September 2026 the cycle had closed to about zero:

- Inventory rose to 77 days, from imported raw-material buffers and higher input prices.
- Payables fell to 115 days.

The CFO describes the same move on the Q2 call (p10). Standalone working capital was about ₹270cr positive at end-September, against "closer to zero or negative" before.

### Funding freed against the ₹551cr bridge

These are first-order releases at the Q4 FY27 trough, on On-time flows. Q4 FY27 sales are ₹5,256cr and material cost is ₹3,370cr.

| Lever | Cash freed, ₹cr | Share of bridge | Days moved |
|---|---|---|---|
| One day of receivables | 57 | 10% | 1 |
| One day of inventory or payables | 37 | 7% | 1 |
| Receivables discounting sized to the bridge (25% of Q4 receivables) | 551 | 100% | 9.6 DSO |
| Supplier finance sized to the bridge (13% of Q4 payables) | 551 | 100% | 15.0 DPO |
| Hold September payable days instead of the On-time drift | 83 | 15% | 2.3 DPO |
| Management's WC target met (₹270cr → ₹100cr / → 0) | 170–270 | 31–49% | |
| *Memo: bills already discounted, Mar 2026* | *42* | | |
| *Memo: supplier's credit already in payables, Mar 2026* | *493* | | *19 DPO* |

The management target applies to the standalone business, so it is not additive with the levers above it. The memo rows are already in the opening balance sheet, so they are not new money.

### WC case: ₹270cr of receivables sold

The case is On time with receivables ₹270cr lower from Q3 FY27, kept sold through FY31. The discount cost is charged with interest at 9.31%, which is ₹25cr a year.

| 18 months to Mar 2028 | First floor breach | Peak bridge | Pre-bridge low | Peak gross loans | FY28 interest |
|---|---|---|---|---|---|
| On time | Q3 FY27 | 551 | −444 | 4,237 | 371 |
| WC (₹270cr sold) | Q3 FY27 | 285 | −184 | 3,971 | 368 |

The bridge falls by ₹266cr, slightly less than the ₹270cr sold, because of the discount cost. It still reaches ₹285cr in Q4 FY27 and is needed again in Q2 FY29 (₹111cr), the trademark payment quarter.

## Why supplier finance is not the answer

- **It is already in use.** AR26 note 25 shows ₹493cr of supplier's credit inside March 2026 trade payables. It runs to 180 days from invoice and was nil a year earlier, so it explains most of FY26's ₹708cr rise in payables. Stripping it out, FY26 payable days fall from 132 to 113. There is also ₹16cr of MSME invoices factored through C2treds.
- **Agencies count it as debt.** India Ratings' net adjusted leverage includes supplier credit and raw-material bill discounting. More supplier finance moves cash into the bridge quarter but does not improve the rated leverage the NCD note discusses.
- **The model already assumes payables shrink.** Payables drift from 115 to 108 days. Holding September days through supplier finance would keep ₹83cr at the Q4 FY27 trough, and more later. Replacing the bridge outright would take 15 extra payable days.

## Receivables discounting

Of the two, receivables discounting is the larger lever:

- **Size.** Selling about 9.6 days of sales (₹551cr, a quarter of Q4 FY27 receivables) would replace the trough bridge. CEAT discounted only ₹42cr of bills at March 2026 (AR26 note 42(a), contingent liability), so the programme would be about 13 times today's.
- **Cost.** No bill-discounting rate is disclosed. The case uses the top of the FY26 cash credit / WCDL range, 6.12–9.31% (AR26 note 24(a)). That is cheaper than the model's 10.5% illustrative bridge. Commercial paper cost 5.90–7.58% in FY26.
- **Liquidity.** India Ratings puts average use of the ₹5bn consortium fund-based limits at 45.8%. The model does not count undrawn limits as liquidity, and neither does this note.

## Method

1. **Cycle.** Computed from `data/processed/ceat_statements.csv` (AR22–AR26 and the October board outcome). The workbook formulas read the Historical sheets; `src/wc_analysis.py` recomputes them independently.
2. **Levers.** Each lever is a day change multiplied by On-time Q4 FY27 flow / 92, compared with `'Funding Decision'!C4`.
3. **Case.** `src/wc_case.py` runs the same quarterly engine as the other cases. Only two rows differ from On time: receivables (less the amount sold) and interest (plus the discount cost). Controls prove that sales to EBIT, inventory and payables equal On time in every quarter.
4. **Size.** ₹270cr is an analyst choice: all of the standalone working capital management aims to remove. It is the most favourable reading of management's guidance.

## Sources

All sources are in `data/wc_inputs.csv` with URL, date and page:

- **CEAT Integrated Annual Report 2025-26**, consolidated notes:
  - Note 24(a)/(b): facility and CP rates (PDF p161)
  - Note 25: supplier finance (PDF p161)
  - Note 42(a): bills discounted (PDF p169)
- **CEAT Q2 FY27 earnings call**, 15 October 2026, pp7, 10 and 11
- **India Ratings rationale**, 3 July 2026

Nothing needed manual entry.

## Limitations

- **Static levers.** The lever table is first-order. It ignores interest and tax feedback, which the WC case includes.
- **Scope mismatch.** Management's target is standalone. Consolidated working capital will structurally carry more as CAMSO customer servicing moves in-house (call p11).
- **Accounting.** Derecognition is assumed, as CEAT treats its bills discounted today. A with-recourse programme kept on balance sheet would be borrowing, not a working-capital release.
- **Programme risk.** Discounting moves cash forward once. Keeping ₹270cr outstanding needs a committed programme, and rating agencies may add it back to debt.
- **Basis.** September days use one quarter's flows and are seasonal. They are not directly comparable with year-end ratios or with India Ratings' −11 day FY26 cycle.
- **Rate.** The discount rate is a March 2026 facility range, not a quote.

## Where things are

- **Workbook:** sheets `Working Capital` (cycle, sourced facts, levers, case comparison, controls) and `WC` (the case).
- **Deck:** slide 20.
- **Code:** `src/wc_analysis.py`, `src/wc_case.py`, `src/wc_slide.py`, `src/verify_wc.py`.
- **Tests:** `.venv\Scripts\python.exe -m pytest -q`.
