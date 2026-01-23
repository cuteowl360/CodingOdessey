"""
Add Interactive Programming Lessons to Database
This script creates the "Intro to Programming" topic with interactive coding challenges
"""

from app import app, db
from models import Topic, Lesson

def create_intro_programming_lessons():
    """Create interactive programming lessons for beginners"""
    
    with app.app_context():
        # Check if topic exists
        topic = Topic.query.filter_by(title="Intro to Programming").first()
        
        if not topic:
            # Create the topic
            from models import WorkshopCategory
            topic = Topic(
                title="Intro to Programming",
                description="Learn the fundamentals of programming with Python! Create variables, use loops, build functions, and make your first programs. Each lesson includes hands-on coding challenges.",
                category=WorkshopCategory.CODING,
                difficulty=1
            )
            db.session.add(topic)
            db.session.commit()
            print(f"✅ Created topic: {topic.title}")
        else:
            print(f"ℹ️  Topic already exists: {topic.title}")
        
        # Lesson 1: Variables and Print
        lesson1 = Lesson(
            topic_id=topic.id,
            title="Variables & Printing",
            description="Learn how to store information in variables and display messages to users!",
            video_url="https://www.youtube.com/watch?v=rfscVS0vtbw",
            order=1,
            duration_minutes=15,
            learning_objectives="""
            <ul>
                <li>Create and use variables to store data</li>
                <li>Print messages and values to the screen</li>
                <li>Combine text and variables in output</li>
                <li>Use different data types (strings, numbers)</li>
            </ul>
            """,
            challenge_description="Create a program that introduces yourself! Store your name, age, and favorite hobby in variables, then print a creative introduction.",
            challenge_starter_code="""# Welcome to your first coding challenge! 🎉
# Fill in the variables below with your information

name = "Your Name Here"
age = 0
hobby = "Your Favorite Hobby"

# Now print an introduction using your variables
# Example: print("Hi! My name is", name)

# Your code here:


""",
            challenge_hints="""
            <p><strong>Hint 1:</strong> Variables store information like: <code>name = "Alex"</code></p>
            <p><strong>Hint 2:</strong> Print multiple things: <code>print("Hello", name, "you are", age)</code></p>
            <p><strong>Hint 3:</strong> Get creative! Add emojis or make it funny!</p>
            """,
            xp_reward=50
        )
        
        # Lesson 2: Math & Calculations
        lesson2 = Lesson(
            topic_id=topic.id,
            title="Math & Calculations",
            description="Learn how to use Python as a super calculator! Add, subtract, multiply, and more.",
            video_url="https://www.youtube.com/watch?v=khKv-8q7YmY",
            order=2,
            duration_minutes=15,
            learning_objectives="""
            <ul>
                <li>Perform basic math operations (+, -, *, /)</li>
                <li>Use variables in calculations</li>
                <li>Apply order of operations</li>
                <li>Create useful calculation programs</li>
            </ul>
            """,
            challenge_description="Build a tip calculator! Ask the user for a restaurant bill amount and calculate a 15% tip and the total cost.",
            challenge_starter_code="""# Tip Calculator Challenge 💵

# Get the bill amount (for now, just set it as a variable)
bill_amount = 50.00  # You can change this number

# Calculate 15% tip
tip = 0  # Your code: bill_amount * 0.15

# Calculate total
total = 0  # Your code: bill_amount + tip

# Print the results
print("Bill:", bill_amount)
# Print tip and total here


""",
            challenge_hints="""
            <p><strong>Hint 1:</strong> To get 15%, multiply by 0.15: <code>tip = bill_amount * 0.15</code></p>
            <p><strong>Hint 2:</strong> Total is bill plus tip: <code>total = bill_amount + tip</code></p>
            <p><strong>Hint 3:</strong> Format nicely: <code>print("Tip: $", tip)</code></p>
            """,
            xp_reward=50
        )
        
        # Lesson 3: If Statements
        lesson3 = Lesson(
            topic_id=topic.id,
            title="Making Decisions with If Statements",
            description="Make your programs smart! Learn how to make decisions based on conditions.",
            video_url="https://www.youtube.com/watch?v=f4KOjWS_KZs",
            order=3,
            duration_minutes=20,
            learning_objectives="""
            <ul>
                <li>Use if, elif, and else statements</li>
                <li>Compare values with ==, >, <, >=, <=</li>
                <li>Create programs that make decisions</li>
                <li>Combine multiple conditions</li>
            </ul>
            """,
            challenge_description="Create a grade checker! Based on a score (0-100), print whether the grade is an A, B, C, D, or F.",
            challenge_starter_code="""# Grade Checker Challenge 📊

score = 85  # Change this to test different grades

# Write if/elif/else statements to check the grade
# A: 90-100, B: 80-89, C: 70-79, D: 60-69, F: below 60

if score >= 90:
    print("Grade: A - Excellent!")
# Add more conditions here...



""",
            challenge_hints="""
            <p><strong>Hint 1:</strong> Use elif for multiple conditions: <code>elif score >= 80:</code></p>
            <p><strong>Hint 2:</strong> Order matters! Check highest scores first</p>
            <p><strong>Hint 3:</strong> Use else for the final case (F grade)</p>
            """,
            xp_reward=60
        )
        
        # Lesson 4: Loops
        lesson4 = Lesson(
            topic_id=topic.id,
            title="Repeating with Loops",
            description="Stop repeating yourself! Use loops to run code multiple times automatically.",
            video_url="https://www.youtube.com/watch?v=6iF8Xb7Z3wQ",
            order=4,
            duration_minutes=20,
            learning_objectives="""
            <ul>
                <li>Use for loops to repeat actions</li>
                <li>Use range() to create number sequences</li>
                <li>Loop through lists of items</li>
                <li>Use while loops for conditional repeating</li>
            </ul>
            """,
            challenge_description="Create a countdown program! Use a loop to print numbers from 10 down to 1, then print 'Blastoff!'",
            challenge_starter_code="""# Countdown Challenge 🚀

# Use a for loop to count down from 10 to 1
# Hint: range(10, 0, -1) counts backwards!

for number in range(10, 0, -1):
    print(number)
    # Add a pause? (optional)

print("Blastoff! 🚀")

# BONUS: Can you make it print stars too?
# Like: "10 ⭐⭐⭐", "9 ⭐⭐⭐", etc.

""",
            challenge_hints="""
            <p><strong>Hint 1:</strong> <code>range(10, 0, -1)</code> creates [10, 9, 8, 7, 6, 5, 4, 3, 2, 1]</p>
            <p><strong>Hint 2:</strong> Use <code>print(number)</code> inside the loop</p>
            <p><strong>Hint 3:</strong> For bonus, multiply a string: <code>"⭐" * number</code></p>
            """,
            xp_reward=60
        )
        
        # Lesson 5: Lists
        lesson5 = Lesson(
            topic_id=topic.id,
            title="Lists: Storing Multiple Items",
            description="Learn how to store and work with collections of data using lists!",
            video_url="https://www.youtube.com/watch?v=tw7ror9x32s",
            order=5,
            duration_minutes=20,
            learning_objectives="""
            <ul>
                <li>Create and modify lists</li>
                <li>Add and remove items from lists</li>
                <li>Access items by index</li>
                <li>Loop through lists</li>
            </ul>
            """,
            challenge_description="Create a favorite things list! Make a list of your 5 favorite things, then print each one with a number.",
            challenge_starter_code="""# Favorite Things Challenge ⭐

# Create a list of your 5 favorite things
favorites = ["pizza", "video games", "dogs", "summer", "music"]

# Print each item with its number
# Example output:
# 1. pizza
# 2. video games
# etc.

count = 1
for item in favorites:
    # Print the count and item here
    count += 1

# BONUS: Add a new favorite to the list
# favorites.append("new thing")

""",
            challenge_hints="""
            <p><strong>Hint 1:</strong> Lists use square brackets: <code>my_list = ["a", "b", "c"]</code></p>
            <p><strong>Hint 2:</strong> Print with number: <code>print(count, ".", item)</code></p>
            <p><strong>Hint 3:</strong> Use <code>append()</code> to add items: <code>favorites.append("ice cream")</code></p>
            """,
            xp_reward=60
        )
        
        # Lesson 6: Functions
        lesson6 = Lesson(
            topic_id=topic.id,
            title="Creating Your Own Functions",
            description="Package your code into reusable functions! Write code once, use it many times.",
            video_url="https://www.youtube.com/watch?v=9Os0o3wzS_I",
            order=6,
            duration_minutes=25,
            learning_objectives="""
            <ul>
                <li>Define functions with def</li>
                <li>Use parameters to pass information</li>
                <li>Return values from functions</li>
                <li>Call functions multiple times</li>
            </ul>
            """,
            challenge_description="Create a greeting function! Write a function that takes a name and time of day, then returns a personalized greeting.",
            challenge_starter_code="""# Function Challenge 👋

# Define a function called 'greet' that takes name and time_of_day
def greet(name, time_of_day):
    # Create a greeting message
    message = "Good " + time_of_day + ", " + name + "!"
    return message

# Test your function with different inputs
print(greet("Alex", "morning"))
print(greet("Jordan", "afternoon"))

# BONUS: Create a function that calculates area of a rectangle
# def calculate_area(length, width):
#     ...

""",
            challenge_hints="""
            <p><strong>Hint 1:</strong> Functions start with <code>def function_name(parameters):</code></p>
            <p><strong>Hint 2:</strong> Use <code>return</code> to send back a result</p>
            <p><strong>Hint 3:</strong> Combine strings with +: <code>"Hello" + name</code></p>
            """,
            xp_reward=70
        )
        
        # Add all lessons to database
        lessons = [lesson1, lesson2, lesson3, lesson4, lesson5, lesson6]
        
        for lesson in lessons:
            existing = Lesson.query.filter_by(topic_id=topic.id, order=lesson.order).first()
            if not existing:
                db.session.add(lesson)
                print(f"✅ Added: Lesson {lesson.order} - {lesson.title}")
            else:
                print(f"ℹ️  Lesson {lesson.order} already exists")
        
        db.session.commit()
        print("\n🎉 All intro programming lessons created successfully!")
        print(f"📚 Topic: {topic.title}")
        print(f"📝 Total Lessons: {len(lessons)}")
        print(f"⚡ Total XP Available: {sum(l.xp_reward for l in lessons)}")

if __name__ == '__main__':
    print("🚀 Creating Intro to Programming lessons...\n")
    create_intro_programming_lessons()
    print("\n✨ Done! Students can now start learning!")

