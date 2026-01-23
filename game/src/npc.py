"""
NPC (Non-Player Character) class
"""
import pygame

class NPC(pygame.sprite.Sprite):
    def __init__(self, x, y, name, dialogue):
        super().__init__()
        
        # Create placeholder sprite (64x64 purple square)
        self.image = pygame.Surface((64, 64))
        self.image.fill((167, 139, 250))  # Purple color
        
        # Add a simple face (different from player)
        pygame.draw.circle(self.image, (255, 255, 255), (20, 20), 4)  # Left eye
        pygame.draw.circle(self.image, (255, 255, 255), (44, 20), 4)  # Right eye
        pygame.draw.rect(self.image, (255, 255, 255), (22, 40, 20, 8))  # Mouth
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # NPC data
        self.name = name
        self.dialogue = dialogue
        
        # Name tag
        self.font = pygame.font.Font(None, 20)
        self.name_surface = self.font.render(name, True, (255, 255, 255))
    
    def update(self, dt):
        """Update NPC (for future animations)"""
        pass
    
    def render(self, screen):
        """Render NPC"""
        # Draw sprite
        screen.blit(self.image, self.rect)
        
        # Draw name above NPC
        name_rect = self.name_surface.get_rect(center=(self.rect.centerx, self.rect.y - 10))
        screen.blit(self.name_surface, name_rect)

