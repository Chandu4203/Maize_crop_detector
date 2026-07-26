"""
Database Initialization Script

Run this to create all database tables
"""
from app.database import init_db, engine, SessionLocal
from app.models import Disease
from app.config import settings


def create_tables():
    """Create all database tables"""
    print("Creating database tables...")
    init_db()
    print("✅ Tables created successfully!")


def seed_initial_data():
    """Add initial disease data (MVP version - 4 simple records)"""
    db = SessionLocal()
    
    try:
        print("\n📝 Seeding initial data...")
        
        # Check if data already exists
        existing_diseases = db.query(Disease).count()
        if existing_diseases > 0:
            print("⚠️  Data already exists. Skipping seed.")
            return
        
        # Create 4 diseases matching YOLO model output
        # Model trained on: ['Blight', 'Common rust', 'Gray Leaf Spot', 'Healthy']
        # IDs: 1, 2, 3, 4 (simple and predictable)
        diseases = [
            Disease(id=1, disease_name="Blight"),
            Disease(id=2, disease_name="Common rust"),
            Disease(id=3, disease_name="Gray Leaf Spot"),
            Disease(id=4, disease_name="Healthy")
        ]
        
        db.add_all(diseases)
        db.commit()
        print(f"✅ Added {len(diseases)} diseases")
        
        print("\n✅ Initial data seeded successfully!")
        print("\n   Disease IDs:")
        print("   1 - Blight")
        print("   2 - Common rust")
        print("   3 - Gray Leaf Spot")
        print("   4 - Healthy")
        
    except Exception as e:
        print(f"❌ Error seeding data: {e}")
        db.rollback()
    finally:
        db.close()


def main():
    """Main initialization function"""
    print("=" * 60)
    print("Maize Leaf Disease Detection - Database Initialization")
    print("=" * 60)
    print(f"\nDatabase: {settings.DB_NAME}")
    print(f"Host: {settings.DB_HOST}:{settings.DB_PORT}")
    print(f"User: {settings.DB_USER}")
    print()
    
    try:
        # Test database connection
        print("Testing database connection...")
        engine.connect()
        print("✅ Database connection successful!")
        
        # Create tables
        create_tables()
        
        # Seed initial data
        seed_initial_data()
        
        print("\n" + "=" * 60)
        print("✅ Database initialization completed successfully!")
        print("=" * 60)
        print("\n🚀 You can now start the API server:")
        print("   uvicorn app.main:app --reload")
        print()
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nPlease ensure:")
        print("1. PostgreSQL is running")
        print("2. Database 'maize_detection' exists")
        print("3. Credentials in .env are correct")
        print("4. Port 2005 is accessible")


if __name__ == "__main__":
    main()
