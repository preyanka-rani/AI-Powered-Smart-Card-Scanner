"""
Database Migration Script
Run this to create/update database tables
"""

from app.models.database import init_db, engine
from app.models.card_scan import CardScan

if __name__ == "__main__":
    print("🔄 Running database migrations...")

    try:
        init_db()
        print("✅ Database tables created successfully!")
        print("\nCreated tables:")
        print("- card_scans")

    except Exception as e:
        print(f"❌ Migration failed: {str(e)}")
        exit(1)
