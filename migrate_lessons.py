"""
Migrate database to add challenge columns to Lesson table
"""

from app import app, db
import sqlite3
import os

def migrate_database():
    """Add challenge columns to existing lesson table"""
    
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'stem_star.db')
    
    print(f"🔧 Migrating database: {db_path}")
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if columns already exist
    cursor.execute("PRAGMA table_info(lesson)")
    columns = [column[1] for column in cursor.fetchall()]
    
    print(f"📋 Existing columns: {columns}")
    
    # Add new columns if they don't exist
    new_columns = [
        ('challenge_description', 'TEXT'),
        ('challenge_starter_code', 'TEXT'),
        ('challenge_solution', 'TEXT'),
        ('challenge_hints', 'TEXT')
    ]
    
    for col_name, col_type in new_columns:
        if col_name not in columns:
            try:
                cursor.execute(f"ALTER TABLE lesson ADD COLUMN {col_name} {col_type}")
                print(f"✅ Added column: {col_name}")
            except sqlite3.OperationalError as e:
                print(f"⚠️  Column {col_name} might already exist: {e}")
        else:
            print(f"ℹ️  Column {col_name} already exists")
    
    conn.commit()
    conn.close()
    
    print("\n🎉 Database migration complete!")

if __name__ == '__main__':
    migrate_database()

