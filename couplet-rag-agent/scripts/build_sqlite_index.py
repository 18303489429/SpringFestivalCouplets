#!/usr/bin/env python3
"""Zero-dependency indexer: convert data/couplets_all.tsv.gz + data/categories.json
into a fast local SQLite database (data/couplets.db).

Usage:
    python3 scripts/build_sqlite_index.py
"""

import gzip
import json
import os
import sqlite3
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TSVGZ_PATH = os.path.join(ROOT, "data", "couplets_all.tsv.gz")
CAT_JSON_PATH = os.path.join(ROOT, "data", "categories.json")
OUT_DB = os.path.join(ROOT, "data", "couplets.db")


def main():
    if not os.path.exists(TSVGZ_PATH) or not os.path.exists(CAT_JSON_PATH):
        raise FileNotFoundError(
            f"Missing compressed dataset ({TSVGZ_PATH}) or mapping ({CAT_JSON_PATH})."
        )

    t0 = time.time()
    with open(CAT_JSON_PATH, "r", encoding="utf-8") as fc:
        meta = json.load(fc)
    id_to_c1 = meta["cat1"]
    id_to_c2 = meta["cat2"]
    id_to_st = meta["struct"]

    if os.path.exists(OUT_DB):
        os.remove(OUT_DB)

    conn = sqlite3.connect(OUT_DB)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE couplets (
            num INTEGER PRIMARY KEY,
            cat1 TEXT,
            cat2 TEXT,
            up TEXT,
            down TEXT,
            hengpi TEXT,
            struct TEXT
        )
    """)

    inserted = 0
    batch = []
    with gzip.open(TSVGZ_PATH, "rt", encoding="utf-8") as fin:
        next(fin, None)  # skip header
        for line in fin:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 7:
                continue
            num_s, c1_id, c2_id, up, down, hp, st_id = parts[:7]
            batch.append((
                int(num_s),
                id_to_c1.get(c1_id, ""),
                id_to_c2.get(c2_id, ""),
                up,
                down,
                hp,
                id_to_st.get(st_id, ""),
            ))
            if len(batch) >= 25000:
                cur.executemany("INSERT OR REPLACE INTO couplets VALUES (?,?,?,?,?,?,?)", batch)
                inserted += len(batch)
                batch.clear()

    if batch:
        cur.executemany("INSERT OR REPLACE INTO couplets VALUES (?,?,?,?,?,?,?)", batch)
        inserted += len(batch)

    cur.execute("CREATE INDEX idx_cat1 ON couplets(cat1)")
    cur.execute("CREATE INDEX idx_struct ON couplets(struct)")
    conn.commit()
    conn.close()

    size_mb = os.path.getsize(OUT_DB) / (1024 * 1024)
    print(f"Done! Indexed {inserted:,} couplets into {OUT_DB} ({size_mb:.2f} MB) in {time.time()-t0:.1f}s")


if __name__ == "__main__":
    main()
