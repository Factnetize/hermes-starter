# Handoff
Goal: add a weekly chart to the dashboard page.
Changed: data/weekly.csv now has a "source" column; chart.py reads it.
Tried and failed: plotting both sources on one axis (scales too different).
Blocker: none.
Next safe step: plot each source on its own axis, then run chart.py.
Assumptions that may be wrong: the CSV dates are all UTC.
