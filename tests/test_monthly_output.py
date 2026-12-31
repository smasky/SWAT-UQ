"""Check SWAT time-series selection without a model executable or Qt."""

from datetime import datetime
import unittest

from _swatuq_output import month_index, monthly_output_lines, output_dates


class MonthlyOutputTests(unittest.TestCase):
    def test_january_after_partial_year(self):
        # July through December occupy lines 10-21. The next two rows
        # summarize the first year and must never be read as January.
        first = datetime(2020, 7, 1)
        january = month_index(first, 2021, 1)
        self.assertEqual(january, 6)
        self.assertEqual(monthly_output_lines(january, january, 7, 2), [[24, 25]])

    def test_december_end_does_not_add_an_empty_range(self):
        self.assertEqual(monthly_output_lines(12, 23, 1, 2), [[36, 59]])

    def test_window_starting_after_first_summary(self):
        self.assertEqual(
            monthly_output_lines(17, 19, 7, 2), [[46, 47], [50, 53]]
        )

    def test_select_only_monthly_rows_for_every_start_month(self):
        for first_month in range(1, 13):
            for size in (1, 3):
                rows = [None] * 9
                month = first_month
                for offset in range(36):
                    rows.extend([offset] * size)
                    if month == 12:
                        rows.extend([None] * size)  # annual summaries
                        month = 1
                    else:
                        month += 1
                for start, end in ((0, 35), (1, 13), (12, 24), (23, 35)):
                    with self.subTest(month=first_month, size=size, start=start):
                        selected = []
                        for lo, hi in monthly_output_lines(start, end, first_month, size):
                            self.assertLessEqual(lo, hi)
                            selected.extend(rows[lo - 1:hi])
                        expected = [i for i in range(start, end + 1) for _ in range(size)]
                        self.assertEqual(selected, expected)


class OutputDateTests(unittest.TestCase):
    def test_idaf_applies_only_to_the_first_simulation_year(self):
        control = dict(IYR=[2020], NBYR=[3], IDAF=[183], IDAL=[59], NYSKIP=[0])
        start, end, first, skip = output_dates(control)
        self.assertEqual(start, datetime(2020, 7, 1))
        self.assertEqual(first, start)
        self.assertEqual(end, datetime(2022, 2, 28))

        control["NYSKIP"] = [1]
        self.assertEqual(output_dates(control), (start, end, datetime(2021, 1, 1), 1))

    def test_default_days_and_skip_limit(self):
        control = dict(IYR=[2019], NBYR=[2], IDAF=[0], IDAL=[0], NYSKIP=[2])
        self.assertEqual(
            output_dates(control),
            (datetime(2019, 1, 1), datetime(2020, 12, 31), datetime(2020, 1, 1), 1),
        )


if __name__ == "__main__":
    unittest.main()
