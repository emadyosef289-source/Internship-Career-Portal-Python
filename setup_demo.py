from pathlib import Path
from database import initialize, connect

root = Path(__file__).resolve().parent
db_path = root / "data" / "portal.db"

initialize(db_path)

with connect(db_path) as db:
    db.executescript(
        (root / "seed_data.sql").read_text(encoding="utf-8")
    )

print("Database and demo data are ready")