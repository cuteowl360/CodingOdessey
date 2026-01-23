"""
Database migration - Add enhanced features (AI Helper, Likes, Enhanced Projects)
"""
from app import app, db
from sqlalchemy import text

def migrate():
    with app.app_context():
        try:
            # Create all new tables (ProjectLike, ChatMessage)
            db.create_all()
            print("✅ New tables created (ProjectLike, ChatMessage)")
            
            # Add new columns to Student table
            with db.engine.connect() as conn:
                result = conn.execute(text("PRAGMA table_info(student)"))
                student_columns = [row[1] for row in result]
                
                if 'game_data' not in student_columns:
                    print("Adding game_data column...")
                    conn.execute(text("ALTER TABLE student ADD COLUMN game_data TEXT DEFAULT '{}'"))
                    conn.commit()
                
                if 'hp' not in student_columns:
                    print("Adding hp column...")
                    conn.execute(text("ALTER TABLE student ADD COLUMN hp INTEGER DEFAULT 100"))
                    conn.commit()
                
                if 'max_hp' not in student_columns:
                    print("Adding max_hp column...")
                    conn.execute(text("ALTER TABLE student ADD COLUMN max_hp INTEGER DEFAULT 100"))
                    conn.commit()
                
                if 'runes_collected' not in student_columns:
                    print("Adding runes_collected column...")
                    conn.execute(text("ALTER TABLE student ADD COLUMN runes_collected INTEGER DEFAULT 0"))
                    conn.commit()
            
            # Add new columns to Project table
            with db.engine.connect() as conn:
                result = conn.execute(text("PRAGMA table_info(project)"))
                project_columns = [row[1] for row in result]
                
                if 'difficulty_level' not in project_columns:
                    print("Adding difficulty_level column...")
                    conn.execute(text("ALTER TABLE project ADD COLUMN difficulty_level VARCHAR(20) DEFAULT 'beginner'"))
                    conn.commit()
                
                if 'estimated_time' not in project_columns:
                    print("Adding estimated_time column...")
                    conn.execute(text("ALTER TABLE project ADD COLUMN estimated_time INTEGER"))
                    conn.commit()
                
                if 'required_parts' not in project_columns:
                    print("Adding required_parts column...")
                    conn.execute(text("ALTER TABLE project ADD COLUMN required_parts TEXT"))
                    conn.commit()
                
                if 'tags' not in project_columns:
                    print("Adding tags column...")
                    conn.execute(text("ALTER TABLE project ADD COLUMN tags TEXT"))
                    conn.commit()
                
                if 'demo_video_url' not in project_columns:
                    print("Adding demo_video_url column...")
                    conn.execute(text("ALTER TABLE project ADD COLUMN demo_video_url VARCHAR(500)"))
                    conn.commit()
                
                if 'view_count' not in project_columns:
                    print("Adding view_count column...")
                    conn.execute(text("ALTER TABLE project ADD COLUMN view_count INTEGER DEFAULT 0"))
                    conn.commit()
                
                if 'is_trending' not in project_columns:
                    print("Adding is_trending column...")
                    conn.execute(text("ALTER TABLE project ADD COLUMN is_trending BOOLEAN DEFAULT 0"))
                    conn.commit()
            
            print("\n✨ Migration complete! All features ready to use.")
            print("\n📋 New features added:")
            print("  • 🤖 AI Helper Chatbot (floating widget)")
            print("  • ⭐ Project likes/stars (GitHub-style)")
            print("  • 📊 Enhanced project metadata (difficulty, time, parts, tags)")
            print("  • ✨ AI Copilot in code editor (explain & help)")
            print("  • 🌟 Featured projects section")
            print("  • 👀 Project view tracking")
            
        except Exception as e:
            print(f"❌ Error during migration: {e}")
            raise

if __name__ == "__main__":
    migrate()

