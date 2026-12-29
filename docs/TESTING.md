# Testing - IDSL

Tool: **pytest**. Run: `pytest -q` (72 tests, all passing at delivery).

| Area | Coverage |
|---|---|
| Grading boundaries | 0, 39, 40, 44, 45, 49, 50, 59, 60, 69, 70, 100 + mid-band values |
| Invalid scores | negative, >100, strings, empty, None, NaN, boolean |
| Policy validation | gaps, overlaps, missing top band, duplicate grades, custom boundaries |
| Records & ranking | multi-student grading, competition ranking (1,1,3) |
| CSV | export→import round-trip, invalid rows reported, duplicates, missing columns |
| Analytics | mean/median/min/max/pass-rate/distribution, empty-class error |
| Traffic rules | red/yellow/amber/green + invalid states |
| Traffic FSM | transition sequence, 500-tick safety invariant, pause/resume, pedestrian serving, emergency, fault recovery, reset, manual mode, invalid config |
| ML demo | trains, feature importances, agreement metric |
| Libraries | numpy/pandas/matplotlib/sklearn/seaborn importable with versions |
| Website (Pages) | Interactive grading/traffic/ML labs present, full RB-vs-ML content, no long dashes |
| Integration | CSV→engine→analytics→export pipeline; long-run traffic safety |

UI verification: every Streamlit page was executed headlessly (AppTest) and
the single-grade flow exercised (score 72 → Grade A with rule/boundary text);
one widget type bug found this way was fixed. The server was smoke-tested over
HTTP (200). Honest note: browser screenshots could not be captured in the
sandbox (Chromium download blocked); report figures are rendered from real
engine outputs instead.
