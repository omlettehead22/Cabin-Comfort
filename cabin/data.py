"""Read the Mendeley sedan workbook (doi:10.17632/8mfgd8w9rg.1)."""
import openpyxl
import pandas as pd

COLUMNS = ["outside", "windshield", "lsw", "rsw", "console", "rear", "median"]


def load(path):
    """Return {(experiment, season): DataFrame of temperatures in degC}."""
    runs = {}
    for ws in openpyxl.load_workbook(path, data_only=True):
        rows = [tuple(r) + (None,) * 16 for r in ws.iter_rows(values_only=True)]
        head = next(i for i, r in enumerate(rows) if r[0] == "ID Measurement")
        # Spring data starts in column 1, winter data in column 8.
        for label_col, first_col in ((0, 1), (8, 8)):
            label = rows[head - 1][label_col]
            if label is None:
                continue
            data = [r[first_col:first_col + 7] for r in rows[head + 1:]
                    if r[0] is not None and r[first_col] is not None]
            key = (ws.title[-1], label.split()[0].lower())
            runs[key] = pd.DataFrame(data, columns=COLUMNS).astype(float)
    return runs
