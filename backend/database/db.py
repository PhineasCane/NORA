from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    db.init_app(app)
    with app.app_context():
        # Import all models to ensure they're registered
        from database.models import Conversation, Message, FAQ, AdminUser
        
        try:
            # Create all tables
            db.create_all()
            print("✓ PostgreSQL Database initialized successfully")
            print("✓ Database tables created/verified")
        except Exception as e:
            print(f"⚠ Warning: Error creating database tables: {e}")
            print("  Make sure your DATABASE_URL is correct and the database exists")
            raise
