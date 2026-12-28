#!/usr/bin/env python3
"""Optional indexer: convert the full 774,691-couplet Excel workbook
(春联合集_分表查询版.xlsx) into a fast local SQLite database (data/couplets.db).

Usage:
    python3 scripts/build_sqlite_index.py /path/to/春联合集_分表查询版.xlsx
"""

import os
import sqlite3
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DB = os.path.join(ROOT, "data", "couplets.db")


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/build_sqlite_index.py /path/to/春联合集_分表查询版.xlsx")
        sys.exit(1)

    xlsx_path = sys.argv[1]
    if not os.path.exists(xlsx_path):
        print(f"File not found: {xlsx_path}")
        sys.exit(1)

    import openpyxl

    t0 = time.time()
    os.makedirs(os.path.dirname(OUT_DB), exist_ok=True)
    if os.path.exists(OUT_DB):
        os.remove(OUT_DB)

    conn = sqlite3.connect(OUT_DB)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE couplets (
            num INTEGER PRIMARY KEY,
            cat1 TEXT,
            cat2 TEXT,
            source TEXT,
            up TEXT,
            down TEXT,
            hengpi TEXT,
            struct TEXT,
            keywords TEXT
        )
    """)

    wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
    inserted = 0
    batch = []

    for sheet_name in wb.sheetnames:
        if sheet_name.startswith("00_"):
            continue
        cat1 = sheet_name.split("_", 1)[1] if "_" in sheet_name else sheet_name
        ws = wb[sheet_name]
        rows = ws.iter_rows(values_only=True)
        next(rows, None)  # skip header
        for r in rows:
            if not r or r[0] is None:
                continue
            num, cat2, source, up, down, hengpi, struct, kws = (list(r) + [""] * 8)[:8]
            batch.append((int(num), cat1, str(cat2 or ""), str(source or ""), str(up or ""), str(down or ""), str(hengpi or ""), str(struct or ""), str(kws or "")))
            if len(batch) >= 20000:
                cur.executemany("INSERT OR REPLACE INTO couplets VALUES (?,?,?,?,?,?,?,?,?)", batch)
                inserted += len(batch)
                batch.clear()
        print(f"Indexed sheet: {sheet_name} (total so far: {inserted + len(batch):,})")

    if batch:
        cur.executemany("INSERT OR REPLACE INTO couplets VALUES (?,?,?,?,?,?,?,?,?)", batch)
        inserted += len(batch)

    cur.execute("CREATE INDEX idx_cat1 ON couplets(cat1)")
    cur.execute("CREATE INDEX idx_struct ON couplets(struct)")
    conn.commit()
    conn.close()
    wb.close()

    size_mb = os.path.getsize(OUT_DB) / (1024 * 1024)
    print(f"Done! Indexed {inserted:,} couplets into {OUT_DB} ({size_mb:.2f} MB) in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
