"""
Create PostgreSQL database
Run this before init_db.py
"""
import psycopg2
from psycopg2 import sql
from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT

# Database connection parameters
DB_HOST = "localhost"
DB_PORT = 2005
DB_USER = "postgres"
DB_PASSWORD = "Asai2005@"
DB_NAME = "maize_detection"

def create_database():
    """Create the database if it doesn't exist"""
    try:
        # Connect to PostgreSQL server (to 'postgres' database)
        print(f"Connecting to PostgreSQL at {DB_HOST}:{DB_PORT}...")
        conn = psycopg2.connect(
            host=DB_HOST,
            port=DB_PORT,
            user=DB_USER,
            password=DB_PASSWORD,
            database="postgres"  # Connect to default database first
        )
        
        # Set autocommit mode
        conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute(
            "SELECT 1 FROM pg_database WHERE datname = %s",
            (DB_NAME,)
        )
        exists = cursor.fetchone()
        
        if exists:
            print(f"✅ Database '{DB_NAME}' already exists!")
        else:
            # Create database
            print(f"Creating database '{DB_NAME}'...")
            cursor.execute(
                sql.SQL("CREATE DATABASE {}").format(sql.Identifier(DB_NAME))
            )
            print(f"✅ Database '{DB_NAME}' created successfully!")
        
        cursor.close()
        conn.close()
        
        print("\n✅ Database setup completed!")
        print(f"\nYou can now run: python init_db.py")
        return True
        
    except psycopg2.Error as e:
        print(f"❌ Error: {e}")
        print("\nPlease verify:")
        print(f"  - PostgreSQL is running on port {DB_PORT}")
        print(f"  - User '{DB_USER}' exists")
        print(f"  - Password is correct")
        print(f"  - PostgreSQL is accepting connections")
        return False

if __name__ == "__main__":
    print("=" * 60)
    print("PostgreSQL Database Creation")
    print("=" * 60)
    print()
    create_database()
