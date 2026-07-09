"""
Run this once to create all database tables defined in app/models/models.py.
Usage (from backend/ folder, with hcp-crm conda env active):
    python create_tables.py
"""

from app.database.db import engine, Base
from app.models import models  # noqa: F401  (import ensures models are registered)


def main():
    print("Creating all tables in the database...")
    Base.metadata.create_all(bind=engine)
    print("✅ Tables created successfully:")
    for table_name in Base.metadata.tables.keys():
        print(f"   - {table_name}")


if __name__ == "__main__":
    main()