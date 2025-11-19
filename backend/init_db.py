"""
Database initialization script.
Run this script to create all database tables.
Usage: python init_db.py
"""
import os
from dotenv import load_dotenv
from app import create_app
from database.db import db
from database.models import Conversation, Message, FAQ, AdminUser

load_dotenv()

def init_database():
    """Initialize the database by creating all tables"""
    app = create_app()
    
    with app.app_context():
        try:
            print("Creating database tables...")
            db.create_all()
            print("✓ All database tables created successfully!")
            
            # Verify tables were created
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"\nCreated tables: {', '.join(tables)}")
            
        except Exception as e:
            print(f"✗ Error creating database tables: {e}")
            print("\nMake sure:")
            print("1. Your DATABASE_URL in .env is correct")
            print("2. The PostgreSQL database exists")
            print("3. You have proper permissions to create tables")
            raise

if __name__ == "__main__":
    init_database()

