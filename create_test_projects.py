"""
Generate test projects for STEM Star platform
"""
import os
import sys
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.dirname(__file__))

from app import app, db
from models import Student, Project, ProjectStatus

def create_test_projects():
    """Create sample projects with various categories"""
    
    with app.app_context():
        # Get or create a test user
        test_user = Student.query.filter_by(username='testuser').first()
        if not test_user:
            test_user = Student(
                username='testuser',
                email='test@stem-star.local',
                first_name='Test',
                last_name='Creator'
            )
            test_user.set_password('testpass123')
            db.session.add(test_user)
            db.session.commit()
            print(f"✓ Created test user: {test_user.username}")

        # Sample project data
        projects_data = [
            {
                'title': 'AI Chatbot Builder',
                'description': 'A Python-based chatbot that uses NLP to understand and respond to user queries. Trained on common Q&A patterns.',
                'category': 'coding',
                'file_path': 'sample_chatbot.py'
            },
            {
                'title': 'Mars Rover Simulation',
                'description': 'Arduino-controlled robot that navigates a maze using sensors. Features autonomous navigation and obstacle detection.',
                'category': 'robotics',
                'file_path': 'rover_code.ino'
            },
            {
                'title': 'Acid-Base Titration Experiment',
                'description': 'Step-by-step guide to performing accurate titration with detailed measurements and safety procedures for chemistry labs.',
                'category': 'science',
                'file_path': 'titration_guide.pdf'
            },
            {
                'title': 'Fractal Geometry Explorer',
                'description': 'Interactive visualization tool for exploring Mandelbrot and Julia sets with zoom capabilities and color mapping.',
                'category': 'math',
                'file_path': 'fractal_explorer.py'
            },
            {
                'title': '3D Printed Mechanical Hand',
                'description': 'Complete CAD files and assembly guide for a fully articulated robotic hand printed in PLA. Includes servo control code.',
                'category': 'design',
                'file_path': 'robotic_hand_model.zip'
            },
            {
                'title': 'Water Filtration System',
                'description': 'DIY multi-stage water purification system using sand, gravel, and activated charcoal. Includes efficiency testing results.',
                'category': 'engineering',
                'file_path': 'water_filter_design.pdf'
            },
            {
                'title': 'Game AI Algorithm Implementation',
                'description': 'Implementation of minimax and alpha-beta pruning algorithms for chess. Includes performance benchmarks and optimization tips.',
                'category': 'coding',
                'file_path': 'chess_ai.py'
            },
            {
                'title': 'Drone Flight Controller',
                'description': 'Custom firmware for quadcopter stabilization using gyroscope and accelerometer data. Real-time PID control tuning.',
                'category': 'robotics',
                'file_path': 'drone_firmware.ino'
            }
        ]

        # Create projects
        created_count = 0
        for proj_data in projects_data:
            existing = Project.query.filter_by(
                title=proj_data['title'],
                student_id=test_user.id
            ).first()
            
            if not existing:
                project = Project(
                    title=proj_data['title'],
                    description=proj_data['description'],
                    category=proj_data['category'],
                    file_path=proj_data['file_path'],
                    student_id=test_user.id,
                    status=ProjectStatus.APPROVED,
                    submitted_at=datetime.utcnow()
                )
                # Add some stem sparks for variety
                import random
                project.stem_sparks = random.randint(0, 50)
                
                db.session.add(project)
                created_count += 1
        
        if created_count > 0:
            db.session.commit()
            print(f"✓ Created {created_count} test projects")
            
            # Display created projects
            projects = Project.query.filter_by(student_id=test_user.id).all()
            print(f"\nTotal projects by {test_user.username}:")
            for p in projects:
                print(f"  • {p.title} ({p.category}) - {p.stem_sparks} sparks")
        else:
            print("✓ All test projects already exist")

        # Print summary
        total_projects = Project.query.filter_by(status=ProjectStatus.APPROVED).count()
        print(f"\n📊 Total approved projects: {total_projects}")

if __name__ == '__main__':
    print("🚀 Generating STEM Star test projects...\n")
    create_test_projects()
    print("\n✅ Done!")

