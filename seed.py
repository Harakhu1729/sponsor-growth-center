"""python app/seed.py [--force]  -> (re)load original dataset into DATABASE_URL or local SQLite."""
import sys
sys.path.insert(0, __import__("os").path.dirname(__file__))
import db
db.seed(db.get_engine(), force="--force" in sys.argv)
print("seeded", db.backend())
