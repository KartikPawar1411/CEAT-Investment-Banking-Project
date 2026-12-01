"""Working-capital / transaction-banking analysis: cash conversion cycle, supplier finance and receivables
discounting against the On-time peak bridge. Adds two sheets and edits none."""
from datetime import date
from openpyxl.styles import Font
from expansion_model import sheet, setcell, scenario, I, IS, BS, L, PCT, NUM
from ncd_case import band
from wc_analysis import load_inputs, value

CASE = 'WC'
SHEET = 'Working Capital'
Q = "'" + CASE + "'!"
OT = "'On time'!"
DAYS = '0.0'
TIMES = '0.0"x"'
YEARS = 'BCDEF'  # FY22–FY26 on the historical sheets
# Fixed addresses, shared with the slide, the verifier and the tests.
ROW = {'dio': 4, 'dso': 5, 'dpo': 6, 'ccc': 7, 'dpo_ex': 8,
       'facts': 12, 'bridge': 31, 'day_rec': 32, 'day_cost': 33, 'disc_need': 34, 'scf_need': 35, 'hold_dpo': 36,
       'mgmt_low': 37, 'mgmt_high': 38, 'bills': 39, 'scf_now': 40,
       'size': 44, 'rate': 45, 'cost': 46, 'on_time': 50, 'wc': 51, 'saved': 52,
       'decision': 55, 'pre_low': 56, 'result': 57, 'reading': 58, 'controls': 61}
FACTS = ['supplier_credit_mar26', 'supplier_credit_mar25', 'supplier_credit_due_days', 'treds_msme_mar26',
         'bills_discounted_mar26', 'bills_discounted_mar25', 'wc_facility_rate_low', 'wc_facility_rate_high',
         'cp_rate_low', 'cp_rate_high', 'mgmt_standalone_wc_sep26', 'mgmt_target_wc_low', 'mgmt_target_wc_high',
         'consolidated_wc_increase_h1', 'indra_nwc_cycle_fy26', 'indra_fund_based_utilisation']
FACT = {key: ROW['facts'] + i for i, key in enumerate(FACTS)}  # rows 12–27


def f(key):
    return f'$B${FACT[key]}'


def case_sheet(wb):
    """On time with receivables sold from Q3 FY27 and the discount cost charged as interest."""
    scenario(wb, CASE)
    w = wb[CASE]
    size, rate = f"'{SHEET}'!$B${ROW['size']}", f"'{SHEET}'!$B${ROW['rate']}"
    for k in range(18):
        a, p = L(k + 3), L(k + 2)
        setcell(w, 24, k + 3, f'={a}12*{a}69/92-{size}')
        setcell(w, 19, k + 3, f"=(({p}45+{p}49)*{I}$B$26+{p}47*{I}$B$27+({p}46+{a}36)*{I}$B$29)/4+{size}*{rate}/4")
    w['A79'] = ('WC case: receivables of the stated size sold to banks at the start of Q3 FY27 and kept sold, '
                'derecognised as CEAT treats its bills discounted today. Discount cost is charged with interest. '
                'Everything else equals On time.')


def analysis_sheet(wb):
    inputs = load_inputs()
    w = sheet(wb, SHEET, 'Working capital and transaction banking | cash conversion cycle against the funding gap',
              ['Cash conversion cycle, days', 'FY22', 'FY23', 'FY24', 'FY25', 'FY26', 'Sep-26 (Q2 ×92)',
               'Model mature', 'Basis'])
    w['A2'] = ('Blue = sourced input   •   Years: year-end balances over 365 days of flow. Sep-26: September balances '
               'over Q2 flow × 92, the model opening. Material cost includes purchases and inventory change.')
    for c in YEARS:
        flows = {'dio': (f'{BS}{c}11', f'{IS}{c}9'), 'dso': (f'{BS}{c}12', f'{IS}{c}5'),
                 'dpo': (f'({BS}{c}13+{BS}{c}14)', f'{IS}{c}9')}
        for key, (bal, flow) in flows.items():
            setcell(w, ROW[key], YEARS.index(c) + 2, f'={bal}/{flow}*365', DAYS)
    for key, bal, flow in [('dio', f'{BS}H11', f'{IS}G9'), ('dso', f'{BS}H12', f'{IS}G5'),
                           ('dpo', f'({BS}H13+{BS}H14)', f'{IS}G9')]:
        setcell(w, ROW[key], 7, f'={bal}/{flow}*92', DAYS)
    for key, src in [('dio', 'B24'), ('dso', 'B23'), ('dpo', 'B25')]:
        setcell(w, ROW[key], 8, f'={I}{src}', DAYS)
    for c in range(2, 9):
        x = L(c)
        setcell(w, ROW['ccc'], c, f"={x}{ROW['dio']}+{x}{ROW['dso']}-{x}{ROW['dpo']}", DAYS)
    for key, label, basis in [('dio', 'Inventory days (DIO)', 'Inventory / material cost.'),
                              ('dso', 'Receivable days (DSO)', 'Trade receivables / revenue.'),
                              ('dpo', 'Payable days (DPO)', 'Trade payables incl. supplier’s credit / material cost.'),
                              ('ccc', 'Cash conversion cycle', 'DIO + DSO − DPO. Negative = suppliers fund the cycle.'),
                              ('dpo_ex', 'Payable days excl. supplier’s credit', 'Supplier finance first disclosed at Mar 2026 (nil Mar 2025).')]:
        w.cell(ROW[key], 1, label)
        w.cell(ROW[key], 9, basis)
    for c, key in [('E', 'supplier_credit_mar25'), ('F', 'supplier_credit_mar26')]:
        setcell(w, ROW['dpo_ex'], YEARS.index(c) + 2, f'=({BS}{c}13+{BS}{c}14-{f(key)})/{IS}{c}9*365', DAYS)
    w['A9'] = ('Model mature days converge from the September balances over six quarters (Funding Inputs B23–B25). '
               'Ind-Ra measures its own cycle on a different basis; see memo below.')

    band(w, 11, ['Sourced working-capital facts', 'Value', 'Unit', 'As of', 'Link', 'Source', '', '', 'Notes'])
    for key, r in FACT.items():
        item = inputs[key]
        w.cell(r, 1, key.replace('_', ' '))
        setcell(w, r, 2, value(inputs, key), NUM)
        w.cell(r, 3, item['unit'])
        setcell(w, r, 4, date.fromisoformat(item['as_of']), 'dd mmm yy')
        link = w.cell(r, 5, 'Open')
        link.hyperlink = item['source_url']
        link.font = Font(name='Calibri', size=11, color='234A9A', underline='single')
        w.cell(r, 6, item['source'])
        w.cell(r, 9, item['notes'])

    band(w, 30, ['Funding freed against the peak bridge | Q4 FY27 On-time flows', 'Cash freed, ₹ cr',
                 'Share of peak bridge', 'Days moved', 'Share of Q4 balance', 'Basis'])
    bridge, rec_day, cost_day, sep_dpo = f"$B${ROW['bridge']}", f"$B${ROW['day_rec']}", f"$B${ROW['day_cost']}", f"$G${ROW['dpo']}"
    lever = [
        ('bridge', 'On-time peak bridge to replace', "='Funding Decision'!C4", None, None,
         'Funding Decision C4, reached in Q4 FY27. The gap this analysis is measured against.'),
        ('day_rec', 'One day of receivables', f'={OT}D12/92', '=1', None, 'Q4 FY27 sales / 92.'),
        ('day_cost', 'One day of inventory or payables', f'={OT}D13/92', '=1', None, 'Q4 FY27 material cost / 92.'),
        ('disc_need', 'Receivables discounting sized to the bridge', f'={bridge}', f'={bridge}/{rec_day}',
         f'={bridge}/{OT}D24', 'Days of DSO to sell; share of On-time Q4 receivables.'),
        ('scf_need', 'Supplier finance sized to the bridge', f'={bridge}', f'={bridge}/{cost_day}',
         f'={bridge}/{OT}D25', 'Extra payable days needed; share of On-time Q4 payables.'),
        ('hold_dpo', 'Hold September payable days (vs On-time path)', f'=D{ROW["hold_dpo"]}*{cost_day}',
         f'={sep_dpo}-{OT}D70', None, 'On time lets payable days drift from September towards the mature 108.'),
        ('mgmt_low', 'Management WC target met, low end', f"={f('mgmt_standalone_wc_sep26')}-{f('mgmt_target_wc_high')}",
         None, None, 'Standalone ~₹270cr to ₹100cr (Q2 call p10). Not additive with the levers above.'),
        ('mgmt_high', 'Management WC target met, high end', f"={f('mgmt_standalone_wc_sep26')}-{f('mgmt_target_wc_low')}",
         None, None, 'Standalone ~₹270cr to zero, within one to two quarters.'),
        ('bills', 'Memo: bills already discounted, Mar 2026', f"={f('bills_discounted_mar26')}", None, None,
         'Already off balance sheet (contingent liability). Not new money.'),
        ('scf_now', 'Memo: supplier’s credit already in payables, Mar 2026', f"={f('supplier_credit_mar26')}",
         f"={f('supplier_credit_mar26')}/{IS}F9*365", None, 'Already inside opening payables; FY26 days on 365. Not new money.')]
    for key, label, freed, moved, share, basis in lever:
        r = ROW[key]
        w.cell(r, 1, label)
        setcell(w, r, 2, freed)
        if key not in ('bills', 'scf_now'):
            setcell(w, r, 3, f'=B{r}/{bridge}', PCT)
        if moved:
            setcell(w, r, 4, moved, DAYS)
        if share:
            setcell(w, r, 5, share, PCT)
        w.cell(r, 6, basis)
    w['A41'] = ('First-order: a static release at the Q4 FY27 trough, before interest and tax effects. The WC case '
                'below runs the full engine. Ind-Ra counts supplier credit and raw-material bill discounting as debt.')

    band(w, 43, ['WC case | receivables discounting', 'Value', 'Basis'])
    for key, label, val, fmt, basis in [
            ('size', 'Receivables sold, ₹ crore', value(inputs, 'case_release_size'), NUM,
             'Analyst: the full ₹270cr standalone working capital management aims to remove.'),
            ('rate', 'Discount cost, annual', f"={f('wc_facility_rate_high')}/100", '0.00%',
             'Top of the FY26 cash credit / WCDL range; no bill-discounting rate is disclosed.'),
            ('cost', 'Annual discount cost, ₹ crore', f"=B{ROW['size']}*B{ROW['rate']}", NUM, 'Charged with interest.')]:
        w.cell(ROW[key], 1, label)
        setcell(w, ROW[key], 2, val, fmt)
        w.cell(ROW[key], 3, basis)
    band(w, 49, ['Case comparison | 18 months to Mar 2028', 'First floor breach', 'Peak bridge', 'Pre-bridge low',
                 'Peak gross loans', 'FY28 interest'])
    for key, name, label in [('on_time', 'On time', 'On time'), ('wc', CASE, 'WC (this case)')]:
        r, q = ROW[key], "'" + name + "'!"
        w.cell(r, 1, label)
        setcell(w, r, 2, f'=IFERROR(INDEX({q}C3:H3,1,MATCH(1,{q}C65:H65,0)),"None")', 'General')
        for c, formula in [(3, f'MAX({q}C47:H47)'), (4, f'MIN({q}C61:H61)'), (5, f'MAX({q}C48:H48)'), (6, f'SUM({q}E19:H19)')]:
            setcell(w, r, c, '=' + formula)
    r = ROW['saved']
    w.cell(r, 1, 'Peak bridge removed by the WC case')
    setcell(w, r, 3, f"=C{ROW['on_time']}-C{ROW['wc']}")
    setcell(w, r, 4, f"=D{ROW['wc']}-D{ROW['on_time']}")

    band(w, 54, ['Consistency with the existing recommendation', 'Value', 'Reading'])
    for key, label, formula, reading in [
            ('decision', 'Existing release decision', "'Funding Decision'!B10", 'Unchanged; read from Funding Decision.'),
            ('pre_low', 'WC case pre-bridge low, ₹ crore', f"D{ROW['wc']}", 'Lowest quarter-end cash through Mar 2028 before any balancing facility.'),
            ('result', 'WC case against the floor', f"IF(B{ROW['pre_low']}>={I}$B$4-0.001,\"CLEARS FLOOR\",\"GAP REMAINS\")", 'Tests the working-capital lever alone.'),
            ('reading', 'Against the existing decision', f"IF(AND(B{ROW['result']}=\"CLEARS FLOOR\",B{ROW['decision']}=\"DEFER / RESIZE FUNDING\"),\"CONTRADICTS\",\"CONSISTENT\")", 'A contradiction must be escalated; this sheet never rewrites the decision.')]:
        w.cell(ROW[key], 1, label)
        setcell(w, ROW[key], 2, '=' + formula, NUM if key == 'pre_low' else 'General')
        w.cell(ROW[key], 3, reading)

    band(w, 60, ['Controls', 'Residual', 'Tolerance', 'Status'])
    controls = [(f'WC | {name}', f'MAX(MAX({Q}C{row}:T{row}),-MIN({Q}C{row}:T{row}))')
                for row, name in [(56, 'balance sheet'), (57, 'cash movement'), (58, 'borrowing movement')]]
    controls.append(('WC operations equal On time (sales to EBIT)', f'SUMPRODUCT(ABS({Q}C12:T18-{OT}C12:T18))'))
    controls.append(('WC receivables = On time less amount sold', f"SUMPRODUCT(ABS({Q}C24:T24-{OT}C24:T24+$B${ROW['size']}))"))
    for r, (label, formula) in enumerate(controls, ROW['controls']):
        w.cell(r, 1, label)
        setcell(w, r, 2, '=' + formula)
        setcell(w, r, 3, .00001, '0.00000')
        setcell(w, r, 4, f'=IF(ABS(B{r})<C{r},"PASS","FAIL")', 'General')
    w['A67'] = ('Receivables discounting moves cash forward once; it does not change the cycle’s economics. Keeping it '
                'outstanding needs a committed programme, and agencies may add it back to debt.')
    w.column_dimensions['A'].width = 50
    for col, width in zip('BCDEFGHI', [14, 13, 13, 13, 13, 16, 13, 90]):
        w.column_dimensions[col].width = width


def add_wc(wb):
    analysis_sheet(wb)
    case_sheet(wb)
