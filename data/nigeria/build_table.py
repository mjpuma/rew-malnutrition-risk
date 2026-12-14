"""Write ipc_amn_lga_nigeria_2026.csv from the transcription in ipc_amn_nga_2026.py.

Run from this folder:  python build_table.py

The script checks the table against the totals stated in the IPC report, so a
transcription error fails loudly rather than slipping into the data.
"""
import csv
from pathlib import Path

from ipc_amn_nga_2026 import REGION, ROWS

# LGA names as spelled in the 2003 LGA boundary file distributed with the naijR R package,
# where they differ from the IPC spelling. Use boundary_name to join to those polygons.
BOUNDARY_ALIAS = {
    ("Adamawa", "Girei"): "Girie",
    ("Adamawa", "Toungo"): "Teungo",
    ("Kebbi", "Birnin Kebbi"): "Birnin-Kebbi",
    ("Kebbi", "Danko/Wasagu"): "Danko Wasagu",
    ("Niger", "Munya"): "Muya",
    ("Sokoto", "Dange Shuni"): "Dange-Shuni",
    ("Sokoto", "Wamakko"): "Wamako",
    ("Yobe", "Bursari"): "Borsari",
    ("Zamfara", "Birnin Magaji"): "Birnin-Magaji/Kiyaw",
    ("Zamfara", "Talata Mafara"): "Talata-Mafara",
}

COLUMNS = ["lga_id", "state", "region", "domain", "lga", "gam_whz_pct",
           "phase_oct_dec_2026", "phase_jan_apr_2027", "phase_may_sep_2027", "boundary_name"]


def _blank(v):
    return "" if v is None else v


def check(rows):
    """Totals from the IPC report: 205 LGAs analysed, 12 with inadequate evidence."""
    assert len(rows) == 205, len(rows)
    assert len({(r["state"], r["lga"]) for r in rows}) == 205, "duplicate LGA"
    classified = [r for r in rows if r["cur"] is not None]
    assert len(classified) == 193, len(classified)
    for period, n3, n4 in (("cur", 43, 9), ("jan", 46, 10), ("may", 109, 19)):
        got3 = sum(1 for r in rows if r[period] is not None and r[period] >= 3)
        got4 = sum(1 for r in rows if r[period] is not None and r[period] >= 4)
        assert (got3, got4) == (n3, n4), (period, got3, got4)


def main(out="ipc_amn_lga_nigeria_2026.csv"):
    check(ROWS)
    path = Path(__file__).with_name(out)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(COLUMNS)
        for r in ROWS:
            w.writerow([f"{r['state']}: {r['lga']}", r["state"], REGION[r["state"]], r["domain"],
                        r["lga"], _blank(r["gam"]), _blank(r["cur"]), _blank(r["jan"]),
                        _blank(r["may"]), BOUNDARY_ALIAS.get((r["state"], r["lga"]), r["lga"])])
    print(f"wrote {path.name}: {len(ROWS)} LGAs")


if __name__ == "__main__":
    main()
