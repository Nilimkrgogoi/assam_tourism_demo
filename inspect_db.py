import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "assam_tourism.db"

def inspect_database(table_name=None):
    if not DB_PATH.exists():
        print(f"Error: Database file not found at {DB_PATH}")
        return

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    if table_name:
        # Show specific table
        try:
            cursor.execute(f"SELECT * FROM {table_name}")
            rows = cursor.fetchall()
            print(f"\n================ TABLE: {table_name} ({len(rows)} rows) ================")
            if rows:
                cols = rows[0].keys()
                # Print header
                print(" | ".join(cols))
                print("-" * 80)
                for r in rows:
                    values = [str(r[c]) if r[c] is not None else "NULL" for c in cols]
                    print(" | ".join(values[:10])) # Show first 10 columns
            else:
                print("Table is empty.")
        except Exception as e:
            print(f"Error reading table '{table_name}': {e}")
    else:
        # Show all tables and row counts
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
        tables = [t[0] for t in cursor.fetchall() if not t[0].startswith("sqlite_")]
        
        print("\n================ ASSAM TOURISM DATABASE OVERVIEW ================")
        print(f"Database File: {DB_PATH}")
        print("=" * 65)
        print(f"{'Table Name':<25} | {'Row Count':<10} | {'Columns'}")
        print("-" * 65)

        for tbl in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {tbl}")
            count = cursor.fetchone()[0]
            cursor.execute(f"PRAGMA table_info({tbl})")
            columns = [col[1] for col in cursor.fetchall()]
            col_preview = ", ".join(columns[:5]) + ("..." if len(columns) > 5 else "")
            print(f"{tbl:<25} | {count:<10} | {col_preview}")

        print("=" * 65)
        print("\n[TIP] To inspect rows of a specific table, run:")
        print("   python inspect_db.py users")
        print("   python inspect_db.py properties")
        print("   python inspect_db.py guide_packages")
        print("   python inspect_db.py grievances")
        print("   python inspect_db.py districts\n")

    conn.close()

if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    inspect_database(arg)
