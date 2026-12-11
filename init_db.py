import os
import sqlite3
from contextlib import closing
from pathlib import Path


folder = Path(__file__).resolve().parent
schema = (folder / "schema.sql").read_text(encoding="utf-8-sig")
seed = (folder / "seed.sql").read_text(encoding="utf-8-sig")
db_path = Path(os.environ.get("WIREMIT_DB", "wiremit.db"))

try:
    db_path.touch(exist_ok=False)
except FileExistsError:
    raise SystemExit(f"{db_path} already exists. Nothing changed.")

try:
    with closing(sqlite3.connect(db_path)) as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript("BEGIN;\n" + schema + "\n" + seed + "\nCOMMIT;")
except sqlite3.Error:
    db_path.unlink()
    raise

print(f"Created and seeded {db_path}")


