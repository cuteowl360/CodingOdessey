"""
Database initialization script with sample data
Run this to populate the database with badges, challenges, etc.
"""

from app import app, db
from models import Badge, ChallengeMonth, Student, Workshop, WorkshopCategory
from datetime import datetime, timedelta

def init_database():
    """Initialize database with sample data"""
    
    with app.app_context():
        # Clear existing data (optional - comment out for production)
        # db.drop_all()
        # db.create_all()
        
        # ====================================================================
        # CREATE BADGES
        # ====================================================================
        
        badges_data = [
            # Achievement Badges
            {
                'name': 'First Step',
                'description': 'Attend your first workshop',
                'icon_emoji': '🚀',
                'required_xp': 0,
                'required_projects': 1,
                'required_level': 1,
                'category': 'achievement'
            },
            {
                'name': 'Creative Engineer',
                'description': 'Submit your first project',
                'icon_emoji': '⚙️',
                'required_xp': 50,
                'required_projects': 1,
                'required_level': 1,
                'category': 'achievement'
            },
            {
                'name': 'Builder',
                'description': 'Complete 5 projects',
                'icon_emoji': '🏗️',
                'required_xp': 500,
                'required_projects': 5,
                'required_level': 2,
                'category': 'achievement'
            },
            {
                'name': 'Master Creator',
                'description': 'Complete 25 projects',
                'icon_emoji': '✨',
                'required_xp': 2500,
                'required_projects': 25,
                'required_level': 6,
                'category': 'achievement'
            },
            
            # Path Badges
            {
                'name': 'Coding Cadet',
                'description': 'Complete 3 coding workshops',
                'icon_emoji': '💻',
                'required_xp': 300,
                'required_projects': 3,
                'required_level': 1,
                'category': 'path'
            },
            {
                'name': 'Science Solver',
                'description': 'Complete 3 science workshops',
                'icon_emoji': '🧪',
                'required_xp': 300,
                'required_projects': 3,
                'required_level': 1,
                'category': 'path'
            },
            {
                'name': 'Robot Master',
                'description': 'Complete 3 robotics workshops',
                'icon_emoji': '🤖',
                'required_xp': 300,
                'required_projects': 3,
                'required_level': 1,
                'category': 'path'
            },
            {
                'name': 'Math Wizard',
                'description': 'Complete 3 math workshops',
                'icon_emoji': '🧮',
                'required_xp': 300,
                'required_projects': 3,
                'required_level': 1,
                'category': 'path'
            },
            
            # Leadership Badges
            {
                'name': 'Community Star',
                'description': 'Get featured project',
                'icon_emoji': '⭐',
                'required_xp': 1000,
                'required_projects': 10,
                'required_level': 3,
                'category': 'leadership'
            },
            {
                'name': 'Mentor',
                'description': 'Help other students',
                'icon_emoji': '👨‍🏫',
                'required_xp': 2000,
                'required_projects': 15,
                'required_level': 5,
                'category': 'leadership'
            },
        ]
        
        existing_badges = Badge.query.all()
        if not existing_badges:
            for badge_data in badges_data:
                badge = Badge(**badge_data)
                db.session.add(badge)
            db.session.commit()
            print(f"✅ Created {len(badges_data)} badges")
        else:
            print(f"⚠️  Badges already exist ({len(existing_badges)} found)")
        
        # ====================================================================
        # CREATE CHALLENGE MONTHS
        # ====================================================================
        
        challenge_data = [
            {
                'month': 'November 2025',
                'title': 'Build Something That Moves',
                'description': 'Create a project that moves, rotates, or flows. Could be a spinning top, rolling ball, or water wheel!',
                'theme': 'Motion & Mechanics',
                'bonus_xp': 250,
                'start_date': datetime.utcnow(),
                'end_date': datetime.utcnow() + timedelta(days=30)
            },
            {
                'month': 'December 2025',
                'title': 'Code a Game',
                'description': 'Program a simple game using your favorite coding language.',
                'theme': 'Game Dev',
                'bonus_xp': 300,
                'start_date': datetime.utcnow() + timedelta(days=30),
                'end_date': datetime.utcnow() + timedelta(days=60)
            },
        ]
        
        existing_challenges = ChallengeMonth.query.all()
        if not existing_challenges:
            for challenge in challenge_data:
                c = ChallengeMonth(**challenge)
                db.session.add(c)
            db.session.commit()
            print(f"✅ Created {len(challenge_data)} challenges")
        else:
            print(f"⚠️  Challenges already exist ({len(existing_challenges)} found)")
        
        # ====================================================================
        # CREATE SAMPLE WORKSHOPS
        # ====================================================================
        
        workshop_data = [
            {
                'title': 'Introduction to Python',
                'description': 'Learn the basics of Python programming. Perfect for beginners!',
                'category': WorkshopCategory.CODING,
                'difficulty': 1,
                'session_date': datetime.utcnow() + timedelta(days=3),
                'duration_minutes': 60,
                'zoom_link': 'https://zoom.us/j/example1',
                'xp_reward': 100,
                'max_students': 30
            },
            {
                'title': 'Building Your First Robot',
                'description': 'Assemble and program a basic robot with sensors.',
                'category': WorkshopCategory.ROBOTICS,
                'difficulty': 2,
                'session_date': datetime.utcnow() + timedelta(days=5),
                'duration_minutes': 90,
                'zoom_link': 'https://zoom.us/j/example2',
                'xp_reward': 150,
                'max_students': 25
            },
            {
                'title': 'The Science of Sound',
                'description': 'Explore how sound waves work with fun experiments.',
                'category': WorkshopCategory.SCIENCE,
                'difficulty': 1,
                'session_date': datetime.utcnow() + timedelta(days=7),
                'duration_minutes': 60,
                'zoom_link': 'https://zoom.us/j/example3',
                'xp_reward': 100,
                'max_students': 35
            },
            {
                'title': 'Math in Motion: Calculus Basics',
                'description': 'Discover how math describes real-world movement.',
                'category': WorkshopCategory.MATH,
                'difficulty': 3,
                'session_date': datetime.utcnow() + timedelta(days=10),
                'duration_minutes': 75,
                'zoom_link': 'https://zoom.us/j/example4',
                'xp_reward': 120,
                'max_students': 20
            },
            {
                'title': 'Design Thinking Workshop',
                'description': 'Learn to solve problems creatively using design principles.',
                'category': WorkshopCategory.DESIGN,
                'difficulty': 2,
                'session_date': datetime.utcnow() + timedelta(days=12),
                'duration_minutes': 90,
                'zoom_link': 'https://zoom.us/j/example5',
                'xp_reward': 130,
                'max_students': 30
            },
        ]
        
        existing_workshops = Workshop.query.all()
        if not existing_workshops:
            for workshop in workshop_data:
                w = Workshop(**workshop)
                db.session.add(w)
            db.session.commit()
            print(f"✅ Created {len(workshop_data)} sample workshops")
        else:
            print(f"⚠️  Workshops already exist ({len(existing_workshops)} found)")
        
        # ====================================================================
        # CREATE SAMPLE STUDENT
        # ====================================================================
        
        sample_student = Student.query.filter_by(username='demo_student').first()
        if not sample_student:
            student = Student(
                username='demo_student',
                email='demo@stemstar.local',
                first_name='Demo',
                last_name='Student',
                bio='Learning STEM the fun way! 🚀',
                total_xp=350,
                level=1
            )
            student.set_password('demo123')
            db.session.add(student)
            db.session.commit()
            print(f"✅ Created demo student: demo_student (password: demo123)")
        else:
            print(f"⚠️  Demo student already exists")
        
        print("\n✨ Database initialization complete!")


if __name__ == '__main__':
    init_database()

