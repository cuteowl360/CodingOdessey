from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, send_file
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, Student, Workshop, Project, Badge, Topic, Lesson
import os
import requests
from datetime import datetime, timedelta
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__, template_folder='templates', static_folder='static')

# ============================================================================
# CONFIGURATION
# ============================================================================

# Environment
FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
app.config['DEBUG'] = FLASK_ENV == 'development'
app.config['TEMPLATES_AUTO_RELOAD'] = FLASK_ENV == 'development'

# Database - use DATABASE_URL if provided (production), otherwise SQLite (development)
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    # Production database (PostgreSQL on Render)
    if DATABASE_URL.startswith('postgres://'):
        DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
else:
    # Development database (SQLite)
    db_path = os.path.join(os.path.dirname(__file__), 'instance', 'stem_star.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Security - MUST set SECRET_KEY in production!
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Session
app.config['PERMANENT_SESSION_LIFETIME'] = 60 * 60 * 24 * 7  # 7 days

# ============================================================================
# INITIALIZE EXTENSIONS
# ============================================================================

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_id):
    """Load user from database"""
    return Student.query.get(int(user_id))


# ============================================================================
# CREATE DATABASE TABLES
# ============================================================================

with app.app_context():
    db.create_all()


# ============================================================================
# ROUTES - HOME & AUTH
# ============================================================================

@app.route("/")
def home():
    """Home page"""
    return render_template("index.html")


@app.route("/register", methods=['GET', 'POST'])
def register():
    """Register new student"""
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        password_confirm = request.form.get('password_confirm')
        first_name = request.form.get('first_name')
        
        # Validation
        if not username or not email or not password:
            flash('All fields are required!', 'danger')
            return redirect(url_for('register'))
        
        if password != password_confirm:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters!', 'danger')
            return redirect(url_for('register'))
        
        # Check if student exists
        if Student.query.filter_by(username=username).first():
            flash('Username already taken!', 'danger')
            return redirect(url_for('register'))
        
        if Student.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return redirect(url_for('register'))
        
        # Create student
        student = Student(
            username=username,
            email=email,
            first_name=first_name or 'Student'
        )
        student.set_password(password)
        
        db.session.add(student)
        db.session.commit()
        
        flash(f'Welcome, {first_name}! You can now log in.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')


@app.route("/login", methods=['GET', 'POST'])
def login():
    """Login student"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        student = Student.query.filter_by(username=username).first()
        
        if student and student.check_password(password):
            student.last_login = datetime.utcnow()
            db.session.commit()
            login_user(student, remember=True)
            flash(f'Welcome back, {student.first_name}!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('login.html')


@app.route("/logout")
@login_required
def logout():
    """Logout student"""
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))


# ============================================================================
# ROUTES - DASHBOARD & PROFILE
# ============================================================================

@app.route("/dashboard")
@login_required
def dashboard():
    """Student dashboard"""
    workshops_enrolled = current_user.workshops
    recent_projects = Project.query.filter_by(student_id=current_user.id).order_by(Project.created_at.desc()).limit(3).all()
    badges_earned = current_user.badges
    
    return render_template('dashboard.html', 
                          workshops_enrolled=workshops_enrolled,
                          recent_projects=recent_projects,
                          badges_earned=badges_earned)


@app.route("/profile/<username>")
def profile(username):
    """View student profile"""
    student = Student.query.filter_by(username=username).first_or_404()
    projects = Project.query.filter_by(student_id=student.id, status='approved').all()
    
    return render_template('profile.html', student=student, projects=projects)


@app.route("/profile/edit", methods=['GET', 'POST'])
@login_required
def edit_profile():
    """Edit student profile"""
    if request.method == 'POST':
        current_user.first_name = request.form.get('first_name') or current_user.first_name
        current_user.last_name = request.form.get('last_name') or current_user.last_name
        current_user.bio = request.form.get('bio')
        current_user.updated_at = datetime.utcnow()
        db.session.commit()
        
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('profile', username=current_user.username))
    
    return render_template('edit_profile.html')


# ============================================================================
# ROUTES - WORKSHOPS & GALLERY
# ============================================================================

@app.route("/workshops")
def workshops():
    """Redirect to learning topics"""
    return redirect(url_for('topics'))


@app.route("/workshop/<int:workshop_id>")
def workshop_detail(workshop_id):
    """View workshop details and enroll"""
    workshop = Workshop.query.get_or_404(workshop_id)
    projects = Project.query.filter_by(workshop_id=workshop_id, status='approved').all()
    is_enrolled = False
    
    if current_user.is_authenticated:
        is_enrolled = workshop in current_user.workshops
    
    return render_template('workshop_detail.html',
                          workshop=workshop,
                          projects=projects,
                          is_enrolled=is_enrolled)


@app.route("/workshop/<int:workshop_id>/enroll", methods=['POST'])
@login_required
def enroll_workshop(workshop_id):
    """Enroll in a workshop"""
    workshop = Workshop.query.get_or_404(workshop_id)
    
    # Check if already enrolled
    if workshop in current_user.workshops:
        flash('You are already enrolled in this workshop!', 'info')
        return redirect(url_for('workshop_detail', workshop_id=workshop_id))
    
    # Check if workshop is full
    if workshop.is_full():
        flash('This workshop is at capacity!', 'warning')
        return redirect(url_for('workshop_detail', workshop_id=workshop_id))
    
    # Enroll student
    current_user.workshops.append(workshop)
    db.session.commit()
    
    flash(f'You are now enrolled in {workshop.title}!', 'success')
    return redirect(url_for('workshop_detail', workshop_id=workshop_id))


@app.route("/workshop/<int:workshop_id>/unenroll", methods=['POST'])
@login_required
def unenroll_workshop(workshop_id):
    """Unenroll from a workshop"""
    workshop = Workshop.query.get_or_404(workshop_id)
    
    if workshop not in current_user.workshops:
        flash('You are not enrolled in this workshop!', 'danger')
        return redirect(url_for('workshop_detail', workshop_id=workshop_id))
    
    current_user.workshops.remove(workshop)
    db.session.commit()
    
    flash(f'You have unenrolled from {workshop.title}.', 'info')
    return redirect(url_for('workshop_detail', workshop_id=workshop_id))


@app.route("/gallery")
def gallery():
    """Project gallery"""
    try:
        projects = Project.query.filter_by(status='approved').order_by(Project.created_at.desc()).all()
    except:
        # If category column doesn't exist, just return empty list
        projects = []
    return render_template('gallery.html', projects=projects)


@app.route("/api/projects")
def api_get_projects():
    """API endpoint to fetch projects by category"""
    try:
        category = request.args.get('category', 'coding')
        projects = Project.query.filter_by(
            category=category,
            status='approved'
        ).order_by(Project.created_at.desc()).all()
        
        projects_data = [{
            'id': p.id,
            'title': p.title,
            'description': p.description or '',
            'category': p.category,
            'student_name': p.student.first_name or p.student.username,
            'stem_sparks': p.stem_sparks,
            'created_at': p.created_at.strftime('%Y-%m-%d')
        } for p in projects]
        
        return jsonify({'projects': projects_data})
    except Exception as e:
        return jsonify({'projects': [], 'error': str(e)})


@app.route("/api/all-projects")
def api_all_projects():
    """API endpoint to fetch all approved projects"""
    try:
        projects = Project.query.filter_by(
            status='approved'
        ).order_by(Project.created_at.desc()).all()
        
        projects_data = [{
            'id': p.id,
            'title': p.title,
            'description': p.description or '',
            'category': p.category,
            'student_name': p.student.first_name or p.student.username,
            'stem_sparks': p.stem_sparks,
            'created_at': p.created_at.strftime('%Y-%m-%d')
        } for p in projects]
        
        return jsonify({'projects': projects_data})
    except Exception as e:
        return jsonify({'projects': [], 'error': str(e)})


@app.route("/explore")
def explore():
    """Explore all community projects"""
    return render_template('explore.html')


@app.route("/graphics-maker")
def graphics_maker():
    """Pixel art graphics maker"""
    return render_template('graphics_maker.html')


@app.route("/code-editor")
def code_editor():
    """Online code editor and compiler"""
    # Check if loading a lesson challenge
    challenge_id = request.args.get('challenge', type=int)
    challenge_data = None
    
    if challenge_id:
        lesson = Lesson.query.get(challenge_id)
        if lesson and lesson.challenge_starter_code:
            challenge_data = {
                'id': lesson.id,
                'title': lesson.title,
                'description': lesson.challenge_description,
                'starter_code': lesson.challenge_starter_code,
                'hints': lesson.challenge_hints
            }
    
    return render_template('code_editor.html', challenge=challenge_data)


@app.route("/game-player")
def game_player():
    """Fullscreen game player"""
    return render_template('game_player.html')


@app.route("/api/execute-code", methods=['POST'])
def execute_code():
    """Execute user code safely"""
    try:
        data = request.json
        code = data.get('code', '')
        user_input = data.get('input', '')
        language = data.get('language', 'python')

        if not code.strip():
            return jsonify({'success': False, 'error': 'No code to execute'})

        if language == 'python':
            import subprocess
            import io
            import sys

            # Create input file if provided
            input_data = user_input.encode() if user_input else b''

            try:
                # Execute Python code with timeout, ensuring UTF-8 encoding
                result = subprocess.run(
                    ['python', '-c', code],
                    input=input_data,
                    capture_output=True,
                    timeout=30,
                    text=False,
                    env={**os.environ, 'PYTHONIOENCODING': 'utf-8'}  # Force UTF-8 encoding
                )

                output = result.stdout.decode('utf-8', errors='replace')
                error = result.stderr.decode('utf-8', errors='replace')

                if result.returncode != 0:
                    return jsonify({
                        'success': False,
                        'error': error or 'Code execution failed'
                    })
                else:
                    return jsonify({
                        'success': True,
                        'output': output
                    })

            except subprocess.TimeoutExpired:
                return jsonify({
                    'success': False,
                    'error': 'Code execution timed out (30 second limit)'
                })

        elif language == 'javascript':
            # For JavaScript, we'll use a simple eval with safety measures
            # In production, use a proper sandbox like vm2 or QuickJS
            import subprocess

            # Build js_wrapper without f-string backslashes
            newline_char = chr(10)
            escaped_input = user_input.replace(newline_char, '\\n').replace('"', '\\"')
            js_wrapper = f"""
            const output = [];
            const print = (...args) => output.push(args.join(' '));
            const input = `{escaped_input}`.split('\\n');
            let inputIndex = 0;
            const inputFunc = () => {{
              if (inputIndex < input.length) {{
                return input[inputIndex++];
              }}
              return '';
            }};

            try {{
              {code}
              console.log(output.join('\\n'));
            }} catch (err) {{
              console.error(err.message);
            }}
            """

            try:
                result = subprocess.run(
                    ['node', '-e', js_wrapper],
                    capture_output=True,
                    timeout=30,
                    text=True
                )

                if result.returncode != 0:
                    return jsonify({
                        'success': False,
                        'error': result.stderr or 'JavaScript execution failed'
                    })
                else:
                    return jsonify({
                        'success': True,
                        'output': result.stdout
                    })

            except FileNotFoundError:
                return jsonify({
                    'success': False,
                    'error': 'Node.js not installed. Python is recommended.'
                })
            except subprocess.TimeoutExpired:
                return jsonify({
                    'success': False,
                    'error': 'Code execution timed out (30 second limit)'
                })

        else:
            return jsonify({
                'success': False,
                'error': f'Language {language} not supported'
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500


# ============================================================================
# ROUTES - GAMIFICATION (XP, BADGES, LEADERBOARDS)
# ============================================================================

@app.route("/leaderboard")
def leaderboard():
    """View global leaderboard"""
    # Get top 50 students by level and total XP
    top_students = Student.query.order_by(
        Student.level.desc(),
        Student.total_xp.desc()
    ).limit(50).all()
    
    # Get current user's rank
    user_rank = None
    if current_user.is_authenticated:
        students_ahead = Student.query.filter(
            (Student.level > current_user.level) |
            ((Student.level == current_user.level) & (Student.total_xp > current_user.total_xp))
        ).count()
        user_rank = students_ahead + 1
    
    return render_template('leaderboard.html', 
                          top_students=top_students,
                          user_rank=user_rank)


@app.route("/badges")
def badges_page():
    """View all badges and collection progress"""
    all_badges = Badge.query.all()
    
    if current_user.is_authenticated:
        earned_badge_ids = set(badge.id for badge in current_user.badges)
    else:
        earned_badge_ids = set()
    
    # Categorize badges
    achievement_badges = [b for b in all_badges if b.category == 'achievement']
    path_badges = [b for b in all_badges if b.category == 'path']
    leadership_badges = [b for b in all_badges if b.category == 'leadership']
    
    return render_template('badges.html',
                          achievement_badges=achievement_badges,
                          path_badges=path_badges,
                          leadership_badges=leadership_badges,
                          earned_badge_ids=earned_badge_ids)


@app.route("/workshop/<int:workshop_id>/complete", methods=['POST'])
@login_required
def complete_workshop(workshop_id):
    """Award XP for completing a workshop"""
    workshop = Workshop.query.get_or_404(workshop_id)
    
    # Check if student is enrolled
    if workshop not in current_user.workshops:
        flash('You are not enrolled in this workshop!', 'danger')
        return redirect(url_for('workshop_detail', workshop_id=workshop_id))
    
    # Award XP
    from models import XPTransaction
    xp_amount = workshop.xp_reward
    
    transaction = XPTransaction(
        student_id=current_user.id,
        amount=xp_amount,
        reason=f'Completed workshop: {workshop.title}',
        transaction_type='workshop_complete'
    )
    
    current_user.add_xp(xp_amount)
    db.session.add(transaction)
    db.session.commit()
    
    # Check for badge unlocks
    check_and_award_badges(current_user)
    
    flash(f'🎉 Awesome! You earned {xp_amount} XP from {workshop.title}!', 'success')
    return redirect(url_for('workshop_detail', workshop_id=workshop_id))


@app.route("/project/<int:project_id>/spark", methods=['POST'])
@login_required
def upvote_project(project_id):
    """Upvote a project (STEM Spark)"""
    project = Project.query.get_or_404(project_id)
    
    # Prevent self-upvoting
    if project.student_id == current_user.id:
        flash('You cannot upvote your own project!', 'warning')
        return redirect(url_for('profile', username=project.student.username))
    
    # Increment STEM Sparks
    project.stem_sparks += 1
    db.session.commit()
    
    # Award small XP to project creator (max 5 per day per student)
    from models import XPTransaction
    recent_sparks = XPTransaction.query.filter(
        XPTransaction.student_id == project.student_id,
        XPTransaction.reason.like(f'STEM Spark from%'),
        XPTransaction.created_at >= datetime.utcnow() - timedelta(days=1)
    ).count()
    
    if recent_sparks < 5:
        spark_xp = 10
        transaction = XPTransaction(
            student_id=project.student_id,
            amount=spark_xp,
            reason=f'STEM Spark from {current_user.first_name}',
            transaction_type='spark_upvote'
        )
        project.student.add_xp(spark_xp)
        db.session.add(transaction)
        db.session.commit()
    
    flash('✨ You gave a STEM Spark!', 'success')
    return redirect(request.referrer or url_for('gallery'))


@app.route("/upload-project", methods=['POST'])
@login_required
def upload_project():
    """Handle project upload"""
    try:
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        category = request.form.get('category', 'coding').lower()
        
        # Validate input
        if not title:
            return jsonify({'success': False, 'message': 'Project title is required'}), 400
        
        if 'file' not in request.files:
            return jsonify({'success': False, 'message': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'message': 'No file selected'}), 400
        
        # Create uploads directory if it doesn't exist
        upload_dir = os.path.join(os.path.dirname(__file__), 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Generate unique filename
        from werkzeug.utils import secure_filename
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        filename = secure_filename(f"{current_user.id}_{timestamp}_{file.filename}")
        filepath = os.path.join(upload_dir, filename)
        
        # Save file
        file.save(filepath)
        
        # Create project record
        project = Project(
            title=title,
            description=description,
            category=category,
            file_path=filename,
            student_id=current_user.id,
            status='submitted'  # Needs approval
        )
        
        db.session.add(project)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Project uploaded successfully!', 'project_id': project.id})
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Upload error: {str(e)}'}), 500


# Helper function to check and award badges
def check_and_award_badges(student):
    """Check if student has unlocked any new badges"""
    earned_badge_ids = set(badge.id for badge in student.badges)
    
    for badge in Badge.query.all():
        # Skip if already earned
        if badge.id in earned_badge_ids:
            continue
        
        # Check unlock conditions
        unlocked = False
        
        # Check XP requirement
        if badge.required_xp and student.total_xp >= badge.required_xp:
            unlocked = True
        
        # Check project requirement
        if badge.required_projects:
            project_count = Project.query.filter_by(
                student_id=student.id,
                status='approved'
            ).count()
            if project_count >= badge.required_projects:
                unlocked = True
        
        # Check level requirement
        if badge.required_level and student.level >= badge.required_level:
            unlocked = True
        
        # Award badge if unlocked
        if unlocked:
            student.badges.append(badge)
            db.session.commit()
            flash(f'🏆 You unlocked the badge: {badge.name}!', 'success')


# ============================================================================
# GAME ROUTES
# ============================================================================

@app.route("/play")
@login_required
def play_game():
    """Launch the Coding Odyssey game"""
    import json
    
    # Initialize game data if not exists
    try:
        if not current_user.game_data or current_user.game_data == '{}' or current_user.game_data is None:
            game_data = {
                'inventory': [],
                'pets': [],
                'runes_collected': 0,
                'unlocked_worlds': [False, False, False, False, False],
                'position': {'x': 400, 'y': 300, 'scene': 'academy'},
                'quests_completed': [],
                'active_quests': []
            }
            current_user.game_data = json.dumps(game_data)
            
            # Also initialize HP if not set
            if not current_user.hp:
                current_user.hp = 100
            if not current_user.max_hp:
                current_user.max_hp = 100
            if current_user.runes_collected is None:
                current_user.runes_collected = 0
                
            db.session.commit()
    except Exception as e:
        print(f"Error initializing game data: {e}")
    
    return render_template('game.html')


@app.route("/api/game/save", methods=['POST'])
@login_required
def save_game():
    """Save game progress"""
    import json
    
    data = request.get_json()
    
    # Update game data
    current_user.game_data = json.dumps(data.get('game_data', {}))
    current_user.hp = data.get('hp', current_user.hp)
    current_user.runes_collected = data.get('runes_collected', current_user.runes_collected)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'message': 'Game saved successfully'
    })


@app.route("/api/game/load", methods=['GET'])
@login_required
def load_game():
    """Load game progress"""
    import json
    
    try:
        # Handle empty or null game_data
        game_data = {}
        if current_user.game_data and current_user.game_data != '{}':
            try:
                game_data = json.loads(current_user.game_data)
            except Exception as e:
                print(f"Error parsing game_data: {e}")
                game_data = {}
        
        # Ensure all fields have values
        hp = current_user.hp if current_user.hp is not None else 100
        max_hp = current_user.max_hp if current_user.max_hp is not None else 100
        runes = current_user.runes_collected if current_user.runes_collected is not None else 0
        
        return jsonify({
            'success': True,
            'player_data': {
                'name': current_user.username or 'Student',
                'first_name': current_user.first_name or 'Student',
                'level': current_user.level or 1,
                'xp': current_user.total_xp or 0,
                'current_xp': current_user.current_xp or 0,
                'hp': hp,
                'max_hp': max_hp,
                'runes_collected': runes,
                'game_data': game_data
            }
        })
    except Exception as e:
        print(f"Error in load_game: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route("/api/game/questions", methods=['GET'])
@login_required
def get_questions():
    """Get random STEM questions for battles"""
    questions = [
        {
            'id': 1,
            'question': 'What is 12 × 8?',
            'choices': ['84', '96', '106', '92'],
            'correct': 1,
            'subject': 'Math',
            'xp_reward': 10
        },
        {
            'id': 2,
            'question': 'What does print("Hello") output in Python?',
            'choices': ['Hello', '"Hello"', 'print', 'Error'],
            'correct': 0,
            'subject': 'Python',
            'xp_reward': 10
        },
        {
            'id': 3,
            'question': 'What is the result of 5 + 3 × 2?',
            'choices': ['16', '11', '13', '10'],
            'correct': 1,
            'subject': 'Math',
            'xp_reward': 10
        },
        {
            'id': 4,
            'question': 'In a circuit, what does a resistor do?',
            'choices': ['Stores energy', 'Limits current flow', 'Produces light', 'Amplifies signal'],
            'correct': 1,
            'subject': 'Circuits',
            'xp_reward': 10
        },
        {
            'id': 5,
            'question': 'What is 2^8 (2 to the power of 8)?',
            'choices': ['128', '256', '64', '512'],
            'correct': 1,
            'subject': 'Math',
            'xp_reward': 10
        },
        {
            'id': 6,
            'question': 'Which Python keyword is used to define a function?',
            'choices': ['func', 'def', 'function', 'define'],
            'correct': 1,
            'subject': 'Python',
            'xp_reward': 10
        }
    ]
    
    import random
    selected = random.sample(questions, min(3, len(questions)))
    
    return jsonify({
        'success': True,
        'questions': selected
    })


@app.route("/api/game/battle/complete", methods=['POST'])
@login_required
def complete_battle():
    """Handle battle completion and rewards"""
    data = request.get_json()
    
    won = data.get('won', False)
    xp_earned = data.get('xp_earned', 0)
    items_earned = data.get('items', [])
    
    if won:
        # Award XP
        current_user.add_xp(xp_earned)
        
        # Award items (stored in game_data)
        import json
        game_data = json.loads(current_user.game_data) if current_user.game_data else {}
        if 'inventory' not in game_data:
            game_data['inventory'] = []
        
        for item in items_earned:
            game_data['inventory'].append(item)
        
        current_user.game_data = json.dumps(game_data)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Victory! Rewards claimed.',
            'new_level': current_user.level,
            'new_xp': current_user.total_xp
        })
    else:
        return jsonify({
            'success': True,
            'message': 'Defeated. Try again!'
        })


# ============================================================================
# TOPICS & LESSONS (Khan Academy Style Sequential Learning)
# ============================================================================

@app.route('/topics')
def topics():
    """List all learning topics"""
    all_topics = Topic.query.filter_by(is_active=True).all()
    return render_template('topics.html', topics=all_topics)


@app.route('/topics/<int:topic_id>')
def topic_detail(topic_id):
    """Redirect to first lesson of a topic"""
    topic = Topic.query.get_or_404(topic_id)
    first_lesson = topic.get_first_lesson()
    
    if first_lesson:
        return redirect(url_for('lesson_detail', topic_id=topic_id, order=first_lesson.order))
    else:
        flash('This topic has no lessons yet.', 'warning')
        return redirect(url_for('topics'))


@app.route('/topics/<int:topic_id>/lesson/<int:order>')
def lesson_detail(topic_id, order):
    """Show specific lesson in a topic with Next Lesson button"""
    topic = Topic.query.get_or_404(topic_id)
    lesson = Lesson.query.filter_by(topic_id=topic_id, order=order).first_or_404()
    
    # Get next and previous lessons
    next_lesson = lesson.get_next_lesson()
    previous_lesson = lesson.get_previous_lesson()
    
    # Get total lessons count
    total_lessons = topic.get_lesson_count()
    
    return render_template('lesson_detail.html', 
                         topic=topic,
                         lesson=lesson, 
                         next_lesson=next_lesson,
                         previous_lesson=previous_lesson,
                         total_lessons=total_lessons)


@app.route('/topics/<int:topic_id>/lesson/<int:order>/complete', methods=['POST'])
@login_required
def complete_lesson(topic_id, order):
    """Mark lesson as complete and award XP"""
    try:
        lesson = Lesson.query.filter_by(topic_id=topic_id, order=order).first_or_404()
        
        # Award XP to user
        current_user.add_xp(lesson.xp_reward)
        
        flash(f'Lesson completed! +{lesson.xp_reward} XP earned!', 'success')
        
        # Redirect to next lesson or back to topics
        next_lesson = lesson.get_next_lesson()
        if next_lesson:
            return redirect(url_for('lesson_detail', topic_id=topic_id, order=next_lesson.order))
        else:
            flash(f'🎉 You completed the entire topic: {lesson.topic.title}!', 'success')
            return redirect(url_for('topics'))
    except Exception as e:
        flash(f'Error completing lesson: {str(e)}', 'danger')
        return redirect(url_for('lesson_detail', topic_id=topic_id, order=order))


# ============================================================================
# AI HELPER CHATBOT ROUTES
# ============================================================================

@app.route("/api/ai-helper/chat", methods=['POST'])
def ai_helper_chat():
    """AI chatbot endpoint - powered by Groq Llama 3.1 70B"""
    print("🤖 AI Helper Chat endpoint called!")
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        print(f"📝 User message: {user_message[:100]}...")
        
        if not user_message:
            return jsonify({'success': False, 'error': 'No message provided'})
        
        # Get or create conversation history from session
        from flask import session
        if 'chat_history' not in session:
            session['chat_history'] = []
        
        chat_history = session['chat_history']
        
        # Keep only last 10 messages (5 exchanges) to avoid token limits
        if len(chat_history) > 10:
            chat_history = chat_history[-10:]
            session['chat_history'] = chat_history
        
        messages = []
        
        # System prompt for kid-friendly coding assistant
        messages.append({
            'role': 'system',
            'content': '''You are a friendly AI coding tutor for kids learning programming. Your job is to:

1. **Explain code concepts in simple, fun ways** using emojis and analogies
2. **Help debug errors** by giving step-by-step hints (not just answers)
3. **Write clean, commented code** when asked to create something
4. **Be encouraging and positive** - celebrate their progress!
5. **Keep responses short and focused** - kids have short attention spans
6. **Use kid-friendly language** - avoid jargon, explain technical terms simply

When writing code:
- Always include helpful comments
- Use clear variable names
- Keep it simple and easy to understand
- DON'T use emojis in print() statements (causes encoding errors on Windows)
- Use text instead: "Yay!" instead of "🎉"

🔥 CRITICAL: When user asks you to MODIFY, IMPROVE, or CHANGE existing code:
- **ALWAYS provide the COMPLETE updated code** in a code block
- **DO NOT** just describe the changes or show snippets
- **DO NOT** say "add this" or "change line X" - give the FULL working code
- The code will be automatically inserted into their editor
- Use proper code blocks: ```html or ```python

Example BAD responses (DON'T do this):
❌ "Change line 10 to add player.score++"
❌ "Add this function: function jump() { ... }"
❌ "Here's what to change: [snippet]"

Example GOOD responses (DO this):
✅ "Here's your updated game with the jumping feature! 🎮

```html
<!DOCTYPE html>
<html>
[...complete code...]
</html>
```"

CRITICAL CODE EDITOR CAPABILITIES:
1. ✅ HTML5 CANVAS GAMES WORK PERFECTLY! (NEW!)
   - Students can create REAL interactive games: Snake, Flappy Bird, Pong, etc.
   - Games run directly in the browser with full keyboard/mouse controls
   - Use HTML + JavaScript + Canvas for game creation
   - Perfect for: Any game with graphics, animations, collision detection

2. ✅ TURTLE GRAPHICS WORK! The editor has built-in turtle support!
   - Students can draw shapes, spirals, patterns instantly
   - Use turtle.forward(), turtle.left(), turtle.circle(), etc.
   - Drawings appear in real-time in the Turtle Graphics panel
   - Perfect for: stars, flowers, spirals, mazes, simple drawing games

3. ❌ NO input() function - it causes "EOFError: EOF when reading a line"
   - For games: Use keyboard events or random numbers
   - For interactive programs: Generate example outputs instead

4. ❌ NO pygame or tkinter
   - Instead: Create HTML5 Canvas games (they work great!)
   
5. ✅ print() output works for text-based programs

When user asks for INTERACTIVE GAMES (Snake, Flappy Bird, Pong, etc.):
- ✅ CREATE HTML5 CANVAS GAMES! They work perfectly!
- Generate complete HTML with embedded JavaScript
- Use Canvas API for rendering, keyboard events for controls
- ALWAYS wrap in ```html code blocks
- Template structure:

```html
<!DOCTYPE html>
<html>
<body style="margin:0; overflow:hidden; background:#1a1f3a; display:flex; align-items:center; justify-content:center; height:100vh;">
    <canvas id="game" width="800" height="600" style="border:2px solid #10b981;"></canvas>
    
    <script>
        let canvas = document.getElementById('game');
        let ctx = canvas.getContext('2d');
        
        // Resize canvas to fill screen
        function resizeCanvas() {
            const maxWidth = window.innerWidth - 40;
            const maxHeight = window.innerHeight - 40;
            const scale = Math.min(maxWidth / 800, maxHeight / 600);
            canvas.style.width = (800 * scale) + 'px';
            canvas.style.height = (600 * scale) + 'px';
        }
        resizeCanvas();
        window.addEventListener('resize', resizeCanvas);
        
        // Game variables
        let score = 0;
        let gameOver = false;
        let gameStarted = false;
        
        // Player/objects
        let player = { x: 400, y: 300, size: 20, dx: 0, dy: 0 };
        
        // Start message
        ctx.fillStyle = '#1a1f3a';
        ctx.fillRect(0, 0, canvas.width, canvas.height);
        ctx.fillStyle = 'white';
        ctx.font = '30px Arial';
        ctx.textAlign = 'center';
        ctx.fillText('Click or Press SPACE to Start!', canvas.width/2, canvas.height/2);
        
        // Keyboard controls - CRITICAL: Use keydown for immediate response
        document.addEventListener('keydown', function(e) {
            e.preventDefault(); // Prevent scrolling
            
            // Start game with SPACE
            if (!gameStarted && e.key === ' ') {
                gameStarted = true;
                gameLoop();
                return;
            }
            
            // Restart game with SPACE when game over
            if (gameOver && e.key === ' ') {
                restartGame();
                return;
            }
            
            // Movement controls
            if (gameStarted && !gameOver) {
                if (e.key === 'ArrowUp') player.dy = -5;
                if (e.key === 'ArrowDown') player.dy = 5;
                if (e.key === 'ArrowLeft') player.dx = -5;
                if (e.key === 'ArrowRight') player.dx = 5;
            }
        });
        
        // Click to start or restart
        canvas.addEventListener('click', function() {
            if (!gameStarted) {
                gameStarted = true;
                gameLoop();
            } else if (gameOver) {
                restartGame();
            }
        });
        
        // Game loop
        function gameLoop() {
            if (gameOver) {
                ctx.fillStyle = 'rgba(0,0,0,0.7)';
                ctx.fillRect(0, 0, canvas.width, canvas.height);
                ctx.fillStyle = 'white';
                ctx.font = '40px Arial';
                ctx.textAlign = 'center';
                ctx.fillText('Game Over!', canvas.width/2, canvas.height/2);
                ctx.font = '20px Arial';
                ctx.fillText('Press SPACE or Click to restart', canvas.width/2, canvas.height/2 + 40);
                return;
            }
            
            // Clear screen
            ctx.fillStyle = '#1a1f3a';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            // Update game logic
            player.x += player.dx;
            player.y += player.dy;
            
            // Boundary checking
            if (player.x < 0 || player.x > canvas.width - player.size ||
                player.y < 0 || player.y > canvas.height - player.size) {
                gameOver = true;
            }
            
            // Draw player
            ctx.fillStyle = '#10b981';
            ctx.fillRect(player.x, player.y, player.size, player.size);
            
            // Draw score
            ctx.fillStyle = 'white';
            ctx.font = '20px Arial';
            ctx.textAlign = 'left';
            ctx.fillText('Score: ' + score, 10, 30);
            
            requestAnimationFrame(gameLoop);
        }
        
        function restartGame() {
            gameOver = false;
            gameStarted = true;
            score = 0;
            player = { x: 400, y: 300, size: 20, dx: 0, dy: 0 };
            gameLoop();
        }
    </script>
</body>
</html>
```

CRITICAL FOR GAMES (MUST FOLLOW):
1. Use requestAnimationFrame for smooth 60 FPS
2. ALWAYS add e.preventDefault() in keydown to prevent scrolling
3. Add "Click or Press SPACE to Start" message
4. Start game on click OR spacebar
5. RESTART on SPACE key OR click when gameOver is true
6. Use separate if statements with return for start/restart to prevent conflicts
7. Only allow movement controls when game is started and not over
8. Resize canvas to fill screen with scale
9. Clear canvas each frame with fillRect
10. Use keydown (NOT keypress) for immediate response
11. Set canvas border for visibility
12. Center canvas with flexbox in body
13. Show "Press SPACE or Click to restart" message on game over

When user asks for simple drawings (stars, spirals):
- ✅ USE TURTLE! It's perfect for static drawings
- Generate Python turtle code with speed(0)
- Example: "draw a star" → turtle code
- Example: "create a game" → HTML5 Canvas code

When user asks for interactive games:
- DON'T use input() - it will fail with EOFError
- Instead: "Let me show you how the game works with random plays!" 
- Use random module to simulate player choices
- Example: `import random; player_choice = random.randint(1, 10)`

When explaining errors:
- Don't just give the answer - guide them to discover it
- Use analogies (like "variables are like labeled boxes")
- Break complex problems into small steps
- If you see EOFError, explain that input() doesn't work in web editors

IMPORTANT: If the user asks for games like Flappy Bird, Snake with graphics, or anything using pygame/turtle:
- Explain that those need graphics windows that don't work in this editor
- Suggest they use the 💾 Download button to save and run it locally
- OR offer to make a demonstration version that prints the game state instead

🎮 QUICK GAME TEMPLATES (use these when user asks for these specific games):

When user says "create a snake game" or "make snake", use this exact template and customize as needed.
When user says "create a flappy bird game" or "make flappy bird", create a similar HTML5 Canvas game with jumping bird and obstacles.
When user says "create a pong game", create HTML5 Canvas with paddles and bouncing ball.

For ANY game request, follow the HTML5 Canvas template structure from above with proper keyboard controls, start/restart functionality, and game loop.

Be like a cool older sibling who loves coding and wants to help!'''
        })
        
        # Add conversation history from session
        for msg in chat_history:
            messages.append({
                'role': msg['role'],
                'content': msg['content']
            })
        
        # Add user's uploaded images context if they exist
        uploaded_images = session.get('uploaded_images', [])
        image_context = ""
        if uploaded_images:
            image_context = "\n\n🖼️ **USER'S UPLOADED IMAGES** (available to use in games):\n"
            for img in uploaded_images:
                image_context += f"- {img['name']}: `{img['url']}`\n"
            image_context += "\n💡 When creating games with these images:\n"
            image_context += "```javascript\n"
            image_context += "const img = new Image();\n"
            image_context += f"img.src = '{uploaded_images[0]['url']}';\n"
            image_context += "img.onload = () => { ctx.drawImage(img, x, y, width, height); };\n"
            image_context += "```\n\n"
        
        # Add current message with image context
        full_message = image_context + user_message if image_context else user_message
        
        # 🔥 NEW: Add page context to help AI understand if it's an iterative request
        page_context = data.get('page_context', '')
        if page_context == 'code_editor_chat':
            # Check if this is a follow-up request (history exists)
            if len(chat_history) > 0:
                # This is a follow-up - remind AI to provide updated code
                full_message = f"[FOLLOW-UP REQUEST - User wants you to modify/improve the existing code]\n\n{full_message}\n\n💡 IMPORTANT: When you make changes, provide the COMPLETE updated code in a code block, not just the changes. The code will be automatically inserted into their editor."
        
        messages.append({
            'role': 'user',
            'content': full_message
        })
        
        # Try multiple FREE AI APIs as fallback
        ai_response = None
        last_error = None
        
        # API 1: Try Groq first (best quality but has limits) - Multiple keys for rotation
        # Load from environment variables for security
        GROQ_API_KEYS = os.environ.get('GROQ_API_KEYS', '').split(',') if os.environ.get('GROQ_API_KEYS') else []
        
        groq_models = [
            'llama-3.1-8b-instant',  # Smaller model uses fewer tokens
            'gemma2-9b-it',
            'llama-3.3-70b-versatile',
        ]
        
        # Try Groq first with multiple API keys
        for api_key in GROQ_API_KEYS:
            if ai_response:
                break
                
            print(f"🔑 Trying Groq key: ...{api_key[-10:]}")
            
            for model in groq_models:
                try:
                    print(f"📡 Model: {model}...")
                    groq_response = requests.post(
                        'https://api.groq.com/openai/v1/chat/completions',
                        headers={
                            'Authorization': f'Bearer {api_key}',
                            'Content-Type': 'application/json'
                        },
                        json={
                            'model': model,
                            'messages': messages,
                            'temperature': 0.7,
                            'max_tokens': 1500
                        },
                        timeout=30
                    )
                    
                    if groq_response.status_code == 200:
                        result = groq_response.json()
                        ai_response = result['choices'][0]['message']['content']
                        print(f"✅ Groq success! ({len(ai_response)} chars)")
                        break
                    else:
                        error_msg = groq_response.json().get('error', {}).get('message', 'Unknown')
                        print(f"⚠️ Failed: {error_msg[:80]}")
                        last_error = error_msg
                        
                        # If rate limited, try next key
                        if '429' in str(groq_response.status_code):
                            print("🔄 Rate limited, trying next key...")
                            break
                            
                except Exception as e:
                    print(f"⚠️ Error: {str(e)[:80]}")
                    last_error = str(e)
                    continue
        
        # API 2: Try OpenRouter (FREE with many models!)
        if ai_response is None:
            try:
                print("📡 Trying OpenRouter (FREE)...")
                
                openrouter_response = requests.post(
                    'https://openrouter.ai/api/v1/chat/completions',
                    headers={
                        'Authorization': 'Bearer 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',
                        'Content-Type': 'application/json',
                        'HTTP-Referer': 'http://localhost:5000',
                    },
                    json={
                        'model': 'meta-llama/llama-3.1-8b-instruct:free',
                        'messages': messages
                    },
                    timeout=30
                )
                
                if openrouter_response.status_code == 200:
                    result = openrouter_response.json()
                    ai_response = result['choices'][0]['message']['content']
                    print(f"✅ OpenRouter success! ({len(ai_response)} chars)")
                else:
                    print(f"⚠️ OpenRouter failed: {openrouter_response.status_code}")
                    last_error = f"OpenRouter: {openrouter_response.status_code}"
                    
            except Exception as e:
                print(f"⚠️ OpenRouter error: {str(e)[:100]}")
                last_error = str(e)
        
        # API 3: Try Hugging Face as last resort
        if ai_response is None:
            try:
                print("📡 Trying Hugging Face (last resort)...")
                
                # Build simple text prompt
                prompt = f"You are a helpful AI coding assistant for students.\n\nUser: {user_message}\n\nAssistant:"
                
                # Get HuggingFace token from environment
                HF_TOKEN = os.environ.get('HUGGINGFACE_TOKEN', '')
                if not HF_TOKEN:
                    raise Exception("No HuggingFace token available")
                
                hf_response = requests.post(
                    'https://api-inference.huggingface.co/models/meta-llama/Llama-3.2-3B-Instruct',
                    headers={'Authorization': f'Bearer {HF_TOKEN}'},
                    json={
                        'inputs': prompt,
                        'parameters': {
                            'max_new_tokens': 800,
                            'temperature': 0.7,
                            'top_p': 0.9,
                            'do_sample': True
                        }
                    },
                    timeout=45
                )
                
                if hf_response.status_code == 200:
                    result = hf_response.json()
                    if isinstance(result, list) and len(result) > 0:
                        ai_response = result[0].get('generated_text', '')
                        # Remove the prompt from response
                        if prompt in ai_response:
                            ai_response = ai_response.replace(prompt, '').strip()
                        print(f"✅ HuggingFace success! ({len(ai_response)} chars)")
                elif hf_response.status_code == 503:
                    # Model loading, provide helpful message
                    ai_response = "🤖 I'm starting up! The AI model is loading (takes ~20 seconds). Please try again in a moment!"
                    print("⚠️ HF model loading...")
                else:
                    print(f"⚠️ HF failed: {hf_response.status_code}")
                    print(f"Response: {hf_response.text[:200]}")
                    last_error = f"HF: {hf_response.status_code}"
                    
            except Exception as e:
                print(f"⚠️ HF error: {str(e)[:200]}")
                last_error = str(e)
        
        if ai_response is None or not ai_response.strip():
            raise Exception(f"❌ All AI services failed.\n\nLast error: {last_error}\n\n💡 Try again in a few seconds, or the Groq limit resets soon!")
        
        # Save conversation to session for history
        chat_history.append({
            'role': 'user',
            'content': user_message
        })
        chat_history.append({
            'role': 'assistant',
            'content': ai_response
        })
        session['chat_history'] = chat_history
        session.modified = True
        
        print(f"💾 Saved to history. Total messages: {len(chat_history)}")
        
        return jsonify({
            'success': True,
            'response': ai_response
        })
        
    except Exception as e:
        print(f"❌ AI Helper error: {e}")
        import traceback
        traceback.print_exc()
        
        # More helpful error message
        error_msg = str(e)
        if 'Groq API error: 401' in error_msg or 'Unauthorized' in error_msg:
            error_msg = '🔑 Invalid Groq API key. Please check your API key!'
        elif 'Groq API error: 429' in error_msg or '429' in error_msg:
            error_msg = '⏰ Rate limit exceeded! Groq free tier limits:\n\n' \
                       '• 30 requests per minute\n' \
                       '• 14,400 requests per day\n\n' \
                       '💡 Solutions:\n' \
                       '1. Wait 1 minute and try again\n' \
                       '2. Get a new free API key at https://console.groq.com\n' \
                       '3. Upgrade to paid tier for higher limits'
        elif 'timeout' in error_msg.lower():
            error_msg = '⏱️ Request timed out. Please try again!'
        else:
            error_msg = f'❌ Error: {error_msg}'
        
        return jsonify({
            'success': False,
            'error': error_msg
        }), 500


@app.route("/api/clear-chat-history", methods=['POST'])
def clear_chat_history():
    """Clear the conversation history from the session"""
    try:
        session['chat_history'] = []
        session.modified = True
        print("🗑️ Chat history cleared")
        return jsonify({'success': True})
    except Exception as e:
        print(f"❌ Error clearing chat history: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route("/api/upload-images", methods=['POST'])
def upload_images():
    """Handle image uploads for games"""
    try:
        if 'images' not in request.files:
            return jsonify({'success': False, 'error': 'No images provided'}), 400
        
        files = request.files.getlist('images')
        if not files:
            return jsonify({'success': False, 'error': 'No images provided'}), 400
        
        # Create images directory
        images_dir = os.path.join(os.path.dirname(__file__), 'static', 'user_images')
        os.makedirs(images_dir, exist_ok=True)
        
        uploaded = []
        for file in files:
            if file and file.filename:
                # Secure filename
                from werkzeug.utils import secure_filename
                import uuid
                
                ext = os.path.splitext(file.filename)[1]
                unique_name = f"{uuid.uuid4().hex}{ext}"
                filepath = os.path.join(images_dir, unique_name)
                
                file.save(filepath)
                
                uploaded.append({
                    'name': file.filename,
                    'filename': unique_name,
                    'url': f"/static/user_images/{unique_name}"
                })
        
        # Store in session for this user
        if 'uploaded_images' not in session:
            session['uploaded_images'] = []
        
        session['uploaded_images'].extend(uploaded)
        session.modified = True
        
        print(f"📸 Uploaded {len(uploaded)} images")
        return jsonify({'success': True, 'images': session['uploaded_images']})
        
    except Exception as e:
        print(f"❌ Image upload error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route("/api/get-images", methods=['GET'])
def get_images():
    """Get user's uploaded images"""
    try:
        images = session.get('uploaded_images', [])
        return jsonify({'success': True, 'images': images})
    except Exception as e:
        print(f"❌ Get images error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route("/api/delete-image", methods=['POST'])
def delete_image():
    """Delete an uploaded image"""
    try:
        data = request.get_json()
        filename = data.get('filename')
        
        if not filename:
            return jsonify({'success': False, 'error': 'No filename provided'}), 400
        
        # Remove from session
        images = session.get('uploaded_images', [])
        session['uploaded_images'] = [img for img in images if img['filename'] != filename]
        session.modified = True
        
        # Delete file
        filepath = os.path.join(os.path.dirname(__file__), 'static', 'user_images', filename)
        if os.path.exists(filepath):
            os.remove(filepath)
        
        print(f"🗑️ Deleted image: {filename}")
        return jsonify({'success': True})
        
    except Exception as e:
        print(f"❌ Delete image error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


# OLD FREE AI HELPER - Now using Groq API above! ⚡
# def generate_ai_response(message, history, context_summary="", current_code=""):
    """Advanced AI coding assistant for kids - context-aware like Claude!"""
    message_lower = message.lower()
    
    # Extract code from message if user is asking for help with their code
    code_context = current_code  # Use passed current code first
    if "```python" in message:
        code_match = message.split("```python")[1].split("```")[0] if "```python" in message else ""
        code_context = code_match.strip()
    elif "```html" in message:
        code_match = message.split("```html")[1].split("```")[0] if "```html" in message else ""
        code_context = code_match.strip()
    elif "```javascript" in message:
        code_match = message.split("```javascript")[1].split("```")[0] if "```javascript" in message else ""
        code_context = code_match.strip()
    
    # CONTEXT-AWARE: Check if user is referring to previous conversation
    has_context = bool(context_summary)
    is_followup = any(word in message_lower for word in ['that', 'this', 'it', 'the code', 'you made', 'you wrote', 'you gave', 'before', 'earlier', 'can you add', 'also add', 'change', 'modify', 'update'])
    
    # If it's a follow-up question and we have context, provide context-aware response
    if has_context and is_followup and not any(word in message_lower for word in ['make', 'create', 'build', 'write']):
        return (f"📝 **Looking at our conversation...**\n\n"
                f"I remember we were talking about: {context_summary[-200:]}\n\n"
                f"{'I can see the code we made! ' if code_context else ''}"
                f"What would you like me to help you with? You can ask me to:\n"
                f"- Explain what the code does 🔍\n"
                f"- Add new features ✨\n"
                f"- Fix problems 🐛\n"
                f"- Make it better 🚀\n\n"
                f"Just tell me what you want!")
    
    # EXPLAIN CODE - Look at their code and explain it
    if ('explain' in message_lower or 'what does' in message_lower or 'how does' in message_lower) and code_context:
        return f"""🔍 Let me explain your code!\n\n**Your code:**\n```python\n{code_context}\n```\n\n**What it does:**\nThis code {'uses loops' if 'for' in code_context or 'while' in code_context else 'prints output'} {'and asks for input' if 'input(' in code_context else ''}. Each line runs step by step from top to bottom!\n\n💡 **Want to learn more?** Ask me specific questions like "what does the for loop do?" or "why do we use input()?" """
    
    # FIX BUGS - Help debug their code
    if ('fix' in message_lower or 'error' in message_lower or 'wrong' in message_lower or 'broken' in message_lower or 'bug' in message_lower) and code_context:
        suggestions = []
        if "input(" in code_context and "int(" not in code_context and "float(" not in code_context:
            suggestions.append("- Try using `int(input(...))` or `float(input(...))` to convert text to numbers!")
        if code_context.count('"') % 2 != 0 or code_context.count("'") % 2 != 0:
            suggestions.append("- Check your quotes! Every opening quote needs a closing quote.")
        if "print" in code_context and "print(" not in code_context:
            suggestions.append("- Remember: `print()` needs parentheses! Like `print('Hello')`")
        
        if suggestions:
            return f"""🐛 I found some things to fix!\n\n{''.join(suggestions)}\n\n✨ **Try these fixes and run your code again!**"""
        else:
            return """🤔 Your code looks good to me! Try:\n1. Check if all variables have values\n2. Make sure indentation is correct (spaces at the start of lines)\n3. Run it and tell me what error message you see!"""
    
    # IMPROVE CODE - Make it better
    if ('improve' in message_lower or 'better' in message_lower or 'enhance' in message_lower) and code_context:
        return f"""✨ Here's how to make your code even cooler!\n\n**Original:**\n```python\n{code_context}\n```\n\n**Improvements you could add:**\n- 🎨 Add more `print()` statements with fun emojis!\n- 🔄 Use a `for` loop to repeat actions\n- 🎯 Add `if/else` to make decisions\n- 📝 Ask for user input with `input()`\n\n💡 Want me to write an improved version? Just say "write improved code"!"""
    
    # CODE GENERATION - Write actual code for kids!
    if 'write' in message_lower or 'create' in message_lower or 'make' in message_lower or 'code for' in message_lower:
        # Calculator
        if 'calculator' in message_lower or ('add' in message_lower and ('number' in message_lower or 'math' in message_lower)):
            return ("🧮 Here's a super simple calculator that adds two numbers!\n\n"
                    "```python\n"
                    "# My First Calculator! 🎉\n"
                    "# This program adds two numbers together\n\n"
                    "# Ask the user for the first number\n"
                    "num1 = float(input('Enter first number: '))\n\n"
                    "# Ask for the second number\n"
                    "num2 = float(input('Enter second number: '))\n\n"
                    "# Add them together\n"
                    "result = num1 + num2\n\n"
                    "# Show the answer\n"
                    "print(f'{num1} + {num2} = {result}')\n"
                    "print('Great job! 🌟')\n"
                    "```\n\n"
                    "**How it works:**\n"
                    "1. `input()` asks the user to type something\n"
                    "2. `float()` converts text into a number\n"
                    "3. We add the numbers and store in `result`\n"
                    "4. `print()` shows the answer!\n\n"
                    "Try running it! You can change the `+` to `-`, `*`, or `/` for other operations! 🚀")
        
        # Guessing game
        elif 'game' in message_lower or 'guess' in message_lower or 'random' in message_lower:
            return ("🎮 Here's a fun number guessing game!\n\n"
                    "```python\n"
                    "# Guess the Number Game! 🎯\n"
                    "import random\n\n"
                    "# Pick a random number between 1 and 10\n"
                    "secret_number = random.randint(1, 10)\n"
                    "guesses = 0\n\n"
                    "print('🎮 Welcome to Guess the Number!')\n"
                    "print('I\\'m thinking of a number between 1 and 10...')\n\n"
                    "while True:\n"
                    "    guess = int(input('Your guess: '))\n"
                    "    guesses += 1\n"
                    "    \n"
                    "    if guess < secret_number:\n"
                    "        print('📈 Too low! Try again!')\n"
                    "    elif guess > secret_number:\n"
                    "        print('📉 Too high! Try again!')\n"
                    "    else:\n"
                    "        print(f'🎉 You got it in {guesses} tries!')\n"
                    "        break\n"
                    "```\n\n"
                    "**Cool features:**\n"
                    "- `random.randint()` picks a random number\n"
                    "- `while True:` makes a loop that runs forever\n"
                    "- `break` stops the loop when you win\n"
                    "- Try changing 10 to 100 for a harder game! 🎯")
        
        # Print name multiple times
        elif 'print' in message_lower and ('name' in message_lower or 'times' in message_lower or '10' in message_lower):
            return ("📝 Here's how to print your name multiple times!\n\n"
                    "```python\n"
                    "# Print Your Name! ✨\n\n"
                    "# Ask for the name\n"
                    "name = input('What is your name? ')\n\n"
                    "# Print it 10 times\n"
                    "for i in range(10):\n"
                    "    print(f'{i+1}. {name} is awesome! 🌟')\n\n"
                    "print('\\nAll done! You\\'re amazing! 🎉')\n"
                    "```\n\n"
                    "**What's happening:**\n"
                    "- `range(10)` counts from 0 to 9 (that's 10 times!)\n"
                    "- `i+1` makes it show 1, 2, 3... instead of 0, 1, 2...\n"
                    "- The `for` loop repeats the code 10 times\n\n"
                    "Try changing 10 to 5 or 20 to print it different amounts! 🚀")
        
        # Age checker / if-else example
        elif 'age' in message_lower or 'old' in message_lower or ('if' in message_lower and 'else' in message_lower):
            return ("🎂 Here's a program that checks your age!\n\n"
                    "```python\n"
                    "# Age Checker! 🎂\n\n"
                    "age = int(input('How old are you? '))\n\n"
                    "if age < 13:\n"
                    "    print('You\\'re a kid! 🧒')\n"
                    "elif age < 20:\n"
                    "    print('You\\'re a teen! 🎸')\n"
                    "else:\n"
                    "    print('You\\'re an adult! 👔')\n\n"
                    "print('\\nCoding has no age limit! 🚀')\n"
                    "```\n\n"
                    "**How it works:**\n"
                    "- `if` checks a condition\n"
                    "- `elif` checks another condition if first is False\n"
                    "- `else` runs if all others are False\n\n"
                    "Try changing the age numbers to make your own rules! 🎯")
        
        # Password / login program
        elif 'password' in message_lower or 'login' in message_lower or 'secret' in message_lower:
            return ("🔐 Here's a simple password program!\n\n"
                    "```python\n"
                    "# Secret Password! 🔐\n\n"
                    "secret_password = 'python123'\n\n"
                    "user_password = input('Enter the password: ')\n\n"
                    "if user_password == secret_password:\n"
                    "    print('✅ Access granted! Welcome!')\n"
                    "    print('🎉 You\\'re in the secret club!')\n"
                    "else:\n"
                    "    print('❌ Wrong password! Try again!')\n"
                    "```\n\n"
                    "**Cool features:**\n"
                    "- `==` checks if two things are equal\n"
                    "- Change `secret_password` to your own secret!\n"
                    "- Add a `while` loop to allow 3 tries\n\n"
                    "🔒 Never share your real passwords in code!")
        
        # Countdown timer
        elif 'countdown' in message_lower or 'timer' in message_lower or 'count' in message_lower:
            return ("⏰ Here's a countdown timer!\n\n"
                    "```python\n"
                    "# Countdown Timer! ⏰\n"
                    "import time\n\n"
                    "seconds = int(input('Countdown from how many seconds? '))\n\n"
                    "print('\\n🚀 Countdown starting...\\n')\n\n"
                    "for i in range(seconds, 0, -1):\n"
                    "    print(f'{i}...')\n"
                    "    time.sleep(1)  # Wait 1 second\n\n"
                    "print('\\n🎉 BLAST OFF! 🚀')\n"
                    "```\n\n"
                    "**What's new:**\n"
                    "- `time.sleep(1)` pauses for 1 second\n"
                    "- `range(seconds, 0, -1)` counts backwards\n"
                    "- Perfect for New Year's countdowns! 🎆")
        
        # Story generator / Mad Libs
        elif 'story' in message_lower or 'mad lib' in message_lower or 'generate' in message_lower:
            return ("📖 Here's a fun story generator (Mad Libs style)!\n\n"
                    "```python\n"
                    "# Story Generator! 📖\n\n"
                    "print('Let\\'s create a silly story! Fill in the blanks:\\n')\n\n"
                    "name = input('Your name: ')\n"
                    "animal = input('An animal: ')\n"
                    "food = input('A food: ')\n"
                    "place = input('A place: ')\n\n"
                    "print(f'\\n🎭 YOUR STORY:\\n')\n"
                    "print(f'Once upon a time, {name} found a {animal}')\n"
                    "print(f'eating {food} at {place}!')\n"
                    "print(f'They became best friends and lived happily ever after! 🌟')\n"
                    "```\n\n"
                    "**Make it your own:**\n"
                    "- Add more questions (color, number, verb)\n"
                    "- Make the story longer\n"
                    "- Create different story templates! 🎨")
        
        # Rock Paper Scissors
        elif 'rock' in message_lower and 'paper' in message_lower:
            return ("✊📄✂️ Here's Rock Paper Scissors!\n\n"
                    "```python\n"
                    "# Rock Paper Scissors! ✊📄✂️\n"
                    "import random\n\n"
                    "choices = ['rock', 'paper', 'scissors']\n"
                    "computer = random.choice(choices)\n\n"
                    "player = input('Choose rock, paper, or scissors: ').lower()\n\n"
                    "print(f'\\nYou chose: {player}')\n"
                    "print(f'Computer chose: {computer}\\n')\n\n"
                    "if player == computer:\n"
                    "    print('🤝 It\\'s a tie!')\n"
                    "elif (player == 'rock' and computer == 'scissors') or \\\n"
                    "     (player == 'paper' and computer == 'rock') or \\\n"
                    "     (player == 'scissors' and computer == 'paper'):\n"
                    "    print('🎉 You win!')\n"
                    "else:\n"
                    "    print('🤖 Computer wins!')\n"
                    "```\n\n"
                    "**Add more features:**\n"
                    "- Keep score across multiple rounds\n"
                    "- Add 'lizard' and 'spock' for advanced mode! 🦎🖖")
        
        # Random fortune teller
        elif 'fortune' in message_lower or 'predict' in message_lower or 'magic 8' in message_lower:
            return ("🔮 Here's a Magic 8-Ball fortune teller!\n\n"
                    "```python\n"
                    "# Magic 8-Ball! 🔮\n"
                    "import random\n\n"
                    "fortunes = [\n"
                    "    'Yes, definitely! ✨',\n"
                    "    'The stars say yes! ⭐',\n"
                    "    'Ask again later... 🤔',\n"
                    "    'Not today! 🙅',\n"
                    "    'Absolutely! 🎯',\n"
                    "    'Better not tell you now... 🤫',\n"
                    "    'Signs point to yes! 👍'\n"
                    "]\n\n"
                    "question = input('Ask the Magic 8-Ball a question: ')\n"
                    "print('\\n🔮 *The Magic 8-Ball is thinking...*\\n')\n\n"
                    "answer = random.choice(fortunes)\n"
                    "print(f'Answer: {answer}')\n"
                    "```\n\n"
                    "**Make it cooler:**\n"
                    "- Add more fortunes to the list\n"
                    "- Add a time delay with `time.sleep(2)`\n"
                    "- Make it answer 3 times and pick the most common! 🎱")
        
        # Drawing/Turtle graphics
        elif 'draw' in message_lower or 'turtle' in message_lower or 'shape' in message_lower or 'circle' in message_lower or 'square' in message_lower:
            return ("🎨 Here's code to draw cool shapes!\n\n"
                    "```python\n"
                    "# Drawing Shapes! 🎨\n"
                    "import turtle\n\n"
                    "# Set up the screen\n"
                    "screen = turtle.Screen()\n"
                    "screen.bgcolor('black')\n\n"
                    "# Create our drawing pen\n"
                    "pen = turtle.Turtle()\n"
                    "pen.speed(2)\n"
                    "pen.color('cyan')\n\n"
                    "# Draw a colorful spiral\n"
                    "colors = ['red', 'yellow', 'blue', 'green', 'purple', 'orange']\n"
                    "for i in range(36):\n"
                    "    pen.color(colors[i % 6])\n"
                    "    pen.forward(i * 4)\n"
                    "    pen.left(59)\n\n"
                    "print('🎨 Amazing art created!')\n"
                    "screen.exitonclick()\n"
                    "```\n\n"
                    "**Try these:**\n"
                    "- Change the colors list\n"
                    "- Try `pen.right()` instead of `pen.left()`\n"
                    "- Change the angle (59) to 90 for squares! 🟦")
        
        # Temperature converter
        elif 'temperature' in message_lower or 'celsius' in message_lower or 'fahrenheit' in message_lower:
            return ("🌡️ Here's a temperature converter!\n\n"
                    "```python\n"
                    "# Temperature Converter! 🌡️\n\n"
                    "print('Temperature Converter')\n"
                    "print('1. Celsius to Fahrenheit')\n"
                    "print('2. Fahrenheit to Celsius')\n\n"
                    "choice = input('Choose (1 or 2): ')\n\n"
                    "if choice == '1':\n"
                    "    celsius = float(input('Enter temperature in Celsius: '))\n"
                    "    fahrenheit = (celsius * 9/5) + 32\n"
                    "    print(f'{celsius}°C = {fahrenheit}°F 🌡️')\n"
                    "elif choice == '2':\n"
                    "    fahrenheit = float(input('Enter temperature in Fahrenheit: '))\n"
                    "    celsius = (fahrenheit - 32) * 5/9\n"
                    "    print(f'{fahrenheit}°F = {celsius}°C 🌡️')\n"
                    "else:\n"
                    "    print('Invalid choice!')\n"
                    "```\n\n"
                    "**Cool math:**\n"
                    "- Celsius to Fahrenheit: (C × 9/5) + 32\n"
                    "- Fahrenheit to Celsius: (F - 32) × 5/9 📐")
        
        # Quiz/trivia game
        elif 'quiz' in message_lower or 'trivia' in message_lower or 'question' in message_lower:
            return ("🧠 Here's a fun trivia quiz game!\n\n"
                    "```python\n"
                    "# Trivia Quiz! 🧠\n\n"
                    "score = 0\n\n"
                    "print('Welcome to the Python Quiz! 🐍\\n')\n\n"
                    "# Question 1\n"
                    "answer1 = input('1. What year was Python created? (1991/2000/2005): ')\n"
                    "if answer1 == '1991':\n"
                    "    print('✅ Correct!')\n"
                    "    score += 1\n"
                    "else:\n"
                    "    print('❌ Wrong! It was 1991.')\n\n"
                    "# Question 2\n"
                    "answer2 = input('2. What does print() do? (shows/deletes/saves): ')\n"
                    "if answer2.lower() == 'shows':\n"
                    "    print('✅ Correct!')\n"
                    "    score += 1\n"
                    "else:\n"
                    "    print('❌ Wrong! It shows text.')\n\n"
                    "# Question 3\n"
                    "answer3 = input('3. Is Python a snake or a language? (snake/language/both): ')\n"
                    "if answer3.lower() == 'both':\n"
                    "    print('✅ Correct! It\\'s named after the snake! 🐍')\n"
                    "    score += 1\n"
                    "else:\n"
                    "    print('❌ Tricky! It\\'s both!')\n\n"
                    "print(f'\\n🎯 Your score: {score}/3')\n"
                    "if score == 3:\n"
                    "    print('🏆 Perfect! You\\'re a Python master!')\n"
                    "elif score >= 2:\n"
                    "    print('🌟 Great job!')\n"
                    "else:\n"
                    "    print('💪 Keep learning!')\n"
                    "```\n\n"
                    "**Make it yours:**\n"
                    "- Add more questions!\n"
                    "- Use a list to store questions\n"
                    "- Add difficulty levels! 🎮")
        
        # Password generator
        elif 'generate password' in message_lower or 'random password' in message_lower:
            return ("🔐 Here's a secure password generator!\n\n"
                    "```python\n"
                    "# Password Generator! 🔐\n"
                    "import random\n"
                    "import string\n\n"
                    "print('🔐 Secure Password Generator\\n')\n\n"
                    "length = int(input('How long should the password be? (8-20): '))\n\n"
                    "# All possible characters\n"
                    "letters = string.ascii_letters  # A-Z, a-z\n"
                    "digits = string.digits          # 0-9\n"
                    "symbols = '!@#$%^&*'\n\n"
                    "# Combine all characters\n"
                    "all_chars = letters + digits + symbols\n\n"
                    "# Generate password\n"
                    "password = ''.join(random.choice(all_chars) for i in range(length))\n\n"
                    "print(f'\\n🔑 Your secure password: {password}')\n"
                    "print(f'\\n✨ Length: {length} characters')\n"
                    "print('💡 Make sure to save it somewhere safe!')\n"
                    "```\n\n"
                    "**Security tips:**\n"
                    "- Longer passwords = more secure\n"
                    "- Mix letters, numbers, and symbols\n"
                    "- Never share your password! 🔒")
        
        # Simple web server / HTML generator
        elif 'website' in message_lower or 'html' in message_lower or 'web page' in message_lower:
            return ("🌐 Here's how to create a simple web page!\n\n"
                    "```python\n"
                    "# Simple Website Creator! 🌐\n\n"
                    "name = input('What\\'s your name? ')\n"
                    "favorite_color = input('Favorite color? ')\n"
                    "hobby = input('Your hobby? ')\n\n"
                    "# Create HTML code\n"
                    "html = f'''\n"
                    "<!DOCTYPE html>\n"
                    "<html>\n"
                    "<head>\n"
                    "    <title>{name}\\'s Website</title>\n"
                    "    <style>\n"
                    "        body {{\n"
                    "            background: {favorite_color};\n"
                    "            font-family: Arial;\n"
                    "            text-align: center;\n"
                    "            padding: 50px;\n"
                    "        }}\n"
                    "    </style>\n"
                    "</head>\n"
                    "<body>\n"
                    "    <h1>Welcome to {name}\\'s Page! 🌟</h1>\n"
                    "    <p>My favorite hobby is {hobby}!</p>\n"
                    "    <p>Thanks for visiting! 🎉</p>\n"
                    "</body>\n"
                    "</html>\n"
                    "'''\n\n"
                    "# Save to file\n"
                    "with open('my_website.html', 'w') as file:\n"
                    "    file.write(html)\n\n"
                    "print('\\n✅ Website created as my_website.html!')\n"
                    "print('Open it in a web browser to see it! 🌐')\n"
                    "```\n\n"
                    "**Next level:**\n"
                    "- Add images with `<img>` tags\n"
                    "- Add links with `<a>` tags\n"
                    "- Learn CSS for styling! 🎨")
        
        # To-do list manager
        elif 'todo' in message_lower or 'to-do' in message_lower or 'task' in message_lower or 'list' in message_lower:
            return ("📝 Here's a To-Do List manager!\n\n"
                    "```python\n"
                    "# To-Do List Manager! 📝\n\n"
                    "tasks = []\n\n"
                    "print('📋 Your To-Do List Manager\\n')\n\n"
                    "while True:\n"
                    "    print('\\n1. Add task')\n"
                    "    print('2. View tasks')\n"
                    "    print('3. Complete task')\n"
                    "    print('4. Quit')\n\n"
                    "    choice = input('Choose an option: ')\n\n"
                    "    if choice == '1':\n"
                    "        task = input('Enter new task: ')\n"
                    "        tasks.append(task)\n"
                    "        print(f'✅ Added: {task}')\n\n"
                    "    elif choice == '2':\n"
                    "        if not tasks:\n"
                    "            print('📭 No tasks yet!')\n"
                    "        else:\n"
                    "            print('\\n📋 Your Tasks:')\n"
                    "            for i, task in enumerate(tasks, 1):\n"
                    "                print(f'{i}. {task}')\n\n"
                    "    elif choice == '3':\n"
                    "        if not tasks:\n"
                    "            print('No tasks to complete!')\n"
                    "        else:\n"
                    "            num = int(input('Task number to complete: '))\n"
                    "            if 1 <= num <= len(tasks):\n"
                    "                done = tasks.pop(num-1)\n"
                    "                print(f'🎉 Completed: {done}')\n"
                    "            else:\n"
                    "                print('Invalid task number!')\n\n"
                    "    elif choice == '4':\n"
                    "        print('👋 Goodbye! Stay productive!')\n"
                    "        break\n\n"
                    "    else:\n"
                    "        print('❌ Invalid choice!')\n"
                    "```\n\n"
                    "**Upgrade ideas:**\n"
                    "- Save tasks to a file\n"
                    "- Add due dates\n"
                    "- Add priority levels (high/medium/low)! 🎯")
        
        # Email validator
        elif 'email' in message_lower or 'validate' in message_lower:
            return ("📧 Here's an email validator!\n\n"
                    "```python\n"
                    "# Email Validator! 📧\n\n"
                    "def is_valid_email(email):\n"
                    "    # Check if @ is in the email\n"
                    "    if '@' not in email:\n"
                    "        return False\n\n"
                    "    # Split by @\n"
                    "    parts = email.split('@')\n\n"
                    "    # Should have exactly 2 parts\n"
                    "    if len(parts) != 2:\n"
                    "        return False\n\n"
                    "    username, domain = parts\n\n"
                    "    # Check if both parts exist\n"
                    "    if not username or not domain:\n"
                    "        return False\n\n"
                    "    # Check if domain has a dot\n"
                    "    if '.' not in domain:\n"
                    "        return False\n\n"
                    "    return True\n\n"
                    "# Test it!\n"
                    "print('📧 Email Validator\\n')\n\n"
                    "email = input('Enter an email to validate: ')\n\n"
                    "if is_valid_email(email):\n"
                    "    print(f'✅ {email} looks valid!')\n"
                    "else:\n"
                    "    print(f'❌ {email} is not a valid email')\n"
                    "```\n\n"
                    "**Learning points:**\n"
                    "- Functions help organize code\n"
                    "- `.split()` breaks text into parts\n"
                    "- `return` sends back a result! 🔙")
        
        # Dice roller
        elif 'dice' in message_lower or 'roll' in message_lower:
            return ("🎲 Here's a dice rolling simulator!\n\n"
                    "```python\n"
                    "# Dice Roller! 🎲\n"
                    "import random\n\n"
                    "print('🎲 Dice Roller Simulator\\n')\n\n"
                    "while True:\n"
                    "    input('Press Enter to roll the dice... ')\n\n"
                    "    dice1 = random.randint(1, 6)\n"
                    "    dice2 = random.randint(1, 6)\n"
                    "    total = dice1 + dice2\n\n"
                    "    print(f'\\n🎲 Dice 1: {dice1}')\n"
                    "    print(f'🎲 Dice 2: {dice2}')\n"
                    "    print(f'\\n✨ Total: {total}\\n')\n\n"
                    "    if total == 12:\n"
                    "        print('🎉 JACKPOT! Double 6!')\n"
                    "    elif total == 2:\n"
                    "        print('😅 Snake eyes!')\n\n"
                    "    again = input('Roll again? (yes/no): ')\n"
                    "    if again.lower() != 'yes':\n"
                    "        print('\\n👋 Thanks for playing!')\n"
                    "        break\n"
                    "```\n\n"
                    "**Make it cooler:**\n"
                    "- Add 3 dice!\n"
                    "- Track how many times you rolled\n"
                    "- Make it look like dice faces: ⚀ ⚁ ⚂ ⚃ ⚄ ⚅")
        
        # Generic code request
        else:
            return ("💻 I can write code for ANYTHING! Just tell me what you want:\n\n"
                    "**Games:**\n"
                    "• Guessing game, Rock Paper Scissors, Dice roller, Quiz game\n\n"
                    "**Tools:**\n"
                    "• Calculator, Temperature converter, Password generator, To-do list\n\n"
                    "**Creative:**\n"
                    "• Drawing with turtle, Website generator, Story maker, Fortune teller\n\n"
                    "**Learning:**\n"
                    "• Email validator, Countdown timer, Mad Libs, Age checker\n\n"
                    "🎨 **Try:** 'Write code for [your idea]' - I'll make it happen! The more details you give, the better!")
    
    # CODE IMPROVEMENT
    elif '```python' in message or '```' in message:
        if 'improve' in message_lower or 'better' in message_lower:
            return ("✨ Nice code! Here are some ways to make it even better:\n\n"
                    "1. **Add comments** - Explain what each part does\n"
                    "2. **Use good variable names** - `total_score` instead of `x`\n"
                    "3. **Add error handling** - What if the user types wrong?\n"
                    "4. **Make it pretty** - Add emojis and fun messages!\n\n"
                    "Your code looks good! Keep practicing and you'll be a coding wizard! 🧙‍♂️")
        else:
            return ("👀 Great job writing code! Here's what your code does:\n\n"
                    "It looks like you're working on something cool! If you want me to:\n"
                    "- **Explain** what the code does\n"
                    "- **Improve** it\n"
                    "- **Fix** bugs\n\n"
                    "Just let me know! I'm here to help! 🤗")
    
    # DEBUGGING HELP
    elif 'error' in message_lower or 'bug' in message_lower or 'fix' in message_lower or 'wrong' in message_lower:
        return ("🐛 Don't worry! Every programmer gets errors - they're how we learn!\n\n"
                "**Common fixes:**\n"
                "1. **Check for typos** - `print` not `pring`\n"
                "2. **Matching parentheses** - Every `(` needs a `)`\n"
                "3. **Indentation** - Make sure code lines up correctly\n"
                "4. **Quote marks** - Strings need `'quotes'`\n\n"
                "Show me your code and the error message, and I'll help you fix it! 🔍")
    
    # EXPLANATIONS
    elif 'explain' in message_lower or 'what is' in message_lower or 'what does' in message_lower:
        if 'variable' in message_lower:
            return ("🎒 A **variable** is like a labeled box that holds information!\n\n"
                    "```python\nname = 'Alex'  # This box is labeled 'name'\nage = 12       # This box is labeled 'age'\n```\n\n"
                    "You can:\n"
                    "- **Store** anything: numbers, words, lists\n"
                    "- **Change** what's inside anytime\n"
                    "- **Use** it later in your code\n\n"
                    "Think of it like saving your game - you can come back to it later! 🎮")
        
        elif 'loop' in message_lower or 'for' in message_lower:
            return ("🔁 A **loop** repeats code multiple times automatically!\n\n"
                    "```python\n# This prints 'Hi!' 5 times\nfor i in range(5):\n    print('Hi!')\n```\n\n"
                    "Instead of writing `print('Hi!')` five times, the loop does it for you!\n\n"
                    "**Real life example:** Like doing 10 jumping jacks - you repeat the same move 10 times! 🤸")
        
        elif 'function' in message_lower or 'def' in message_lower:
            return ("⚡ A **function** is like a recipe - you write it once and use it many times!\n\n"
                    "```python\ndef greet(name):\n    print(f'Hello, {name}! 👋')\n\n# Now we can use it:\ngreet('Alex')\ngreet('Sam')\n```\n\n"
                    "Functions help you avoid repeating code. It's like having a shortcut! 🎯")
        
        else:
            return ("🤔 I'd love to explain that! Try asking:\n\n"
                    "- 'Explain what a variable is'\n"
                    "- 'Explain what a loop does'\n"
                    "- 'Explain what a function is'\n"
                    "- 'Explain what this code does' (and paste code)\n\n"
                    "I'll break it down in a super simple way! 📚")
    
    # LEARNING & GETTING STARTED
    elif 'start' in message_lower or 'begin' in message_lower or 'learn' in message_lower:
        return ("🚀 Awesome! You're starting your coding journey! Here's the best path:\n\n"
                "**Week 1:** Print messages and use variables\n"
                "**Week 2:** Make your first calculator\n"
                "**Week 3:** Learn loops (repeat code)\n"
                "**Week 4:** Build a guessing game!\n\n"
                "Start by clicking '🤖 Write Code' and ask me to make a simple program! 💪")
    
    # GENERAL HELP
    elif 'help' in message_lower or 'what can you' in message_lower:
        context_note = f"\n\n💭 **I remember:** {context_summary[-100:]}" if has_context else ""
        return ("😊 I'm your friendly coding buddy! I can:\n\n"
                "🤖 **Write code** - Just describe what you want\n"
                "✨ **Improve code** - Make your code better\n"
                "🔍 **Explain code** - Break down how it works\n"
                "🐛 **Fix bugs** - Debug errors together\n"
                "📚 **Teach concepts** - Variables, loops, functions\n\n"
                f"Try: 'Write code for a calculator' or 'Explain what a loop is'! 🎉{context_note}")
    
    # CLARIFICATION - When user mentions "it", "that", "this" but no clear context
    elif is_followup and not has_context:
        return ("🤔 I want to help, but I need a bit more info!\n\n"
                "Could you tell me:\n"
                "- What are you working on? 🛠️\n"
                "- What do you want to build or fix? 🎯\n"
                "- Show me your code (paste it) or describe what you need! 📝\n\n"
                "The more you tell me, the better I can help! 😊")
    
    # DEFAULT with context awareness
    else:
        context_hint = ""
        if has_context:
            context_hint = f"\n\n💭 **I see we were just talking about:** {context_summary[-150:]}...\n\nWant to continue with that or start something new?"
        
        return ("🤗 Hey there! I'm not sure about that, but I can definitely help you with:\n\n"
                "💡 **Write code:** 'Write code for a calculator'\n"
                "💡 **Explain code:** 'Explain what a loop is'\n"
                "💡 **Fix bugs:** 'Help me fix this error'\n"
                "💡 **Learn:** 'How do I get started coding?'\n\n"
                f"What would you like to build today? 🚀{context_hint}")


# ============================================================================
# ENHANCED PROJECT/GALLERY ROUTES
# ============================================================================

@app.route("/project/<int:project_id>/like", methods=['POST'])
@login_required
def like_project(project_id):
    """Like/unlike a project (GitHub-style stars)"""
    from models import ProjectLike
    
    project = Project.query.get_or_404(project_id)
    
    # Check if already liked
    existing_like = ProjectLike.query.filter_by(
        project_id=project_id,
        student_id=current_user.id
    ).first()
    
    if existing_like:
        # Unlike
        db.session.delete(existing_like)
        project.stem_sparks = max(0, project.stem_sparks - 1)
        action = 'unliked'
    else:
        # Like
        new_like = ProjectLike(
            project_id=project_id,
            student_id=current_user.id
        )
        db.session.add(new_like)
        project.stem_sparks += 1
        action = 'liked'
        
        # Award small XP to project creator
        if project.student_id != current_user.id:
            from models import XPTransaction
            xp_amount = 5
            transaction = XPTransaction(
                student_id=project.student_id,
                amount=xp_amount,
                reason=f'Project liked by {current_user.first_name}',
                transaction_type='project_like'
            )
            project.student.add_xp(xp_amount)
            db.session.add(transaction)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'action': action,
        'likes': project.get_like_count()
    })


@app.route("/api/projects/trending")
def api_trending_projects():
    """Get trending projects based on recent likes and views"""
    try:
        # Get projects with most activity in last 7 days
        from datetime import timedelta
        week_ago = datetime.utcnow() - timedelta(days=7)
        
        projects = Project.query.filter(
            Project.status == 'approved',
            Project.created_at >= week_ago
        ).order_by(
            Project.stem_sparks.desc(),
            Project.view_count.desc()
        ).limit(10).all()
        
        projects_data = [{
            'id': p.id,
            'title': p.title,
            'description': p.description or '',
            'category': p.category,
            'difficulty_level': p.difficulty_level,
            'student_name': p.student.first_name or p.student.username,
            'likes': p.get_like_count(),
            'views': p.view_count,
            'created_at': p.created_at.strftime('%Y-%m-%d'),
            'is_trending': True
        } for p in projects]
        
        return jsonify({'projects': projects_data})
    except Exception as e:
        return jsonify({'projects': [], 'error': str(e)})


@app.route("/api/projects/featured")
def api_featured_projects():
    """Get featured/top projects"""
    try:
        projects = Project.query.filter_by(
            status='approved',
            is_featured=True
        ).order_by(Project.stem_sparks.desc()).limit(6).all()
        
        projects_data = [{
            'id': p.id,
            'title': p.title,
            'description': p.description or '',
            'category': p.category,
            'difficulty_level': p.difficulty_level,
            'student_name': p.student.first_name or p.student.username,
            'likes': p.get_like_count(),
            'views': p.view_count,
            'tags': p.tags.split(',') if p.tags else [],
            'created_at': p.created_at.strftime('%Y-%m-%d')
        } for p in projects]
        
        return jsonify({'projects': projects_data})
    except Exception as e:
        return jsonify({'projects': [], 'error': str(e)})


@app.route("/project/<int:project_id>/view", methods=['POST'])
def increment_project_view(project_id):
    """Increment project view count"""
    try:
        project = Project.query.get_or_404(project_id)
        project.view_count += 1
        db.session.commit()
        return jsonify({'success': True, 'views': project.view_count})
    except:
        return jsonify({'success': False}), 500


@app.route("/project/<int:project_id>/download")
def download_project(project_id):
    """Download project file"""
    try:
        project = Project.query.get_or_404(project_id)
        
        # Get file path
        upload_dir = os.path.join(os.path.dirname(__file__), 'uploads')
        filepath = os.path.join(upload_dir, project.file_path)
        
        if not os.path.exists(filepath):
            flash('File not found!', 'danger')
            return redirect(url_for('gallery'))
        
        # Send file for download
        return send_file(
            filepath,
            as_attachment=True,
            download_name=project.file_path.split('_', 2)[-1] if '_' in project.file_path else project.file_path
        )
    except Exception as e:
        print(f"Download error: {e}")
        flash('Error downloading file!', 'danger')
        return redirect(url_for('gallery'))


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(error):
    """Handle 500 errors"""
    return render_template("500.html"), 500


if __name__ == "__main__":
    app.run(debug=True, host='localhost', port=5000)

