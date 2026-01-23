"""
Add Topics and Lessons to Database
Run this to create sample Khan Academy-style sequential learning content
"""

from app import app, db
from models import Topic, Lesson, WorkshopCategory

def add_sample_topics_and_lessons():
    """Add sample topics with sequential lessons"""
    
    with app.app_context():
        # Create tables if they don't exist
        db.create_all()
        
        # Check if topics already exist
        if Topic.query.first():
            print("Topics already exist! Skipping...")
            return
        
        # Topic 1: Intro to Python Programming
        python_topic = Topic(
            title="Intro to Python Programming",
            description="Learn Python from scratch with step-by-step video lessons",
            category=WorkshopCategory.CODING,
            difficulty=1,
            thumbnail="/static/planet1.png"
        )
        db.session.add(python_topic)
        db.session.flush()  # Get the ID
        
        # Add lessons for Python topic
        python_lessons = [
            {
                "title": "What is Python?",
                "description": "Introduction to Python programming language and why it's awesome for beginners",
                "video_url": "https://www.youtube.com/watch?v=kqtD5dpn9C8",
                "order": 1,
                "duration_minutes": 8,
                "learning_objectives": "<ul><li>What Python is used for</li><li>Why Python is beginner-friendly</li><li>Setting up your first program</li></ul>",
                "xp_reward": 50
            },
            {
                "title": "Variables and Data Types",
                "description": "Learn how to store information using variables and different data types",
                "video_url": "https://www.youtube.com/watch?v=Z1Yd7upQsXY",
                "order": 2,
                "duration_minutes": 12,
                "learning_objectives": "<ul><li>Creating variables</li><li>Understanding strings, numbers, and booleans</li><li>Type conversion</li></ul>",
                "xp_reward": 50
            },
            {
                "title": "Input and Output",
                "description": "Get user input and display output with print() and input() functions",
                "video_url": "https://www.youtube.com/watch?v=FhoASwgvZHk",
                "order": 3,
                "duration_minutes": 10,
                "learning_objectives": "<ul><li>Using print() function</li><li>Getting user input</li><li>Creating interactive programs</li></ul>",
                "xp_reward": 50
            },
            {
                "title": "If Statements and Conditions",
                "description": "Make decisions in your code using if, elif, and else statements",
                "video_url": "https://www.youtube.com/watch?v=DZwmZ8Usvnk",
                "order": 4,
                "duration_minutes": 15,
                "learning_objectives": "<ul><li>Comparison operators</li><li>If-elif-else logic</li><li>Boolean conditions</li></ul>",
                "xp_reward": 75
            },
            {
                "title": "Loops: For and While",
                "description": "Repeat code efficiently using for loops and while loops",
                "video_url": "https://www.youtube.com/watch?v=6iF8Xb7Z3wQ",
                "order": 5,
                "duration_minutes": 18,
                "learning_objectives": "<ul><li>For loops with range()</li><li>While loops</li><li>Break and continue</li></ul>",
                "xp_reward": 100
            }
        ]
        
        for lesson_data in python_lessons:
            lesson = Lesson(topic_id=python_topic.id, **lesson_data)
            db.session.add(lesson)
        
        # Topic 2: Intro to Robotics
        robotics_topic = Topic(
            title="Robotics Basics",
            description="Build and program your first robot with step-by-step guidance",
            category=WorkshopCategory.ROBOTICS,
            difficulty=2,
            thumbnail="/static/planet2.png"
        )
        db.session.add(robotics_topic)
        db.session.flush()
        
        # Add lessons for Robotics topic
        robotics_lessons = [
            {
                "title": "What is a Robot?",
                "description": "Understand the basics of robotics and what makes a machine a robot",
                "video_url": "https://www.youtube.com/watch?v=8wHJjLMnikU",
                "order": 1,
                "duration_minutes": 10,
                "learning_objectives": "<ul><li>Definition of a robot</li><li>Types of robots</li><li>Sensors and actuators</li></ul>",
                "xp_reward": 50
            },
            {
                "title": "Building Your First Robot",
                "description": "Assemble a simple robot using basic components",
                "video_url": "https://www.youtube.com/watch?v=lX5zjbZvooI",
                "order": 2,
                "duration_minutes": 20,
                "learning_objectives": "<ul><li>Robot components</li><li>Assembly process</li><li>Testing motors</li></ul>",
                "xp_reward": 75
            },
            {
                "title": "Programming Robot Movement",
                "description": "Write code to make your robot move forward, backward, and turn",
                "video_url": "https://www.youtube.com/watch?v=e_04ZrNroTo",
                "order": 3,
                "duration_minutes": 15,
                "learning_objectives": "<ul><li>Motor control basics</li><li>Movement commands</li><li>Speed and direction</li></ul>",
                "xp_reward": 100
            }
        ]
        
        for lesson_data in robotics_lessons:
            lesson = Lesson(topic_id=robotics_topic.id, **lesson_data)
            db.session.add(lesson)
        
        # Topic 3: Science Experiments
        science_topic = Topic(
            title="Fun Science Experiments",
            description="Hands-on science experiments you can do at home",
            category=WorkshopCategory.SCIENCE,
            difficulty=1,
            thumbnail="/static/planet3.png"
        )
        db.session.add(science_topic)
        db.session.flush()
        
        science_lessons = [
            {
                "title": "Volcano Eruption Experiment",
                "description": "Create a volcanic eruption using household items",
                "video_url": "https://www.youtube.com/watch?v=0p2rZJP8ku8",
                "order": 1,
                "duration_minutes": 8,
                "learning_objectives": "<ul><li>Chemical reactions</li><li>Acids and bases</li><li>Safety procedures</li></ul>",
                "xp_reward": 50
            },
            {
                "title": "Static Electricity Magic",
                "description": "Explore static electricity with fun demonstrations",
                "video_url": "https://www.youtube.com/watch?v=yc2-363MIQs",
                "order": 2,
                "duration_minutes": 12,
                "learning_objectives": "<ul><li>What is static electricity</li><li>Charging objects</li><li>Lightning explanation</li></ul>",
                "xp_reward": 50
            }
        ]
        
        for lesson_data in science_lessons:
            lesson = Lesson(topic_id=science_topic.id, **lesson_data)
            db.session.add(lesson)
        
        # Commit all changes
        db.session.commit()
        print("✅ Successfully added 3 topics with sequential lessons!")
        print(f"   - {python_topic.title}: {len(python_lessons)} lessons")
        print(f"   - {robotics_topic.title}: {len(robotics_lessons)} lessons")
        print(f"   - {science_topic.title}: {len(science_lessons)} lessons")
        print("\n🎓 Visit /topics to see your new Khan Academy-style learning platform!")


if __name__ == "__main__":
    add_sample_topics_and_lessons()

