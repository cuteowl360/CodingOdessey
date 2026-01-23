"""
Dialogue Box UI - For NPC conversations
"""
import pygame

class DialogueBox:
    def __init__(self, x, y, width, height):
        self.rect = pygame.Rect(x, y, width, height)
        self.active = False
        self.messages = []
        self.current_index = 0
        self.speaker_name = ""
        self.text_speed = 50  # characters per second
        self.current_text = ""
        self.full_text = ""
        self.char_index = 0
        self.timer = 0
        
        # Fonts
        self.name_font = pygame.font.Font(None, 36)
        self.text_font = pygame.font.Font(None, 28)
        
        # Colors
        self.bg_color = (20, 24, 50)
        self.border_color = (0, 212, 255)
        self.text_color = (255, 255, 255)
        self.name_color = (0, 212, 255)
    
    def start_conversation(self, speaker_name, messages):
        """Start a conversation"""
        self.active = True
        self.speaker_name = speaker_name
        self.messages = messages
        self.current_index = 0
        self.char_index = 0
        self.current_text = ""
        self.full_text = messages[0] if messages else ""
        self.timer = 0
    
    def next_message(self):
        """Move to next message, return False if no more messages"""
        self.current_index += 1
        if self.current_index < len(self.messages):
            self.full_text = self.messages[self.current_index]
            self.current_text = ""
            self.char_index = 0
            self.timer = 0
            return True
        return False
    
    def close(self):
        """Close dialogue box"""
        self.active = False
        self.messages = []
        self.current_index = 0
        self.current_text = ""
        self.full_text = ""
    
    def update(self, dt):
        """Update text animation"""
        if not self.active:
            return
        
        # Animate text appearing
        if self.char_index < len(self.full_text):
            self.timer += dt
            chars_to_show = int(self.text_speed * self.timer)
            self.char_index = min(chars_to_show, len(self.full_text))
            self.current_text = self.full_text[:self.char_index]
    
    def render(self, screen):
        """Render dialogue box"""
        if not self.active:
            return
        
        # Draw box background
        pygame.draw.rect(screen, self.bg_color, self.rect)
        pygame.draw.rect(screen, self.border_color, self.rect, 3)
        
        # Draw speaker name
        name_surface = self.name_font.render(self.speaker_name, True, self.name_color)
        screen.blit(name_surface, (self.rect.x + 20, self.rect.y + 15))
        
        # Draw dialogue text (word wrap)
        self._render_wrapped_text(screen, self.current_text, 
                                  self.rect.x + 20, self.rect.y + 60,
                                  self.rect.width - 40)
        
        # Draw progress indicator
        if self.char_index >= len(self.full_text):
            indicator = self.text_font.render("[E] Continue", True, (167, 139, 250))
            indicator_rect = indicator.get_rect(bottomright=(self.rect.right - 20, self.rect.bottom - 20))
            screen.blit(indicator, indicator_rect)
        
        # Show message counter
        counter = self.text_font.render(f"{self.current_index + 1}/{len(self.messages)}", 
                                       True, (100, 100, 100))
        counter_rect = counter.get_rect(bottomleft=(self.rect.x + 20, self.rect.bottom - 20))
        screen.blit(counter, counter_rect)
    
    def _render_wrapped_text(self, screen, text, x, y, max_width):
        """Render text with word wrapping"""
        words = text.split(' ')
        lines = []
        current_line = []
        
        for word in words:
            test_line = ' '.join(current_line + [word])
            test_surface = self.text_font.render(test_line, True, self.text_color)
            
            if test_surface.get_width() <= max_width:
                current_line.append(word)
            else:
                if current_line:
                    lines.append(' '.join(current_line))
                current_line = [word]
        
        if current_line:
            lines.append(' '.join(current_line))
        
        # Render each line
        for i, line in enumerate(lines[:3]):  # Max 3 lines
            line_surface = self.text_font.render(line, True, self.text_color)
            screen.blit(line_surface, (x, y + i * 35))

