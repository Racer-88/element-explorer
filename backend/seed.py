"""Load a local CSV into SQLite. Existing elements are not overwritten."""
import argparse
import csv
from pathlib import Path

from backend.database import Base, SessionLocal, engine
from backend.models import Element
from backend.schemas import ElementIn

DEFAULT_CSV = Path(__file__).parent / "data" / "elements.csv"


def seed(path=DEFAULT_CSV):
    Base.metadata.create_all(bind=engine)
    added = 0
    with open(path, encoding="utf-8-sig", newline="") as file, SessionLocal() as db:
        for row in csv.DictReader(file):
            data = ElementIn(
                atomic_number=row["AtomicNumber"], symbol=row["Symbol"],
                name=row["Name"], atomic_mass=row["AtomicWeight"],
                category=row["GroupBlock"], state=row["StandardState"],
            )
            existing = db.query(Element).filter(
                (Element.atomic_number == data.atomic_number) | (Element.symbol == data.symbol)
            ).first()
            if existing is None:
                db.add(Element(**data.model_dump()))
                added += 1
        db.commit()
    return added


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", default=DEFAULT_CSV)
    args = parser.parse_args()
    print(f"Added {seed(args.csv)} elements.")
