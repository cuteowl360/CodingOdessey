"""
Intro Scene - Opening cutscene and title screen
"""
import pygame
from src.scenes.scene import Scene

class IntroScene(Scene):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        self.alpha = 0
        self.fade_in = True
        self.stage = 0
        self.timer = 0
        self.messages = [
            "Initializing consciousness...",
            "Welcome, Subject #4729.",
            "You have been selected.",
            "The Academy needs you."
        ]
    
    def on_enter(self, **kwargs):
        """Initialize intro scene"""
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 32)
        self.alpha = 0
        self.stage = 0
        self.timer = 0
    
    def handle_event(self, event):
        """Handle events"""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                # Skip to academy
                self.game.change_scene('academy')
    
    def update(self, dt):
        """Update intro animation"""
        self.timer += dt
        
        # Fade in effect
        if self.fade_in:
            self.alpha = min(255, self.alpha + 200 * dt)
            if self.alpha >= 255:
                self.fade_in = False
        
        # Progress through stages
        if self.timer > 3.0 and self.stage < len(self.messages) - 1:
            self.stage += 1
            self.timer = 0
            self.alpha = 0
            self.fade_in = True
        
        # After all messages, go to academy
        if self.stage >= len(self.messages) - 1 and self.timer > 3.0:
            self.game.change_scene('academy')
    
    def render(self, screen):
        """Render intro scene"""
        screen.fill((0, 0, 0))  # Black background
        
        if self.stage < len(self.messages):
            # Render current message
            text = self.font_medium.render(self.messages[self.stage], True, (0, 212, 255))
            text.set_alpha(self.alpha)
            text_rect = text.get_rect(center=(self.game.width // 2, self.game.height // 2))
            screen.blit(text, text_rect)
        
        # Show title on last stage
        if self.stage == len(self.messages) - 1:
            title = self.font_large.render("Coding Odyssey", True, (0, 212, 255))
            title.set_alpha(self.alpha)
            title_rect = title.get_rect(center=(self.game.width // 2, self.game.height // 2 - 100))
            screen.blit(title, title_rect)
            
            subtitle = self.font_small.render("Press SPACE to begin", True, (167, 139, 250))
            subtitle.set_alpha(self.alpha * 0.7)
            subtitle_rect = subtitle.get_rect(center=(self.game.width // 2, self.game.height // 2 + 100))
            screen.blit(subtitle, subtitle_rect)

