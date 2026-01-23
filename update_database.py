"""Update database with new lesson challenge columns"""

from app import app, db
import sqlite3

def update_database():
    """Add challenge columns to lesson table"""
    
    db_path = 'instance/stem_star.db'
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if columns already exist
        cursor.execute("PRAGMA table_info(lesson)")
        columns = [col[1] for col in cursor.fetchall()]
        
        # Add missing columns
        if 'challenge_description' not in columns:
            print("Adding challenge_description column...")
            cursor.execute("ALTER TABLE lesson ADD COLUMN challenge_description TEXT")
            
        if 'challenge_starter_code' not in columns:
            print("Adding challenge_starter_code column...")
            cursor.execute("ALTER TABLE lesson ADD COLUMN challenge_starter_code TEXT")
            
        if 'challenge_solution' not in columns:
            print("Adding challenge_solution column...")
            cursor.execute("ALTER TABLE lesson ADD COLUMN challenge_solution TEXT")
            
        if 'challenge_hints' not in columns:
            print("Adding challenge_hints column...")
            cursor.execute("ALTER TABLE lesson ADD COLUMN challenge_hints TEXT")
        
        conn.commit()
        conn.close()
        
        print("\n✅ Database updated successfully!")
        print("Now run: python add_intro_lessons.py")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    update_database()

