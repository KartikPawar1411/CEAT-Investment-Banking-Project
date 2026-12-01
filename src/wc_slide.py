"""Slide 20: working capital and transaction banking. Appended after the NCD slide; slides 1–19 are unchanged."""
from committee import *
from wc_case import SHEET as WS, ROW


def p(col, key):
    return v(WS, col + str(ROW[key]))


def d(x):
    text = f'{x:.0f}'
    return '0' if text == '-0' else text.replace('-', '−')


def verdict():
    floor, low = cv(FI, 'B4'), cash(p('B', 'pre_low'))
    if p('B', 'reading') != 'CONSISTENT':
        return f"Selling receivables clears the {floor} floor on its own and contradicts the existing decision, {outcome()}. Escalate before relying on either."
    if p('B', 'result') == 'CLEARS FLOOR':
        return f"Selling receivables keeps quarter-end cash at or above the {floor} floor without a bridge. The existing decision, {outcome()}, stands."
    return (f"Working capital narrows the gap but does not close it: cash before a bridge still falls to {low} against the "
            f"{floor} floor. Supplier finance is already in use. The existing decision, {outcome()}, stands.")


def place_wc(kit):
    base, table, stat, note, txt = kit
    s = base(f"Selling {cash(p('B', 'size'))} of receivables cuts the peak bridge from {cash(p('C', 'on_time'))} to {cash(p('C', 'wc'))}",
             'Working capital and transaction banking',
             'Working Capital and WC sheets; AR26 consolidated notes 24, 25 and 42; Q2 FY27 earnings call p10; data/wc_inputs.csv.',
             verdict())
    stat(s, .64, 1.9, 3.87, f"{d(p('G', 'ccc'))} days", 'Cash conversion cycle, Sep 2026',
         f"DIO {d(p('G', 'dio'))} + DSO {d(p('G', 'dso'))} − DPO {d(p('G', 'dpo'))}. Supplier’s credit of "
         f"{cash(p('B', 'scf_now'))} already adds {d(p('D', 'scf_now'))} days to FY26 DPO.")
    stat(s, 4.68, 1.9, 3.87, f"{p('D', 'disc_need'):.1f} days", 'Receivables to sell to replace the bridge',
         f"{cash(p('B', 'bridge'))} is {p('E', 'disc_need'):.0%} of Q4 FY27 receivables. Bills discounted at March: "
         f"{cash(p('B', 'bills'))}.")
    stat(s, 8.73, 1.9, 3.87, cash(p('C', 'saved')), 'Peak bridge removed by the WC case',
         f"{cash(p('B', 'size'))} sold at {p('B', 'rate'):.2%} costs {cash(p('B', 'cost'))} a year. Management’s own "
         f"target frees {cash(p('B', 'mgmt_low'))}–{cash(p('B', 'mgmt_high'))}.")
    rows = [[label] + [d(p(c, key)) for c in 'BCDEFGH']
            for key, label in [('dio', 'Inventory days'), ('dso', 'Receivable days'), ('dpo', 'Payable days'),
                               ('ccc', 'Cash conversion cycle')]]
    table(s, .64, 4.28, 12.0, 1.56, ['Days', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'Sep-26', 'Mature'],
          rows, ratios=[1.9, 1, 1, 1, 1, 1, 1, 1], size=12)
    txt(s, .66, 5.90, 12, .26, 'Years: year-end balances over 365 days. Sep-26: Q2 flows over 92 days. Mature: model '
        'targets. Material cost basis for inventory and payables.', 10)
