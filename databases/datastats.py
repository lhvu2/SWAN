import sqlite3
from pathlib import Path
import csv

# Directory where the script is located
script_dir = Path(__file__).resolve().parent

schema_output = script_dir / "sqlite_schema_report.txt"
stats_output = script_dir / "overall_stats.csv"

stats_rows = []

with open(schema_output, "w") as out:

    for db_path in Path(".").rglob("*.sqlite"):

        # Skip macOS metadata files
        if "__MACOSX" in db_path.parts or db_path.name.startswith("._"):
            continue

        try:
            out.write("=" * 60 + "\n")
            out.write(f"DATABASE: {db_path}\n")
            out.write("=" * 60 + "\n")

            conn = sqlite3.connect(db_path)
            cur = conn.cursor()

            cur.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type='table'
                ORDER BY name
            """)
            tables = [row[0] for row in cur.fetchall()]

            for table in tables:

                # Column info
                cur.execute(f"PRAGMA table_info('{table}')")
                cols = cur.fetchall()
                num_cols = len(cols)

                # Row count
                cur.execute(f"SELECT COUNT(*) FROM '{table}'")
                num_rows = cur.fetchone()[0]

                stats_rows.append([
                    str(db_path),
                    table,
                    num_rows,
                    num_cols
                ])

                out.write(f"\nTABLE: {table}\n")
                out.write(f"  Rows: {num_rows}\n")
                out.write(f"  Columns: {num_cols}\n\n")

                for col in cols:
                    cid, name, col_type, notnull, default_value, pk = col
                    out.write(
                        f"  {name:<25} {col_type:<15} "
                        f"NOT NULL={notnull} DEFAULT={default_value} PK={pk}\n"
                    )

            out.write("\n")
            conn.close()

        except sqlite3.DatabaseError as e:
            out.write(f"Skipping invalid database: {db_path}\n")
            out.write(f"Reason: {e}\n\n")

# Sort tables by number of rows
stats_rows.sort(key=lambda x: x[2], reverse=True)

# Write CSV summary
with open(stats_output, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["database", "table", "num_rows", "num_columns"])
    writer.writerows(stats_rows)

print(f"Schema report saved to: {schema_output}")
print(f"Overall stats saved to: {stats_output}")
