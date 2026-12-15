"""Task 1 - Clean transaction records (simulated retail practice data).
Run:  python clean_data.py
Input : retail-sales-raw.csv  (never modified)
Output: retail-sales-clean.csv, quarantine.csv, quality-log.csv, validation-tests.csv
"""
import pandas as pd

RAW = "retail-sales-raw.csv"
CATEGORIES = {"electronics": "Electronics", "home": "Home",
              "office": "Office", "accessories": "Accessories"}


def clean(df):
    """Return (clean, duplicates_removed, quarantined) for a raw dataframe of strings."""
    df = df.copy()
    # Step 1: exact duplicate removal on the raw rows, keep the first copy
    dup_mask = df.duplicated(keep="first")
    dups = df[dup_mask]
    df = df[~dup_mask].copy()
    # Step 2: trim text, standardise category labels (raw file is left untouched)
    for c in df.columns:
        df[c] = df[c].str.strip()
    df["category"] = df["category"].str.lower().map(CATEGORIES).fillna(df["category"])
    # Step 3: quarantine rows with invalid dates or missing unit_price
    d = pd.to_datetime(df["date"], format="%Y-%m-%d", errors="coerce")
    price = pd.to_numeric(df["unit_price"], errors="coerce")
    reason = pd.Series("", index=df.index)
    reason[d.isna()] = "invalid date"
    reason[price.isna() & d.isna()] = "invalid date; missing unit_price"
    reason[price.isna() & d.notna()] = "missing unit_price"
    bad = reason != ""
    quarantined = df[bad].copy()
    quarantined["quarantine_reason"] = reason[bad]
    good = df[~bad].copy()
    # Step 4: quantity x unit_price for valid, non-returned rows (returned rows left blank)
    q = pd.to_numeric(good["quantity"])
    p = pd.to_numeric(good["unit_price"])
    ret = pd.to_numeric(good["returned"])
    good["revenue"] = (q * p).where(ret == 0).round(2)
    return good, dups, quarantined


if __name__ == "__main__":
    raw = pd.read_csv(RAW, dtype=str, keep_default_na=False)
    good, dups, quar = clean(raw)
    good.to_csv("retail-sales-clean.csv", index=False)
    quar.to_csv("quarantine.csv", index=False)

    log = [
        ("rows_in_raw_file", len(raw)),
        ("exact_duplicate_rows_removed", len(dups)),
        ("rows_quarantined_invalid_date", int(quar["quarantine_reason"].str.contains("invalid date").sum())),
        ("rows_quarantined_missing_unit_price", int(quar["quarantine_reason"].str.contains("missing unit_price").sum())),
        ("rows_quarantined_total", len(quar)),
        ("category_labels_standardised", int((raw["category"].str.strip() != raw["category"].str.strip().str.lower().map(CATEGORIES)).sum())),
        ("rows_in_clean_file", len(good)),
        ("reconciliation_clean+duplicates+quarantined", len(good) + len(dups) + len(quar)),
    ]
    pd.DataFrame(log, columns=["check", "value"]).to_csv("quality-log.csv", index=False)

    # ---------------- validation tests (columns follow validation-template.csv) ----------------
    tests = []
    def add(tid, case, expected, observed, evidence):
        tests.append([tid, case, expected, observed, "PASS" if str(expected) == str(observed) else "FAIL", evidence])

    chk = pd.read_csv("retail-sales-clean.csv", dtype=str)
    cols = list(raw.columns)
    syn = pd.DataFrame([
        ["ORD-9001", "2026-01-05", "North", "office ", "2", "100", "60", "0"],
        ["ORD-9001", "2026-01-05", "North", "office ", "2", "100", "60", "0"],   # exact duplicate
        ["ORD-9002", "invalid-date", "East", "Home", "1", "50", "30", "0"],      # invalid date
        ["ORD-9003", "2026-02-30", "West", "Home", "1", "50", "30", "0"],        # impossible calendar date
        ["ORD-9004", "2026-02-10", "South", "Home", "1", "", "30", "0"],         # missing price
    ], columns=cols)

    # T01 Normal input (real data)
    add("T01", "Normal input", 0, int(chk.duplicated("order_id").sum()),
        "Repeated order_id values in retail-sales-clean.csv (raw file had 25 duplicate rows)")
    # T02 Missing or empty input (empty file with headers only)
    g, d_, q_ = clean(pd.DataFrame(columns=cols, dtype=str))
    add("T02", "Missing or empty input", "0 clean, 0 dup, 0 quarantined",
        f"{len(g)} clean, {len(d_)} dup, {len(q_)} quarantined",
        "clean() run on a headers-only file (synthetic); no error raised")
    # T03 Constraint violation (impossible date must be rejected)
    q3 = clean(syn)[2]
    add("T03", "Constraint violation", "quarantined",
        "quarantined" if "ORD-9003" in set(q3["order_id"]) else "accepted",
        "ORD-9003 has date 2026-02-30, which is not a real calendar date (synthetic)")
    # Extra tests
    add("T04", "Invalid dates in real data", 0,
        int(pd.to_datetime(chk["date"], format="%Y-%m-%d", errors="coerce").isna().sum()),
        "Rows in clean file whose date fails YYYY-MM-DD parsing")
    add("T05", "Missing prices in real data", 0,
        int(pd.to_numeric(chk["unit_price"], errors="coerce").isna().sum()),
        "Blank or non-numeric unit_price rows in clean file")
    add("T06", "Row reconciliation", len(raw), len(good) + len(dups) + len(quar),
        "clean + duplicates + quarantined equals raw row count")
    g, d_, q_ = clean(syn)
    add("T07", "Mixed bad rows (synthetic)", "1 clean, 1 dup, 3 quarantined",
        f"{len(g)} clean, {len(d_)} dup, {len(q_)} quarantined",
        "clean() run on 5 labelled synthetic rows")
    out = pd.DataFrame(tests, columns=["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    out.to_csv("validation-tests.csv", index=False)
    print(pd.DataFrame(log, columns=["check", "value"]).to_string(index=False))
    print(out.to_string(index=False))
