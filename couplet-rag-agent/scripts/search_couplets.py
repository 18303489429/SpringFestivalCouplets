#!/usr/bin/env python3
"""Zero-dependency RAG retriever for the couplet-rag-agent repo.

Priority:
  1. data/couplets.db (optional full 774,691-couplet SQLite index built via build_sqlite_index.py)
  2. data/chunlian_sheep_spring.csv (bundled 4,707-couplet Spring Festival & Year of the Sheep library)
"""

import argparse
import csv
import json
import os
import sqlite3
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQLITE_PATH = os.path.join(ROOT, "data", "couplets.db")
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

    # Score by how many query terms hit up/down/keywords
    if query_terms:
        score_parts = []
        any_parts = []
        for t in query_terms:
            like_t = f"%{t}%"
            score_parts.append(
                "(CASE WHEN up LIKE ? OR down LIKE ? THEN 3 ELSE 0 END "
                "+ CASE WHEN keywords LIKE ? THEN 1 ELSE 0 END)"
            )
            params_score = [like_t, like_t, like_t]
            any_parts.append("(up LIKE ? OR down LIKE ? OR keywords LIKE ?)")
            params_any = [like_t, like_t, like_t]
            score_params = params_score
        # Build flat parameter order cleanly
        sql_score = " + ".join(
            "(CASE WHEN up LIKE ? OR down LIKE ? THEN 3 ELSE 0 END + CASE WHEN keywords LIKE ? THEN 1 ELSE 0 END)"
            for _ in query_terms
        )
        where.append("(" + " OR ".join("(up LIKE ? OR down LIKE ? OR keywords LIKE ?)" for _ in query_terms) + ")")
        final_params = []
        for t in query_terms:
            lt = f"%{t}%"
            final_params.extend([lt, lt, lt])
        final_params.extend(params)
        for t in query_terms:
            lt = f"%{t}%"
            final_params.extend([lt, lt, lt])
    else:
        sql_score = "1"
        final_params = params

    where_sql = ("WHERE " + " AND ".join(where)) if where else ""
    sql = f"""
        SELECT num, cat1, cat2, source, up, down, hengpi, struct, keywords, ({sql_score}) AS score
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
            "source": r[3],
            "up": r[4],
            "down": r[5],
            "hengpi": r[6],
            "structure": r[7],
            "keywords": r[8],
            "score": r[9],
        }
        for r in rows
    ]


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

            # Slight boost for curated 200 couplets and core festive sheep couplets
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
                    "source": source,
                    "up": up,
                    "down": down,
                    "hengpi": hengpi,
                    "structure": struct,
                    "keywords": kws,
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
    parser.add_argument("--json", action="store_true", help="Output JSON instead of Markdown")
    args = parser.parse_args()

    terms = [t.strip() for t in args.query.replace("，", " ").replace(",", " ").split() if t.strip()]
    backend = "sqlite (full library)" if os.path.exists(SQLITE_PATH) else "csv (bundled sheep+spring 4,707)"

    if os.path.exists(SQLITE_PATH):
        results = search_sqlite(terms, args.length, args.category, args.top)
    else:
        results = search_csv(terms, args.length, args.category, args.top)

    if args.json:
        print(json.dumps({"backend": backend, "count": len(results), "results": results}, ensure_ascii=False, indent=2))
        return

    print(f"检索库：{backend} | 命中返回：{len(results)} 条\n")
    for idx, r in enumerate(results, 1):
        hp = f"　横批：{r['hengpi']}" if r["hengpi"] else ""
        print(f"{idx}. [{r['category']} · {r['structure']}] #{r['id']}")
        print(f"   上联：{r['up']}　下联：{r['down']}{hp}")


if __name__ == "__main__":
    main()
