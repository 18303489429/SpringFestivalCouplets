#!/usr/bin/env python3
"""Zero-dependency RAG retriever for the couplet-rag-agent repo.

Priority:
  1. data/couplets.db (optional full 774,691-couplet SQLite index built via build_sqlite_index.py)
  2. data/couplets_all.tsv.gz + data/categories.json (full 774,691-couplet gzip-compressed library)
  3. data/chunlian_sheep_spring.csv (bundled 4,707-couplet Spring Festival & Year of the Sheep library)
"""

import argparse
import csv
import gzip
import json
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQLITE_PATH = os.path.join(ROOT, "data", "couplets.db")
TSVGZ_PATH = os.path.join(ROOT, "data", "couplets_all.tsv.gz")
CAT_JSON_PATH = os.path.join(ROOT, "data", "categories.json")
CSV_PATH = os.path.join(ROOT, "data", "chunlian_sheep_spring.csv")


def search_sqlite(query_terms, length, category, top_k):
    conn = sqlite3.connect(SQLITE_PATH)
    cur = conn.cursor()

    where = []
    params = []
    if length:
        where.append("struct LIKE ?")
        params.append(f"%{length}%")
    if category:
        where.append("(cat1 LIKE ? OR cat2 LIKE ?)")
        params.extend([f"%{category}%", f"%{category}%"])

    final_params = []
    if query_terms:
        sql_score = " + ".join(
            "(CASE WHEN up LIKE ? OR down LIKE ? THEN 3 ELSE 0 END)"
            for _ in query_terms
        )
        for t in query_terms:
            lt = f"%{t}%"
            final_params.extend([lt, lt])
        where.append("(" + " OR ".join("(up LIKE ? OR down LIKE ?)" for _ in query_terms) + ")")
        final_params.extend(params)
        for t in query_terms:
            lt = f"%{t}%"
            final_params.extend([lt, lt])
    else:
        sql_score = "1"
        final_params.extend(params)

    where_sql = ("WHERE " + " AND ".join(where)) if where else ""
    sql = f"""
        SELECT num, cat1, cat2, up, down, hengpi, struct, ({sql_score}) AS score
        FROM couplets
        {where_sql}
        ORDER BY score DESC, num ASC
        LIMIT ?
    """
    final_params.append(top_k)
    rows = cur.execute(sql, final_params).fetchall()
    conn.close()
    return [
        {
            "id": r[0],
            "category": r[1],
            "subcategory": r[2],
            "up": r[3],
            "down": r[4],
            "hengpi": r[5],
            "structure": r[6],
            "score": r[7],
        }
        for r in rows
    ]


def search_tsvgz(query_terms, length, category, top_k):
    with open(CAT_JSON_PATH, "r", encoding="utf-8") as fc:
        meta = json.load(fc)
    id_to_c1 = meta["cat1"]
    id_to_c2 = meta["cat2"]
    id_to_st = meta["struct"]

    allowed_c1 = None
    allowed_c2 = None
    if category:
        allowed_c1 = {k for k, v in id_to_c1.items() if category in v}
        allowed_c2 = {k for k, v in id_to_c2.items() if category in v}
        if not allowed_c1 and not allowed_c2:
            return []

    allowed_st = None
    if length:
        allowed_st = {k for k, v in id_to_st.items() if length in v}
        if not allowed_st:
            return []

    matches = []
    with gzip.open(TSVGZ_PATH, "rt", encoding="utf-8") as fin:
        next(fin, None)  # skip header
        for line in fin:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 7:
                continue
            num_s, c1_id, c2_id, up, down, hp, st_id = parts[:7]

            if allowed_st is not None and st_id not in allowed_st:
                continue
            if allowed_c1 is not None and (c1_id not in allowed_c1 and c2_id not in allowed_c2):
                continue

            text = up + " " + down
            score = 0
            if query_terms:
                for t in query_terms:
                    if t in text:
                        score += 3
                if score == 0:
                    continue
            else:
                score = 1

            num = int(num_s)
            if num <= 200:
                score += 1.0  # slight boost for original curated 200 couplets

            matches.append((
                score,
                num,
                c1_id,
                c2_id,
                up,
                down,
                hp,
                st_id,
            ))

    matches.sort(key=lambda x: (-x[0], x[1]))
    results = []
    for score, num, c1_id, c2_id, up, down, hp, st_id in matches[:top_k]:
        results.append({
            "id": num,
            "category": id_to_c1.get(c1_id, ""),
            "subcategory": id_to_c2.get(c2_id, ""),
            "up": up,
            "down": down,
            "hengpi": hp,
            "structure": id_to_st.get(st_id, ""),
            "score": round(score, 2),
        })
    return results


def search_csv(query_terms, length, category, top_k):
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(f"Bundled dataset not found: {CSV_PATH}")

    matches = []
    with open(CSV_PATH, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        next(reader, None)
        for row in reader:
            if len(row) < 10:
                continue
            sub, num, c1, c2, source, up, down, hengpi, struct, kws = row[:10]
            if length and length not in struct:
                continue
            if category and (category not in sub and category not in c1 and category not in c2):
                continue

            text = up + " " + down
            score = 0
            if query_terms:
                for t in query_terms:
                    if t in text:
                        score += 3
                    elif t in kws or t in sub or t in c2:
                        score += 1
                if score == 0:
                    continue
            else:
                score = 1

            if source == "羊年春联合集原精选":
                score += 1.0
            elif sub == "羊年新春核心精选":
                score += 0.5

            matches.append((
                score,
                {
                    "id": int(num),
                    "category": sub,
                    "subcategory": c2,
                    "up": up,
                    "down": down,
                    "hengpi": hengpi,
                    "structure": struct,
                    "score": round(score, 2),
                },
            ))

    matches.sort(key=lambda x: (-x[0], x[1]["id"]))
    return [m[1] for m in matches[:top_k]]


def main():
    parser = argparse.ArgumentParser(description="Search couplet RAG library.")
    parser.add_argument("--query", "-q", default="", help="Space-separated keywords (e.g. '羊年 茶叶 开业')")
    parser.add_argument("--length", "-l", default="", help="Structure filter (e.g. 五言, 七言, 九言, 长联)")
    parser.add_argument("--category", "-c", default="", help="Category filter substring")
    parser.add_argument("--top", "-k", type=int, default=8, help="Max results to return")
    parser.add_argument("--sheep-only", action="store_true", help="Force search in the 4,707 Spring/Sheep CSV subset")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of Markdown")
    args = parser.parse_args()

    terms = [t.strip() for t in args.query.replace("，", " ").replace(",", " ").split() if t.strip()]

    if args.sheep_only:
        backend = "csv (sheep+spring 4,707)"
        results = search_csv(terms, args.length, args.category, args.top)
    elif os.path.exists(SQLITE_PATH):
        backend = "sqlite (full library 774,691)"
        results = search_sqlite(terms, args.length, args.category, args.top)
    elif os.path.exists(TSVGZ_PATH) and os.path.exists(CAT_JSON_PATH):
        backend = "tsv.gz (full library 774,691)"
        results = search_tsvgz(terms, args.length, args.category, args.top)
    else:
        backend = "csv (sheep+spring 4,707)"
        results = search_csv(terms, args.length, args.category, args.top)

    if args.json:
        print(json.dumps({"backend": backend, "count": len(results), "results": results}, ensure_ascii=False, indent=2))
        return

    print(f"检索库：{backend} | 命中返回：{len(results)} 条\n")
    for idx, r in enumerate(results, 1):
        hp = f"　横批：{r['hengpi']}" if r["hengpi"] else ""
        print(f"{idx}. [{r['category']} · {r['subcategory']} · {r['structure']}] #{r['id']}")
        print(f"   上联：{r['up']}　下联：{r['down']}{hp}")


if __name__ == "__main__":
    main()
