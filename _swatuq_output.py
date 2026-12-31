"""Calendar and output-row calculations shared by the GUI and Python API."""

from datetime import datetime, timedelta


def output_dates(control):
    """Read the simulation and output bounds from SWAT's file.cio values."""
    year = int(control["IYR"][0])
    years = int(control["NBYR"][0])
    first_day = int(control["IDAF"][0])
    last_day = int(control["IDAL"][0])
    skip = min(int(control["NYSKIP"][0]), years - 1)
    start = datetime(year, 1, 1) + timedelta(days=max(first_day - 1, 0))
    last_year = year + years - 1
    if last_day > 0:
        end = datetime(last_year, 1, 1) + timedelta(days=last_day - 1)
    else:
        end = datetime(last_year, 12, 31)

    # IDAF applies only to the first simulation year, even if it is skipped.
    first_record = datetime(year + skip, 1, 1) if skip else start
    return start, end, first_record, skip


def month_index(begin_record, year, month):
    """Return the zero-based month offset from the first output record."""
    return (year - begin_record.year) * 12 + month - begin_record.month


def monthly_output_lines(start, end, first_month, block_size):
    """Map inclusive month offsets to one-based line ranges in SWAT output.

    Each month occupies one block of HRU, subbasin or reach rows. SWAT writes
    an extra block of annual summaries after every December, including when
    the first simulated year starts partway through the year.
    """
    lines = []
    while start <= end:
        summaries, month = divmod(first_month - 1 + start, 12)
        last = min(end, start + 11 - month)
        # Nine header lines precede the first data block.
        first_line = 10 + (start + summaries) * block_size
        last_line = 9 + (last + summaries + 1) * block_size
        lines.append([first_line, last_line])
        start = last + 1
    return lines
