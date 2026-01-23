"""
Coding Odyssey Database Models
Complete ORM schema for the gamified learning platform
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import enum

db = SQLAlchemy()


# ============================================================================
# ENUMS
# ============================================================================

class UserRole(enum.Enum):
    """User roles in the system"""
    STUDENT = "student"
    VOLUNTEER = "volunteer"
    ADMIN = "admin"


class ProjectStatus(enum.Enum):
    """Project submission status"""
    DRAFT = "draft"
    SUBMITTED = "submitted"
    APPROVED = "approved"
    FEATURED = "featured"


class WorkshopCategory(enum.Enum):
    """Workshop topic categories"""
    CODING = "coding"
    ROBOTICS = "robotics"
    SCIENCE = "science"
    MATH = "math"
    DESIGN = "design"
    ENGINEERING = "engineering"


# ============================================================================
# ASSOCIATION TABLES (Many-to-Many)
# ============================================================================

# Student enrolls in workshops
workshop_enrollment = db.Table(
    'workshop_enrollment',
    db.Column('student_id', db.Integer, db.ForeignKey('student.id'), primary_key=True),
    db.Column('workshop_id', db.Integer, db.ForeignKey('workshop.id'), primary_key=True),
    db.Column('enrolled_at', db.DateTime, default=datetime.utcnow),
    db.Column('attended', db.Boolean, default=False)
)

# Student earned badges
student_badges = db.Table(
    'student_badges',
    db.Column('student_id', db.Integer, db.ForeignKey('student.id'), primary_key=True),
    db.Column('badge_id', db.Integer, db.ForeignKey('badge.id'), primary_key=True),
    db.Column('earned_at', db.DateTime, default=datetime.utcnow)
)


# ============================================================================
# MAIN MODELS
# ============================================================================

class Student(UserMixin, db.Model):
    """Student user model with gamification tracking"""
    __tablename__ = 'student'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # Profile
    first_name = db.Column(db.String(80))
    last_name = db.Column(db.String(80))
    bio = db.Column(db.Text)
    profile_image = db.Column(db.String(255))
    
    # Gamification
    total_xp = db.Column(db.Integer, default=0)
    level = db.Column(db.Integer, default=1)
    current_xp = db.Column(db.Integer, default=0)  # XP towards next level
    
    # Game-specific data (stored as JSON)
    game_data = db.Column(db.Text, default='{}')  # Stores: inventory, pets, runes, unlocked_worlds, position
    hp = db.Column(db.Integer, default=100)
    max_hp = db.Column(db.Integer, default=100)
    runes_collected = db.Column(db.Integer, default=0)
    
    # Metadata
    role = db.Column(db.Enum(UserRole), default=UserRole.STUDENT)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    projects = db.relationship('Project', backref='student', lazy=True, cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='author', lazy=True, cascade='all, delete-orphan')
    workshops = db.relationship('Workshop', secondary=workshop_enrollment, backref='students', lazy=True)
    badges = db.relationship('Badge', secondary=student_badges, backref='students', lazy=True)
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Check password against hash"""
        return check_password_hash(self.password_hash, password)
    
    def get_level(self):
        """Calculate level based on total XP (every 500 XP = 1 level)"""
        return max(1, self.total_xp // 500 + 1)
    
    def get_current_xp_percent(self):
        """Get percentage of XP toward next level"""
        xp_needed = 500
        return (self.current_xp / xp_needed) * 100
    
    def add_xp(self, amount):
        """Add XP and handle level ups"""
        self.total_xp += amount
        self.current_xp += amount
        
        # Level up every 500 XP
        xp_per_level = 500
        while self.current_xp >= xp_per_level:
            self.current_xp -= xp_per_level
            self.level = self.get_level()
        
        db.session.commit()
    
    def __repr__(self):
        return f'<Student {self.username} - Level {self.level}>'


class Workshop(db.Model):
    """Workshop/class model"""
    __tablename__ = 'workshop'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    learning_objectives = db.Column(db.Text)  # What students will learn (comma-separated or newline-separated)
    
    # Workshop details
    category = db.Column(db.Enum(WorkshopCategory), nullable=False)
    difficulty = db.Column(db.Integer, default=1)  # 1-5 difficulty
    max_students = db.Column(db.Integer, default=30)
    
    # Video & Content
    video_url = db.Column(db.String(500))  # YouTube or other video platform URL
    
    # Session info
    session_date = db.Column(db.DateTime, nullable=False)
    duration_minutes = db.Column(db.Integer, default=60)
    zoom_link = db.Column(db.String(500))
    
    # Live class info (e.g., "Wednesday 7-9pm", "Thursday 6pm")
    live_class_time = db.Column(db.String(200))  # e.g., "Wednesday 7-9pm"
    live_class_bonus_xp = db.Column(db.Integer, default=50)  # Bonus XP for attending live + completing project
    
    # XP Reward
    xp_reward = db.Column(db.Integer, default=100)
    
    # Metadata
    created_by = db.Column(db.Integer, db.ForeignKey('student.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    projects = db.relationship('Project', backref='workshop', lazy=True, cascade='all, delete-orphan')
    
    def get_enrolled_count(self):
        """Get number of enrolled students"""
        return len(self.students)
    
    def is_full(self):
        """Check if workshop is at capacity"""
        return self.get_enrolled_count() >= self.max_students
    
    def __repr__(self):
        return f'<Workshop {self.title}>'


class Project(db.Model):
    """Student project submission"""
    __tablename__ = 'project'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    workshop_id = db.Column(db.Integer, db.ForeignKey('workshop.id'), nullable=True)
    
    # Project content
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(50), default='coding')  # coding, robotics, science, math, design, engineering
    
    # Enhanced project details
    difficulty_level = db.Column(db.String(20), default='beginner')  # beginner, intermediate, advanced
    estimated_time = db.Column(db.Integer)  # Time in minutes
    required_parts = db.Column(db.Text)  # JSON array or comma-separated list
    tags = db.Column(db.Text)  # Comma-separated tags for better search
    
    # Files
    image_url = db.Column(db.String(500))  # Main project image
    video_url = db.Column(db.String(500))  # Optional video demo
    github_url = db.Column(db.String(500))  # Optional code repo
    file_path = db.Column(db.String(500))  # Uploaded file path
    demo_video_url = db.Column(db.String(500))  # Additional demo video
    
    # Engagement (GitHub-style)
    status = db.Column(db.Enum(ProjectStatus), default=ProjectStatus.DRAFT)
    stem_sparks = db.Column(db.Integer, default=0)  # Upvote/like count
    view_count = db.Column(db.Integer, default=0)  # Number of views
    is_featured = db.Column(db.Boolean, default=False)
    is_project_of_week = db.Column(db.Boolean, default=False)
    is_trending = db.Column(db.Boolean, default=False)  # Calculated by algorithm
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    submitted_at = db.Column(db.DateTime)
    
    # Relationships
    comments = db.relationship('Comment', backref='project', lazy=True, cascade='all, delete-orphan')
    likes = db.relationship('ProjectLike', backref='project', lazy=True, cascade='all, delete-orphan')
    
    def get_comment_count(self):
        """Get number of approved comments"""
        return len([c for c in self.comments if c.approved])
    
    def get_like_count(self):
        """Get number of likes"""
        return len(self.likes)
    
    def is_liked_by(self, student_id):
        """Check if project is liked by specific student"""
        return any(like.student_id == student_id for like in self.likes)
    
    def __repr__(self):
        return f'<Project {self.title} by {self.student.username}>'


class Badge(db.Model):
    """Achievement badges"""
    __tablename__ = 'badge'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    description = db.Column(db.Text)
    icon = db.Column(db.String(500))  # URL or emoji
    icon_emoji = db.Column(db.String(10))  # Emoji version
    
    # Unlock requirements
    required_xp = db.Column(db.Integer)
    required_projects = db.Column(db.Integer)
    required_level = db.Column(db.Integer)
    
    # Category
    category = db.Column(db.String(50))  # e.g., "achievement", "path", "leadership"
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Badge {self.name}>'


class Comment(db.Model):
    """Project comments with moderation"""
    __tablename__ = 'comment'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    author_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    
    # Content
    text = db.Column(db.Text, nullable=False)
    
    # Moderation
    approved = db.Column(db.Boolean, default=False)  # Must be approved by staff
    is_positive_only = db.Column(db.Boolean, default=True)  # Check for negativity
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Comment by {self.author.username}>'


class XPTransaction(db.Model):
    """Log all XP changes for transparency"""
    __tablename__ = 'xp_transaction'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    
    # Transaction
    amount = db.Column(db.Integer, nullable=False)
    reason = db.Column(db.String(200))  # e.g., "Project Submission", "Workshop Attendance"
    
    # Reference
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'))
    workshop_id = db.Column(db.Integer, db.ForeignKey('workshop.id'))
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    created_by = db.Column(db.String(80))  # Admin or system
    
    def __repr__(self):
        return f'<XPTransaction {self.student_id} +{self.amount}>'


class Leaderboard(db.Model):
    """Cached leaderboard for fast queries"""
    __tablename__ = 'leaderboard'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), unique=True)
    rank = db.Column(db.Integer)
    total_xp = db.Column(db.Integer)
    total_projects = db.Column(db.Integer)
    total_badges = db.Column(db.Integer)
    
    # Period (weekly, monthly, all-time)
    period = db.Column(db.String(50), default='all-time')
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Rank {self.rank} - {self.student_id}>'


class ChallengeMonth(db.Model):
    """Monthly STEM challenges"""
    __tablename__ = 'challenge_month'
    
    id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.String(50))  # e.g., "November 2025"
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    theme = db.Column(db.String(100))  # e.g., "Build Something That Moves"
    
    # Rewards
    bonus_xp = db.Column(db.Integer, default=250)
    badge_reward = db.Column(db.Integer, db.ForeignKey('badge.id'))
    
    # Dates
    start_date = db.Column(db.DateTime)
    end_date = db.Column(db.DateTime)
    
    def __repr__(self):
        return f'<Challenge {self.month}>'


class Topic(db.Model):
    """Learning topic with multiple lessons (Khan Academy style)"""
    __tablename__ = 'topic'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.Enum(WorkshopCategory), nullable=False)
    difficulty = db.Column(db.Integer, default=1)  # 1-5 difficulty
    thumbnail = db.Column(db.String(500))  # Topic thumbnail image
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    lessons = db.relationship('Lesson', backref='topic', lazy=True, order_by="Lesson.order", cascade='all, delete-orphan')
    
    def get_lesson_count(self):
        """Get total number of lessons"""
        return len(self.lessons)
    
    def get_first_lesson(self):
        """Get first lesson in sequence"""
        return Lesson.query.filter_by(topic_id=self.id, order=1).first()
    
    def __repr__(self):
        return f'<Topic {self.title}>'


class Lesson(db.Model):
    """Individual lesson within a topic"""
    __tablename__ = 'lesson'
    
    id = db.Column(db.Integer, primary_key=True)
    topic_id = db.Column(db.Integer, db.ForeignKey('topic.id'), nullable=False)
    
    # Lesson content
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    video_url = db.Column(db.String(500), nullable=False)  # YouTube or video URL
    order = db.Column(db.Integer, nullable=False)  # Sequence number (1, 2, 3...)
    
    # Learning details
    duration_minutes = db.Column(db.Integer, default=10)
    learning_objectives = db.Column(db.Text)  # What you'll learn
    
    # Interactive Challenge
    challenge_description = db.Column(db.Text)  # Challenge instructions
    challenge_starter_code = db.Column(db.Text)  # Starter code template
    challenge_solution = db.Column(db.Text)  # Example solution (hidden from students)
    challenge_hints = db.Column(db.Text)  # JSON array of hints
    
    # XP reward
    xp_reward = db.Column(db.Integer, default=50)
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def get_next_lesson(self):
        """Get the next lesson in sequence"""
        return Lesson.query.filter_by(topic_id=self.topic_id, order=self.order + 1).first()
    
    def get_previous_lesson(self):
        """Get the previous lesson in sequence"""
        return Lesson.query.filter_by(topic_id=self.topic_id, order=self.order - 1).first()
    
    def __repr__(self):
        return f'<Lesson {self.order}: {self.title}>'


class ProjectLike(db.Model):
    """Project likes (GitHub-style stars)"""
    __tablename__ = 'project_like'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('project.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Unique constraint to prevent duplicate likes
    __table_args__ = (db.UniqueConstraint('project_id', 'student_id', name='unique_project_like'),)
    
    def __repr__(self):
        return f'<ProjectLike {self.student_id} -> {self.project_id}>'


class ChatMessage(db.Model):
    """AI Helper chat messages"""
    __tablename__ = 'chat_message'
    
    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=True)  # Nullable for guest users
    session_id = db.Column(db.String(100))  # Session identifier for tracking conversations
    
    # Message content
    role = db.Column(db.String(20), nullable=False)  # 'user' or 'assistant'
    content = db.Column(db.Text, nullable=False)
    
    # Context
    page_context = db.Column(db.String(100))  # Which page user was on (e.g., 'workshop', 'code_editor')
    
    # Moderation
    is_flagged = db.Column(db.Boolean, default=False)
    flag_reason = db.Column(db.String(200))
    
    # Metadata
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<ChatMessage {self.role}: {self.content[:30]}...>'

