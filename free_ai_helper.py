# FREE AI Helper using Hugging Face (No cost!)
# Get your FREE API key at: https://huggingface.co/settings/tokens

import requests
import json

class FreeAIHelper:
    def __init__(self, api_key=None):
        # Use Hugging Face's free inference API
        self.api_key = api_key or "hf_YOUR_FREE_KEY_HERE"  # Get from huggingface.co
        self.headers = {"Authorization": f"Bearer {self.api_key}"}
        
        # FREE models to use:
        self.models = {
            'code': 'Salesforce/codegen-350M-mono',  # Good for code
            'chat': 'facebook/blenderbot-400M-distill',  # Good for chat
            'simple': 'gpt2'  # Very fast, simple responses
        }
    
    def generate_code(self, prompt, model='code'):
        """Generate code using FREE Hugging Face model"""
        
        # Add kid-friendly prompt wrapper
        full_prompt = f"""You are a coding teacher for kids. Generate COMPLETE, WORKING code with NO placeholders.

Task: {prompt}

Requirements:
- Complete HTML/CSS/JS in one file
- Simple variable names kids understand
- Add helpful comments with emojis
- Make it colorful and fun
- Keep it under 50 lines

Code:"""
        
        api_url = f"https://api-inference.huggingface.co/models/{self.models[model]}"
        
        payload = {
            "inputs": full_prompt,
            "parameters": {
                "max_length": 800,
                "temperature": 0.7,
                "top_p": 0.9,
                "return_full_text": False
            }
        }
        
        try:
            response = requests.post(api_url, headers=self.headers, json=payload, timeout=30)
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    generated_code = result[0].get('generated_text', '')
                    return self.clean_code(generated_code)
            return None
        except Exception as e:
            print(f"Error: {e}")
            return None
    
    def clean_code(self, code):
        """Clean up generated code"""
        # Remove prompt echo
        if 'Code:' in code:
            code = code.split('Code:')[-1]
        
        # Ensure HTML structure
        if '<html>' not in code.lower():
            code = f"""<!DOCTYPE html>
<html>
<head>
    <title>Your Awesome Project!</title>
    <style>
        body {{ font-family: Arial; padding: 20px; text-align: center; }}
    </style>
</head>
<body>
{code}
</body>
</html>"""
        
        return code.strip()
    
    def get_help(self, question):
        """Get coding help/explanation"""
        api_url = f"https://api-inference.huggingface.co/models/{self.models['chat']}"
        
        payload = {
            "inputs": f"Explain this to a 10-year-old: {question}",
            "parameters": {
                "max_length": 200,
                "temperature": 0.7
            }
        }
        
        try:
            response = requests.post(api_url, headers=self.headers, json=payload, timeout=20)
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', 'Let me help you with that!')
            return "I can help! Can you tell me more about what you're trying to do?"
        except:
            return "Hmm, I'm thinking... try asking in a different way!"


# Template fallback system (FREE and instant!)
CODE_TEMPLATES = {
    'button': """<!DOCTYPE html>
<html>
<head>
    <title>Cool Button!</title>
</head>
<body style="text-align:center; padding:50px;">
    <h1>Click the Button! 🎯</h1>
    <button onclick="changeColor()" id="myBtn" style="font-size:24px; padding:15px 30px; border-radius:10px; cursor:pointer; background:linear-gradient(135deg, #667eea 0%, #764ba2 100%); color:white; border:none;">
        Click Me!
    </button>
    
    <script>
        let colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', '#F7DC6F'];
        let currentColor = 0;
        
        function changeColor() {
            currentColor = (currentColor + 1) % colors.length;
            document.getElementById('myBtn').style.background = colors[currentColor];
            // Try changing the colors array to different colors! 🎨
        }
    </script>
</body>
</html>""",

    'animation': """<!DOCTYPE html>
<html>
<body style="background:#1a1a2e; overflow:hidden;">
    <div id="box" style="width:60px; height:60px; background:linear-gradient(135deg, #667eea, #764ba2); position:absolute; top:50%; left:0; border-radius:10px;"></div>
    
    <script>
        let box = document.getElementById('box');
        let position = 0;      // Where the box is
        let speed = 3;         // How fast it moves
        
        function moveBox() {
            position = position + speed;  // Move right
            box.style.left = position + 'px';
            
            // Bounce back when hitting edges! 🎾
            if (position > window.innerWidth - 60) speed = -3;
            if (position < 0) speed = 3;
            
            // Change color while moving! 🌈
            let hue = (position / 2) % 360;
            box.style.filter = `hue-rotate(${hue}deg)`;
        }
        
        // Move 60 times per second
        setInterval(moveBox, 16);
    </script>
</body>
</html>""",

    'clicker': """<!DOCTYPE html>
<html>
<body style="text-align:center; padding:50px; font-family:Arial; background:linear-gradient(135deg, #667eea 0%, #764ba2 100%); color:white;">
    <h1>🍪 Cookie Clicker!</h1>
    <h2 id="score" style="font-size:48px; margin:30px 0;">0 Cookies</h2>
    
    <button onclick="clickCookie()" style="font-size:80px; background:transparent; border:none; cursor:pointer; transition:transform 0.1s;" onmousedown="this.style.transform='scale(0.9)'" onmouseup="this.style.transform='scale(1)'">
        🍪
    </button>
    
    <p style="font-size:20px; margin-top:30px;">⭐ Reward at 50 cookies!</p>
    
    <script>
        let cookies = 0;
        
        function clickCookie() {
            cookies = cookies + 1;
            document.getElementById('score').textContent = cookies + ' Cookies';
            
            // Celebrate milestones! 🎉
            if (cookies === 10) alert('🎉 WOW! 10 cookies!');
            if (cookies === 50) {
                alert('🌟 AMAZING! You won the game! You are a cookie master! 🏆');
                document.body.style.background = 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)';
            }
        }
    </script>
</body>
</html>""",

    'drawing': """<!DOCTYPE html>
<html>
<body style="text-align:center; padding:20px; background:#1a1a2e;">
    <h1 style="color:white;">🎨 Drawing Canvas!</h1>
    <canvas id="canvas" width="600" height="400" style="border:3px solid #667eea; background:white; cursor:crosshair; border-radius:10px;"></canvas>
    <br><br>
    <button onclick="clearCanvas()" style="padding:10px 20px; font-size:16px; background:#ff6b6b; color:white; border:none; border-radius:5px; cursor:pointer;">Clear 🗑️</button>
    <input type="color" id="colorPicker" value="#667eea" style="width:60px; height:40px; border:none; border-radius:5px; cursor:pointer;">
    
    <script>
        let canvas = document.getElementById('canvas');
        let ctx = canvas.getContext('2d');
        let drawing = false;
        let color = '#667eea';
        
        // Color picker
        document.getElementById('colorPicker').addEventListener('change', function(e) {
            color = e.target.value;
        });
        
        // Start drawing
        canvas.addEventListener('mousedown', function(e) {
            drawing = true;
            ctx.beginPath();
            ctx.moveTo(e.offsetX, e.offsetY);
        });
        
        // Draw while moving
        canvas.addEventListener('mousemove', function(e) {
            if (drawing) {
                ctx.strokeStyle = color;
                ctx.lineWidth = 5;
                ctx.lineCap = 'round';
                ctx.lineTo(e.offsetX, e.offsetY);
                ctx.stroke();
            }
        });
        
        // Stop drawing
        canvas.addEventListener('mouseup', function() {
            drawing = false;
        });
        
        function clearCanvas() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
        }
    </script>
</body>
</html>""",

    'flappy': """<!DOCTYPE html>
<html>
<body style="margin:0; overflow:hidden; background:#4ec0ca;">
    <canvas id="game" width="400" height="600"></canvas>
    <div style="position:absolute; top:20px; left:50%; transform:translateX(-50%); color:white; font-size:32px; font-family:Arial; text-shadow:2px 2px 4px rgba(0,0,0,0.5);" id="score">Score: 0</div>
    
    <script>
        let canvas = document.getElementById('game');
        let ctx = canvas.getContext('2d');
        
        // Bird 🐦
        let bird = {
            x: 80,
            y: 250,
            size: 25,
            velocity: 0,
            gravity: 0.5,
            jump: -8
        };
        
        // Pipes
        let pipes = [];
        let pipeWidth = 60;
        let pipeGap = 180;
        let pipeSpeed = 2;
        let frameCount = 0;
        let score = 0;
        let gameOver = false;
        
        // Tap to flap! 🐤
        document.addEventListener('click', function() {
            if (!gameOver) {
                bird.velocity = bird.jump;
            } else {
                // Restart game
                bird.y = 250;
                bird.velocity = 0;
                pipes = [];
                score = 0;
                frameCount = 0;
                gameOver = false;
            }
        });
        
        // Add new pipes
        function addPipe() {
            let height = Math.random() * (canvas.height - pipeGap - 100) + 50;
            pipes.push({
                x: canvas.width,
                top: height,
                bottom: height + pipeGap
            });
        }
        
        // Game loop 🎮
        function gameLoop() {
            if (gameOver) {
                ctx.fillStyle = 'rgba(0,0,0,0.5)';
                ctx.fillRect(0, 0, canvas.width, canvas.height);
                ctx.fillStyle = 'white';
                ctx.font = '40px Arial';
                ctx.textAlign = 'center';
                ctx.fillText('Game Over!', canvas.width/2, canvas.height/2);
                ctx.font = '24px Arial';
                ctx.fillText('Click to restart', canvas.width/2, canvas.height/2 + 40);
                return;
            }
            
            // Clear screen
            ctx.fillStyle = '#4ec0ca';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            // Update bird
            bird.velocity += bird.gravity;
            bird.y += bird.velocity;
            
            // Draw bird 🐦
            ctx.fillStyle = '#ffd700';
            ctx.beginPath();
            ctx.arc(bird.x, bird.y, bird.size, 0, Math.PI * 2);
            ctx.fill();
            
            // Eye
            ctx.fillStyle = 'black';
            ctx.beginPath();
            ctx.arc(bird.x + 8, bird.y - 5, 4, 0, Math.PI * 2);
            ctx.fill();
            
            // Add pipes
            frameCount++;
            if (frameCount % 90 === 0) addPipe();
            
            // Update and draw pipes
            for (let i = pipes.length - 1; i >= 0; i--) {
                let pipe = pipes[i];
                pipe.x -= pipeSpeed;
                
                // Draw top pipe
                ctx.fillStyle = '#2ecc71';
                ctx.fillRect(pipe.x, 0, pipeWidth, pipe.top);
                
                // Draw bottom pipe
                ctx.fillRect(pipe.x, pipe.bottom, pipeWidth, canvas.height - pipe.bottom);
                
                // Check collision
                if (bird.x + bird.size > pipe.x && bird.x - bird.size < pipe.x + pipeWidth) {
                    if (bird.y - bird.size < pipe.top || bird.y + bird.size > pipe.bottom) {
                        gameOver = true;
                    }
                }
                
                // Score point
                if (pipe.x + pipeWidth < bird.x && !pipe.scored) {
                    score++;
                    pipe.scored = true;
                    document.getElementById('score').textContent = 'Score: ' + score;
                }
                
                // Remove off-screen pipes
                if (pipe.x + pipeWidth < 0) pipes.splice(i, 1);
            }
            
            // Check if bird hit ground or ceiling
            if (bird.y + bird.size > canvas.height || bird.y - bird.size < 0) {
                gameOver = true;
            }
            
            requestAnimationFrame(gameLoop);
        }
        
        // Start game! 🚀
        gameLoop();
    </script>
</body>
</html>""",

    'snake': """<!DOCTYPE html>
<html>
<body style="margin:0; display:flex; justify-content:center; align-items:center; height:100vh; background:#1a1a2e; font-family:Arial;">
    <div style="text-align:center;">
        <h1 style="color:#4ecca3;">🐍 Snake Game</h1>
        <div style="color:#4ecca3; font-size:24px; margin:10px;" id="score">Score: 0</div>
        <canvas id="game" width="400" height="400" style="border:4px solid #4ecca3; background:#232931;"></canvas>
        <div style="color:#4ecca3; margin-top:10px;">Use Arrow Keys ⬆️⬇️⬅️➡️</div>
    </div>
    
    <script>
        let canvas = document.getElementById('game');
        let ctx = canvas.getContext('2d');
        let gridSize = 20;
        let tileCount = 20;
        
        // Snake 🐍
        let snake = [{x: 10, y: 10}];
        let dx = 0, dy = 0;
        
        // Food 🍎
        let food = {
            x: Math.floor(Math.random() * tileCount),
            y: Math.floor(Math.random() * tileCount)
        };
        
        let score = 0;
        let gameRunning = true;
        
        // Controls
        document.addEventListener('keydown', function(e) {
            if (e.key === 'ArrowUp' && dy === 0) { dx = 0; dy = -1; }
            if (e.key === 'ArrowDown' && dy === 0) { dx = 0; dy = 1; }
            if (e.key === 'ArrowLeft' && dx === 0) { dx = -1; dy = 0; }
            if (e.key === 'ArrowRight' && dx === 0) { dx = 1; dy = 0; }
        });
        
        function gameLoop() {
            if (!gameRunning) return;
            
            // Move snake
            let head = {x: snake[0].x + dx, y: snake[0].y + dy};
            
            // Check wall collision
            if (head.x < 0 || head.x >= tileCount || head.y < 0 || head.y >= tileCount) {
                gameRunning = false;
                alert('Game Over! Score: ' + score + ' 🎮');
                location.reload();
                return;
            }
            
            // Check self collision
            for (let segment of snake) {
                if (head.x === segment.x && head.y === segment.y) {
                    gameRunning = false;
                    alert('Game Over! Score: ' + score + ' 🎮');
                    location.reload();
                    return;
                }
            }
            
            snake.unshift(head);
            
            // Check food collision
            if (head.x === food.x && head.y === food.y) {
                score++;
                document.getElementById('score').textContent = 'Score: ' + score;
                food = {
                    x: Math.floor(Math.random() * tileCount),
                    y: Math.floor(Math.random() * tileCount)
                };
            } else {
                snake.pop();
            }
            
            // Draw
            ctx.fillStyle = '#232931';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            
            // Draw snake
            ctx.fillStyle = '#4ecca3';
            for (let segment of snake) {
                ctx.fillRect(segment.x * gridSize, segment.y * gridSize, gridSize - 2, gridSize - 2);
            }
            
            // Draw food
            ctx.fillStyle = '#ee5a6f';
            ctx.fillRect(food.x * gridSize, food.y * gridSize, gridSize - 2, gridSize - 2);
        }
        
        setInterval(gameLoop, 100);
    </script>
</body>
</html>"""
}


def normalize_request(request):
    """Normalize user input - fix abbreviations, slang, typos, and common misspellings"""
    normalized = ' ' + request.lower() + ' '  # Add spaces for word boundary matching
    
    # Common abbreviations kids use
    abbreviations = {
        ' u ': ' you ',
        ' ur ': ' your ',
        ' r ': ' are ',
        ' plz ': ' please ',
        ' pls ': ' please ',
        ' thx ': ' thanks ',
        ' ty ': ' thank you ',
        ' b4 ': ' before ',
        ' 2 ': ' to ',
        ' 4 ': ' for ',
        ' w/ ': ' with ',
        ' w/o ': ' without ',
        ' btw ': ' by the way ',
        ' idk ': ' i dont know ',
        ' omg ': ' oh my god ',
        ' rn ': ' right now ',
        ' nvm ': ' never mind ',
    }
    
    # Common contractions and slang
    contractions = {
        'cant': 'cannot',
        'dont': 'do not',
        'wont': 'will not',
        'gonna': 'going to',
        'wanna': 'want to',
        'gotta': 'got to',
        'gimme': 'give me',
        'lemme': 'let me',
        'kinda': 'kind of',
        'sorta': 'sort of',
    }
    
    # Common spelling mistakes for programming/game terms
    spelling_fixes = {
        'flappy': ['flapy', 'flapi', 'flappi', 'flappie', 'flapy bird', 'flapi bird'],
        'button': ['buton', 'buttom', 'botton', 'btn'],
        'animation': ['animashun', 'animaton', 'animasion', 'animetion'],
        'clicker': ['clikcer', 'clicker', 'clickr', 'clikr'],
        'drawing': ['drwing', 'drawng', 'drawin', 'darwing'],
        'snake': ['snak', 'sneak', 'snek'],
        'game': ['gam', 'gaem', 'gmae'],
        'make': ['mak', 'maek', 'mae'],
        'create': ['creat', 'crate', 'craete', 'crete'],
        'build': ['bild', 'buld', 'biuld'],
        'color': ['colour', 'colr', 'clor'],
        'change': ['chang', 'chagne', 'chnage'],
    }
    
    # Apply abbreviations
    for abbr, full in abbreviations.items():
        normalized = normalized.replace(abbr, full)
    
    # Apply contractions (whole words)
    for contraction, full in contractions.items():
        normalized = normalized.replace(' ' + contraction + ' ', ' ' + full + ' ')
    
    # Apply spelling fixes
    for correct, misspellings in spelling_fixes.items():
        for wrong in misspellings:
            normalized = normalized.replace(' ' + wrong + ' ', ' ' + correct + ' ')
            normalized = normalized.replace(' ' + wrong, ' ' + correct)
    
    return normalized.strip()


# Game templates mapping - recognizes game names and what they are
GAME_CONCEPTS = {
    'flappy bird': {
        'keywords': ['flappy', 'flappy bird', 'bird game', 'flying bird'],
        'description': 'side-scrolling game where you tap to make a bird fly between pipes',
        'template_key': 'flappy'
    },
    'snake': {
        'keywords': ['snake', 'snake game', 'nokia snake'],
        'description': 'game where a snake eats food and grows longer',
        'template_key': 'snake'
    },
    'pong': {
        'keywords': ['pong', 'ping pong', 'paddle game'],
        'description': 'classic paddle game where you bounce a ball',
        'template_key': 'pong'
    },
    'breakout': {
        'keywords': ['breakout', 'brick breaker', 'arkanoid'],
        'description': 'game where you break bricks with a ball and paddle',
        'template_key': 'breakout'
    },
    'tetris': {
        'keywords': ['tetris', 'block game', 'falling blocks'],
        'description': 'falling blocks puzzle game',
        'template_key': 'tetris'
    },
    'space invaders': {
        'keywords': ['space invaders', 'alien shooter', 'space shooter'],
        'description': 'shoot aliens coming from the top of screen',
        'template_key': 'shooter'
    }
}


def validate_and_fix_code(code):
    """Validate code and auto-fix common issues"""
    if not code or len(code) < 20:
        return None
    
    # Ensure proper HTML structure
    if '<!DOCTYPE html>' not in code:
        code = '<!DOCTYPE html>\n' + code
    
    if '<html>' not in code:
        code = code.replace('<!DOCTYPE html>', '<!DOCTYPE html>\n<html>')
    
    if '</html>' not in code:
        code = code + '\n</html>'
    
    if '<head>' not in code and '<body>' in code:
        code = code.replace('<html>', '<html>\n<head>\n<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1.0">\n<title>My Project</title>\n</head>')
    
    if '<body>' not in code:
        # Insert body after head or after html tag
        if '</head>' in code:
            code = code.replace('</head>', '</head>\n<body>')
        else:
            code = code.replace('<html>', '<html>\n<body>')
    
    if '</body>' not in code and '<body>' in code:
        code = code.replace('</html>', '</body>\n</html>')
    
    # Fix common JavaScript errors
    # Replace onclick="click()" with onclick="clickHandler()" to avoid native function conflict
    if 'onclick="click()"' in code:
        code = code.replace('onclick="click()"', 'onclick="clickHandler()"')
        code = code.replace('function click()', 'function clickHandler()')
    
    # Ensure script tags are properly closed
    if '<script>' in code and '</script>' not in code:
        code = code + '\n</script>'
    
    # Remove any "Code:" or "Here's the code:" prefixes
    for prefix in ['Code:', 'Here\'s the code:', 'Here is the code:', '```html', '```']:
        if code.startswith(prefix):
            code = code[len(prefix):].strip()
    
    # Remove trailing code fences
    if code.endswith('```'):
        code = code[:-3].strip()
    
    return code


def get_free_code(request):
    """Get code using templates first, AI as fallback - now understands games, abbreviations, and auto-fixes errors!"""
    try:
        # Normalize user input (fix abbreviations, slang, spelling)
        normalized_request = normalize_request(request)
        
        # Direct keyword matching first (most reliable)
        direct_matches = {
            'flappy': 'flappy',
            'bird': 'flappy',
            'snake': 'snake',
            'button': 'button',
            'animation': 'animation',
            'clicker': 'clicker',
            'drawing': 'drawing',
            'canvas': 'drawing'
        }
        
        for keyword, template_key in direct_matches.items():
            if keyword in normalized_request:
                if template_key in CODE_TEMPLATES:
                    code = CODE_TEMPLATES[template_key]
                    validated_code = validate_and_fix_code(code)
                    return validated_code if validated_code else code
        
        # Check if user is asking for a known game
        for game_name, game_info in GAME_CONCEPTS.items():
            for keyword in game_info['keywords']:
                if keyword in normalized_request:
                    # Check if we have a template for this game
                    if game_info['template_key'] in CODE_TEMPLATES:
                        code = CODE_TEMPLATES[game_info['template_key']]
                        validated_code = validate_and_fix_code(code)
                        return validated_code if validated_code else code
                else:
                    # Generate explanation that we recognize the game
                    return f"""<!DOCTYPE html>
<html>
<head>
    <title>{game_name.title()} Game</title>
    <style>
        body {{
            margin: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            font-family: Arial, sans-serif;
            color: white;
            text-align: center;
            padding: 20px;
        }}
        .container {{
            background: rgba(255, 255, 255, 0.1);
            padding: 40px;
            border-radius: 20px;
            box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
        }}
        h1 {{ font-size: 3em; margin-bottom: 20px; }}
        p {{ font-size: 1.3em; line-height: 1.6; }}
        .emoji {{ font-size: 4em; margin: 20px 0; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="emoji">🎮</div>
        <h1>{game_name.title()}!</h1>
        <p>I know what {game_name} is! It's {game_info['description']}! 🚀</p>
        <p>I'm working on adding this game template! For now, try asking for:</p>
        <p>• "make a button"<br>• "create animation"<br>• "build a clicker game"<br>• "make a drawing app"</p>
        <p>More game templates coming soon! 🎉</p>
    </div>
</body>
</html>"""
    
        # Check existing templates
        for keyword, template in CODE_TEMPLATES.items():
            if keyword in normalized_request:
                code = template
                validated_code = validate_and_fix_code(code)
                return validated_code if validated_code else code
        
        # Fallback to AI if no template matches
        ai = FreeAIHelper()
        generated_code = ai.generate_code(request)
        
        # Validate and fix the generated code
        if generated_code:
            fixed_code = validate_and_fix_code(generated_code)
            return fixed_code if fixed_code else generated_code
        
        # Ultimate fallback - return working button template
        fallback = CODE_TEMPLATES['button']
        return validate_and_fix_code(fallback) or fallback
        
    except Exception as e:
        # If anything goes wrong, return a working button template
        print(f"[ERROR] get_free_code failed: {e}")
        return CODE_TEMPLATES['button']


if __name__ == "__main__":
    # Test it!
    print("🎮 Testing FREE AI Helper...\n")
    
    # Test 1: Template-based (instant!)
    print("1. Making a button (template):")
    code = get_free_code("make a button")
    print(code[:200] + "...\n")
    
    # Test 2: Template-based (instant!)
    print("2. Making animation (template):")
    code = get_free_code("create an animation")
    print(code[:200] + "...\n")
    
    print("✅ FREE AI Helper is ready!")
    print("\n📝 To use Hugging Face AI:")
    print("1. Go to: https://huggingface.co/settings/tokens")
    print("2. Create a FREE account")
    print("3. Generate a token (Read access)")
    print("4. Replace 'hf_YOUR_FREE_KEY_HERE' in the code")

