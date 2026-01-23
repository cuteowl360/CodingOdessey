"""
Battle Scene - Turn-based combat with STEM questions
"""
import pygame
import random
from src.scenes.scene import Scene

class BattleScene(Scene):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.return_scene = 'academy'
        self.monster = None
        self.question = None
        self.choices = []
        self.correct_answer = 0
        self.selected_choice = 0
        self.battle_state = 'question'  # question, correct, wrong, victory, defeat
        self.message = ""
        self.message_timer = 0
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        
        # Monster stats
        self.monster_hp = 0
        self.monster_max_hp = 0
        self.player_hp = 0
        
        # Question bank
        self.questions = [
            {
                'question': 'What is 12 × 8?',
                'choices': ['84', '96', '106', '92'],
                'correct': 1,
                'subject': 'Math'
            },
            {
                'question': 'What does print("Hello") output in Python?',
                'choices': ['Hello', '"Hello"', 'print', 'Error'],
                'correct': 0,
                'subject': 'Python'
            },
            {
                'question': 'What is the result of 5 + 3 × 2?',
                'choices': ['16', '11', '13', '10'],
                'correct': 1,
                'subject': 'Math'
            },
            {
                'question': 'In a circuit, what does a resistor do?',
                'choices': ['Stores energy', 'Limits current flow', 'Produces light', 'Amplifies signal'],
                'correct': 1,
                'subject': 'Circuits'
            },
            {
                'question': 'What is 2^8 (2 to the power of 8)?',
                'choices': ['128', '256', '64', '512'],
                'correct': 1,
                'subject': 'Math'
            }
        ]
    
    def on_enter(self, **kwargs):
        """Initialize battle"""
        self.return_scene = kwargs.get('return_scene', 'academy')
        
        # Fonts
        self.font_large = pygame.font.Font(None, 56)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 28)
        
        # Create monster
        self.monster = {
            'name': 'Glitchling',
            'type': 'Data Sprite',
            'color': (255, 100, 100)
        }
        self.monster_max_hp = 100
        self.monster_hp = self.monster_max_hp
        
        # Player HP
        self.player_hp = self.game.player_data['hp']
        
        # Load first question
        self._load_question()
        
        self.battle_state = 'question'
        self.message = ""
        self.selected_choice = 0
    
    def _load_question(self):
        """Load a random question"""
        q = random.choice(self.questions)
        self.question = q['question']
        self.choices = q['choices']
        self.correct_answer = q['correct']
    
    def handle_event(self, event):
        """Handle battle input"""
        if event.type == pygame.KEYDOWN:
            if self.battle_state == 'question':
                # Navigate choices
                if event.key == pygame.K_UP or event.key == pygame.K_w:
                    self.selected_choice = (self.selected_choice - 1) % len(self.choices)
                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    self.selected_choice = (self.selected_choice + 1) % len(self.choices)
                
                # Select answer
                elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    self._check_answer()
            
            elif self.battle_state in ['correct', 'wrong']:
                # Continue after showing result
                if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    if self.monster_hp <= 0:
                        self.battle_state = 'victory'
                    elif self.player_hp <= 0:
                        self.battle_state = 'defeat'
                    else:
                        self._load_question()
                        self.battle_state = 'question'
            
            elif self.battle_state in ['victory', 'defeat']:
                # Return to previous scene
                if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                    if self.battle_state == 'victory':
                        # Reward player
                        self.game.player_data['xp'] += 50
                        self.game.player_data['hp'] = self.player_hp
                    self.game.change_scene(self.return_scene)
    
    def _check_answer(self):
        """Check if selected answer is correct"""
        if self.selected_choice == self.correct_answer:
            # Correct answer - damage monster
            damage = 30
            self.monster_hp = max(0, self.monster_hp - damage)
            self.message = f"Correct! You dealt {damage} damage!"
            self.battle_state = 'correct'
        else:
            # Wrong answer - take damage
            damage = 20
            self.player_hp = max(0, self.player_hp - damage)
            self.message = f"Wrong! You took {damage} damage! Correct answer: {self.choices[self.correct_answer]}"
            self.battle_state = 'wrong'
    
    def update(self, dt):
        """Update battle state"""
        if self.message_timer > 0:
            self.message_timer -= dt
    
    def render(self, screen):
        """Render battle scene"""
        # Dark background
        screen.fill((5, 10, 30))
        
        # Battle arena effect
        pygame.draw.circle(screen, (20, 30, 60), (640, 360), 300, 5)
        
        # Draw monster
        self._render_monster(screen)
        
        # Draw player info
        self._render_player_info(screen)
        
        # Draw question/results
        if self.battle_state == 'question':
            self._render_question(screen)
        elif self.battle_state in ['correct', 'wrong']:
            self._render_result(screen)
        elif self.battle_state == 'victory':
            self._render_victory(screen)
        elif self.battle_state == 'defeat':
            self._render_defeat(screen)
    
    def _render_monster(self, screen):
        """Render monster sprite and HP"""
        # Monster sprite (simple colored square)
        monster_rect = pygame.Rect(540, 150, 200, 200)
        pygame.draw.rect(screen, self.monster['color'], monster_rect)
        pygame.draw.rect(screen, (255, 255, 255), monster_rect, 3)
        
        # Monster eyes (simple face)
        pygame.draw.circle(screen, (255, 255, 255), (590, 220), 15)
        pygame.draw.circle(screen, (255, 255, 255), (690, 220), 15)
        pygame.draw.circle(screen, (0, 0, 0), (590, 220), 8)
        pygame.draw.circle(screen, (0, 0, 0), (690, 220), 8)
        
        # Monster name
        name = self.font_medium.render(self.monster['name'], True, (255, 255, 255))
        name_rect = name.get_rect(center=(640, 110))
        screen.blit(name, name_rect)
        
        # HP bar
        hp_width = 200
        hp_percent = self.monster_hp / self.monster_max_hp
        
        # Background
        pygame.draw.rect(screen, (50, 50, 50), (540, 370, hp_width, 20))
        # Health
        pygame.draw.rect(screen, (255, 50, 50), (540, 370, hp_width * hp_percent, 20))
        # Border
        pygame.draw.rect(screen, (255, 255, 255), (540, 370, hp_width, 20), 2)
        
        # HP text
        hp_text = self.font_small.render(f"{int(self.monster_hp)}/{self.monster_max_hp}", True, (255, 255, 255))
        screen.blit(hp_text, (640 - hp_text.get_width()//2, 395))
    
    def _render_player_info(self, screen):
        """Render player HP and info"""
        # Player box
        box_rect = pygame.Rect(50, 500, 300, 150)
        pygame.draw.rect(screen, (20, 30, 60), box_rect)
        pygame.draw.rect(screen, (0, 212, 255), box_rect, 3)
        
        # Player name
        name = self.font_medium.render("Subject #4729", True, (0, 212, 255))
        screen.blit(name, (70, 515))
        
        # HP bar
        hp_width = 260
        hp_percent = self.player_hp / self.game.player_data['max_hp']
        
        # Background
        pygame.draw.rect(screen, (50, 50, 50), (70, 560, hp_width, 25))
        # Health
        pygame.draw.rect(screen, (0, 212, 255), (70, 560, hp_width * hp_percent, 25))
        # Border
        pygame.draw.rect(screen, (255, 255, 255), (70, 560, hp_width, 25), 2)
        
        # HP text
        hp_text = self.font_small.render(f"HP: {int(self.player_hp)}/{self.game.player_data['max_hp']}", 
                                        True, (255, 255, 255))
        screen.blit(hp_text, (75, 595))
    
    def _render_question(self, screen):
        """Render question and choices"""
        # Question box
        q_rect = pygame.Rect(400, 450, 800, 250)
        pygame.draw.rect(screen, (20, 30, 60), q_rect)
        pygame.draw.rect(screen, (0, 212, 255), q_rect, 3)
        
        # Question text
        question = self.font_medium.render(self.question, True, (255, 255, 255))
        screen.blit(question, (420, 470))
        
        # Choices
        for i, choice in enumerate(self.choices):
            y_pos = 520 + i * 40
            
            # Highlight selected choice
            if i == self.selected_choice:
                pygame.draw.rect(screen, (0, 212, 255, 50), (420, y_pos - 5, 750, 35))
                choice_text = self.font_small.render(f"► {chr(65+i)}) {choice}", True, (0, 212, 255))
            else:
                choice_text = self.font_small.render(f"  {chr(65+i)}) {choice}", True, (200, 200, 200))
            
            screen.blit(choice_text, (430, y_pos))
        
        # Instructions
        instructions = self.font_small.render("[↑↓] Navigate  [SPACE] Select", True, (100, 100, 100))
        screen.blit(instructions, (420, 675))
    
    def _render_result(self, screen):
        """Render answer result"""
        # Result box
        r_rect = pygame.Rect(400, 500, 800, 180)
        
        if self.battle_state == 'correct':
            pygame.draw.rect(screen, (20, 60, 30), r_rect)
            pygame.draw.rect(screen, (0, 255, 100), r_rect, 3)
            color = (0, 255, 100)
        else:
            pygame.draw.rect(screen, (60, 20, 30), r_rect)
            pygame.draw.rect(screen, (255, 50, 50), r_rect, 3)
            color = (255, 50, 50)
        
        # Message
        lines = self.message.split('!')
        for i, line in enumerate(lines):
            if line.strip():
                msg = self.font_medium.render(line.strip() + ('!' if i < len(lines)-1 else ''), 
                                             True, color)
                msg_rect = msg.get_rect(center=(800, 550 + i * 40))
                screen.blit(msg, msg_rect)
        
        # Continue prompt
        continue_text = self.font_small.render("[SPACE] Continue", True, (255, 255, 255))
        continue_rect = continue_text.get_rect(center=(800, 650))
        screen.blit(continue_text, continue_rect)
    
    def _render_victory(self, screen):
        """Render victory screen"""
        # Victory box
        v_rect = pygame.Rect(300, 300, 680, 200)
        pygame.draw.rect(screen, (20, 60, 30), v_rect)
        pygame.draw.rect(screen, (0, 255, 100), v_rect, 4)
        
        # Victory text
        victory = self.font_large.render("VICTORY!", True, (0, 255, 100))
        victory_rect = victory.get_rect(center=(640, 360))
        screen.blit(victory, victory_rect)
        
        # Rewards
        reward = self.font_medium.render("+ 50 XP   + Code Fragment", True, (255, 255, 255))
        reward_rect = reward.get_rect(center=(640, 420))
        screen.blit(reward, reward_rect)
        
        # Continue
        continue_text = self.font_small.render("[SPACE] Return to Academy", True, (200, 200, 200))
        continue_rect = continue_text.get_rect(center=(640, 470))
        screen.blit(continue_text, continue_rect)
    
    def _render_defeat(self, screen):
        """Render defeat screen"""
        # Defeat box
        d_rect = pygame.Rect(300, 300, 680, 200)
        pygame.draw.rect(screen, (60, 20, 30), d_rect)
        pygame.draw.rect(screen, (255, 50, 50), d_rect, 4)
        
        # Defeat text
        defeat = self.font_large.render("DEFEATED", True, (255, 50, 50))
        defeat_rect = defeat.get_rect(center=(640, 360))
        screen.blit(defeat, defeat_rect)
        
        # Message
        msg = self.font_medium.render("Study more and try again!", True, (255, 255, 255))
        msg_rect = msg.get_rect(center=(640, 420))
        screen.blit(msg, msg_rect)
        
        # Continue
        continue_text = self.font_small.render("[SPACE] Return to Academy", True, (200, 200, 200))
        continue_rect = continue_text.get_rect(center=(640, 470))
        screen.blit(continue_text, continue_rect)

