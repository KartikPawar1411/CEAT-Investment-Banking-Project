"""Rebuild the working-capital analysis and the WC case outside the workbook formulas, then compare."""
import math
from results import *
from committee import F, FI
from wc_case import CASE, SHEET as WS, ROW, FACT
import wc_analysis as wa


def verify():
    count = 0

    def eq(x, y, what=''):
        nonlocal count
        assert math.isclose(x, y, abs_tol=1e-6, rel_tol=1e-9), (what, x, y)
        count += 1

    def ok(test, what):
        nonlocal count
        assert test, what
        count += 1

    def p(col, key):
        return v(WS, col + str(ROW[key]))

    def ot(addr):
        return v('On time', addr)

    # 1. Cash conversion cycle from the statements CSV; mature days from Funding Inputs.
    hist, inputs = wa.history(), wa.load_inputs()
    for col, period in zip('BCDEFG', wa.YEARS + ['Sep-26']):
        for key in ['dio', 'dso', 'dpo', 'ccc']:
            eq(p(col, key), hist[period][key], f'{key} {period}')
    for key, src in [('dio', 'B24'), ('dso', 'B23'), ('dpo', 'B25')]:
        eq(p('H', key), v(FI, src), 'mature days')
    eq(p('H', 'ccc'), v(FI, 'B24') + v(FI, 'B23') - v(FI, 'B25'))
    s = wa.statements()
    for col, year, key in [('E', 'FY25', 'supplier_credit_mar25'), ('F', 'FY26', 'supplier_credit_mar26')]:
        pay = float(s['Payables MSME'][year]) + float(s['Payables others'][year])
        eq(p(col, 'dpo_ex'), wa.days(pay - wa.value(inputs, key), hist[year]['cost'], 365), 'DPO ex supplier credit')
    for key, r in FACT.items():
        eq(v(WS, f'B{r}'), wa.value(inputs, key), key)
        ok(inputs[key]['source_url'].startswith('https://'), f'{key} is sourced')

    # 2. Lever sizing against the On-time bridge, from the On-time sheet.
    bridge, sales, cost = v(F, 'C4'), ot('D12'), ot('D13')
    eq(p('B', 'bridge'), bridge)
    eq(p('B', 'day_rec'), wa.release(1, sales)); eq(p('B', 'day_cost'), wa.release(1, cost))
    eq(p('D', 'disc_need'), wa.days_needed(bridge, sales)); eq(p('E', 'disc_need'), bridge / ot('D24'))
    eq(p('D', 'scf_need'), wa.days_needed(bridge, cost)); eq(p('E', 'scf_need'), bridge / ot('D25'))
    eq(p('D', 'hold_dpo'), hist['Sep-26']['dpo'] - ot('D70'))
    eq(p('B', 'hold_dpo'), wa.release(hist['Sep-26']['dpo'] - ot('D70'), cost))
    eq(p('B', 'mgmt_low'), wa.value(inputs, 'mgmt_standalone_wc_sep26') - wa.value(inputs, 'mgmt_target_wc_high'))
    eq(p('B', 'mgmt_high'), wa.value(inputs, 'mgmt_standalone_wc_sep26') - wa.value(inputs, 'mgmt_target_wc_low'))
    for key in ['disc_need', 'scf_need', 'hold_dpo', 'mgmt_low', 'mgmt_high']:
        eq(p('C', key), p('B', key) / bridge, 'share of bridge')
    eq(p('D', 'scf_now'), wa.days(wa.value(inputs, 'supplier_credit_mar26'), hist['FY26']['cost'], 365))

    # 3. The integrated case: receivables lower by the amount sold, discount cost in interest, all else On time.
    size, rate = p('B', 'size'), p('B', 'rate')
    eq(size, wa.value(inputs, 'case_release_size')); eq(rate, wa.value(inputs, 'wc_facility_rate_high') / 100)
    eq(p('B', 'cost'), size * rate)

    def q(r, c):
        return v(CASE, c + str(r))
    floor, tax = v(FI, 'B4'), v(AS, 'B11')
    prior = {'cash': v(BS, 'H15'), 'debt': v(BS, 'H23'), 'bridge': 0}
    unassisted = prior['cash']
    for k in range(18):
        c, b = get_column_letter(k + 3), get_column_letter(k + 2)

        def g(r):
            return q(r, c)
        for r in list(range(5, 19)) + [23, 25] + list(range(28, 39)) + [40]:
            eq(g(r), v('On time', c + str(r)), f'operating row {r}')
        eq(g(24), v('On time', f'{c}24') - size, 'receivables sold')
        eq(g(19), ((q(45, b) + q(49, b)) * v(FI, 'B26') + prior['bridge'] * v(FI, 'B27') + size * rate) / 4, 'interest')
        eq(g(12) - sum(g(r) for r in [13, 14, 15, 17, 19, 21]), g(22), 'net income')
        eq(prior['cash'] + g(39) + g(40) + g(43), g(44), 'cash roll')
        eq(prior['debt'] + g(36) + g(42) - g(34) - g(35) - g(37), g(48), 'debt roll')
        eq(g(44) + g(23) + g(24) + g(50) + g(51), g(25) + g(48) + g(49) + g(53) + g(54), 'balance sheet')
        saved = prior['bridge'] * v(FI, 'B27') / 4
        unassisted += g(39) + g(40) + g(43) - g(42) + saved - (max(0, g(20) + saved) - max(0, g(20))) * tax
        eq(unassisted, g(61), 'cash before bridge')
        ok(g(44) >= floor - 1e-7 and g(47) >= -1e-7, 'funded cash holds the floor')
        prior = {'cash': g(44), 'debt': g(48), 'bridge': g(47)}

    # 4. Comparison rows, the unchanged decision, and controls.
    window = 'CDEFGH'
    for key, name in [('on_time', 'On time'), ('wc', CASE)]:
        eq(p('C', key), max(v(name, f'{c}47') for c in window)); eq(p('D', key), min(v(name, f'{c}61') for c in window))
        eq(p('E', key), max(v(name, f'{c}48') for c in window)); eq(p('F', key), sum(v(name, f'{c}19') for c in 'EFGH'))
    eq(p('C', 'on_time'), v(F, 'C4'), 'On time ties to Funding Decision')
    eq(p('C', 'saved'), p('C', 'on_time') - p('C', 'wc'))
    ok(p('B', 'decision') == v(F, 'B10'), 'decision is read from Funding Decision')
    ok(p('B', 'result') == ('CLEARS FLOOR' if p('B', 'pre_low') >= floor - .001 else 'GAP REMAINS'), 'floor test')
    ok(p('B', 'reading') == 'CONSISTENT', 'WC case contradicts the existing recommendation: report to the user and stop')
    for r in range(ROW['controls'], ROW['controls'] + 5):
        ok(v(WS, f'D{r}') == 'PASS', f'WC control {r}')
    return count


if __name__ == '__main__':
    total = verify()
    report = ROOT / 'reports/validation.md'
    if report.exists() and 'CEAT_CHECK_MODEL' not in os.environ:
        with report.open('a', encoding='utf-8') as f:
            f.write(f"\n## Working-capital analysis\n\n{total} checks passed. Rebuilt the FY22–FY26 and September cash "
                    f"conversion cycle from data/processed/ceat_statements.csv, the lever sizing against the On-time peak "
                    f"bridge, and the WC case's receivables, interest, cash, debt and balance-sheet roll-forwards through FY31. "
                    f"WC case against the floor: **{v(WS, 'B' + str(ROW['result']))}**; against the existing decision: "
                    f"**{v(WS, 'B' + str(ROW['reading']))}**.\n")
    print(total, 'working-capital checks passed.')
