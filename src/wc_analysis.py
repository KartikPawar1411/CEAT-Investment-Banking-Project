"""Working-capital arithmetic. Pure functions over the sourced statements and data/wc_inputs.csv."""
import csv
from pathlib import Path
from ncd_pricing import load_inputs as _load, value

DATA = Path(__file__).resolve().parents[1] / 'data'
INPUTS = DATA / 'wc_inputs.csv'
STATEMENTS = DATA / 'processed/ceat_statements.csv'
YEARS = ['FY22', 'FY23', 'FY24', 'FY25', 'FY26']


def load_inputs(path=INPUTS):
    return _load(path)


def days(balance, flow, period_days):
    """Balance expressed in days of the period's flow (sales for receivables, material cost otherwise)."""
    if flow <= 0:
        raise ValueError('Flow must be positive')
    return balance / flow * period_days


def cycle(inventory, receivables, payables, sales, material_cost, period_days):
    dio, dso, dpo = (days(inventory, material_cost, period_days), days(receivables, sales, period_days),
                     days(payables, material_cost, period_days))
    return {'dio': dio, 'dso': dso, 'dpo': dpo, 'ccc': dio + dso - dpo}


def release(day_change, flow, period_days=92):
    """Cash freed by cutting a balance by day_change days of the flow."""
    return day_change * flow / period_days


def days_needed(amount, flow, period_days=92):
    """Days of the flow that must be removed to free `amount`."""
    return amount / flow * period_days


def statements(path=STATEMENTS):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        return {r['metric']: r for r in csv.DictReader(f)}


def history(path=STATEMENTS):
    """CCC by fiscal year on 365 days and year-end balances, plus September 2026 on Q2 flows and 92 days."""
    s = statements(path)

    def num(metric, col):
        return float(s[metric][col])

    def at(col, flow_col, period):
        cost = sum(num(m, flow_col) for m in ['Materials', 'Purchases', 'Inventory expense'])
        payables = num('Payables MSME', col) + num('Payables others', col)
        return cycle(num('Inventory', col), num('Receivables', col), payables, num('Revenue', flow_col), cost, period) | {'cost': cost}
    out = {y: at(y, y, 365) for y in YEARS}
    out['Sep-26'] = at('H1FY27', 'Q2FY27', 92)
    return out
