"""Tests for the working-capital analysis.

Run from the project root:  .venv\\Scripts\\python.exe -m pytest -q
The workbook tests need a built model (build.py) and are skipped without one.
"""
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
import wc_analysis as wa  # noqa: E402

MODEL = ROOT / 'output/CEAT_Financial_Valuation_Model.xlsx'


class Cycle(unittest.TestCase):
    def test_days_and_cycle(self):
        c = wa.cycle(inventory=200, receivables=100, payables=300, sales=1000, material_cost=730, period_days=365)
        self.assertAlmostEqual(c['dio'], 100.0)
        self.assertAlmostEqual(c['dso'], 36.5)
        self.assertAlmostEqual(c['dpo'], 150.0)
        self.assertAlmostEqual(c['ccc'], -13.5)

    def test_days_need_a_positive_flow(self):
        for bad in (0, -1):
            with self.assertRaises(ValueError):
                wa.days(100, bad, 365)

    def test_release_and_days_needed_are_inverses(self):
        self.assertAlmostEqual(wa.release(10, 920), 100.0)
        self.assertAlmostEqual(wa.days_needed(100, 920), 10.0)
        self.assertAlmostEqual(wa.release(wa.days_needed(551, 5256), 5256), 551)

    def test_fy26_cycle_from_the_annual_report_balances(self):
        h = wa.history()['FY26']
        cost = 9507.74 + 51.90 - 57.29
        self.assertAlmostEqual(h['cost'], cost)
        self.assertAlmostEqual(h['dso'], 1838.90 / 15678 * 365)
        self.assertAlmostEqual(h['dpo'], (131.84 + 3315.98) / cost * 365)

    def test_september_uses_q2_flows_over_92_days(self):
        h = wa.history()['Sep-26']
        self.assertAlmostEqual(h['dso'], 1964 / 4762 * 92)
        self.assertAlmostEqual(h['dio'], 2597 / (3234 + 66 - 185) * 92)


class Inputs(unittest.TestCase):
    def test_every_figure_is_sourced_and_dated(self):
        for key, item in wa.load_inputs().items():
            date.fromisoformat(item['as_of'])
            float(item['value'])
            if key != 'case_release_size':
                self.assertTrue(item['source_url'].startswith('https://'), key)

    def test_rates_and_targets_are_ordered(self):
        i = wa.load_inputs()
        self.assertLess(wa.value(i, 'wc_facility_rate_low'), wa.value(i, 'wc_facility_rate_high'))
        self.assertLess(wa.value(i, 'cp_rate_low'), wa.value(i, 'cp_rate_high'))
        self.assertLess(wa.value(i, 'mgmt_target_wc_low'), wa.value(i, 'mgmt_target_wc_high'))
        self.assertLessEqual(wa.value(i, 'case_release_size'), wa.value(i, 'mgmt_standalone_wc_sep26'))


def built():
    if not MODEL.exists():
        return False
    from openpyxl import load_workbook
    book = load_workbook(MODEL, read_only=True)
    names = book.sheetnames
    book.close()
    return 'Working Capital' in names


@unittest.skipUnless(built(), 'Build the workbook first: build.py')
class Workbook(unittest.TestCase):
    def test_workbook_agrees_with_independent_reconstruction(self):
        import verify_wc
        self.assertGreater(verify_wc.verify(), 500)

    def test_existing_cases_and_decision_are_untouched(self):
        import results
        self.assertEqual([results.v('Funding Decision', f'A{r}') for r in range(4, 9)],
                         ['On time', 'Delay', 'External', 'Stress', 'Funded stress'])
        self.assertEqual(results.v('Working Capital', 'B55'), results.v('Funding Decision', 'B10'))


if __name__ == '__main__':
    unittest.main()
