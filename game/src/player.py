"""
Player class - Handles player character data and behavior
"""
import pygame

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        
        # Create placeholder sprite (64x64 blue square)
        self.image = pygame.Surface((64, 64))
        self.image.fill((0, 212, 255))  # Cyan color
        
        # Add a simple face
        pygame.draw.circle(self.image, (255, 255, 255), (20, 25), 5)  # Left eye
        pygame.draw.circle(self.image, (255, 255, 255), (44, 25), 5)  # Right eye
        pygame.draw.arc(self.image, (255, 255, 255), (15, 35, 34, 20), 0, 3.14, 2)  # Smile
        
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # Movement
        self.speed = 200  # pixels per second
        self.velocity = pygame.math.Vector2(0, 0)
        
        # Animation
        self.facing = 'down'
        self.moving = False
    
    def handle_input(self, keys):
        """Handle keyboard input for movement"""
        self.velocity.x = 0
        self.velocity.y = 0
        self.moving = False
        
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            self.velocity.y = -1
            self.facing = 'up'
            self.moving = True
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            self.velocity.y = 1
            self.facing = 'down'
            self.moving = True
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.velocity.x = -1
            self.facing = 'left'
            self.moving = True
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.velocity.x = 1
            self.facing = 'right'
            self.moving = True
        
        # Normalize diagonal movement
        if self.velocity.length() > 0:
            self.velocity = self.velocity.normalize()
    
    def update(self, dt, collision_tiles=None):
        """Update player position"""
        # Move player
        new_x = self.rect.x + self.velocity.x * self.speed * dt
        new_y = self.rect.y + self.velocity.y * self.speed * dt
        
        # Check collisions
        if collision_tiles:
            # Check X axis
            self.rect.x = new_x
            if self._check_collisions(collision_tiles):
                self.rect.x -= self.velocity.x * self.speed * dt
            
            # Check Y axis
            self.rect.y = new_y
            if self._check_collisions(collision_tiles):
                self.rect.y -= self.velocity.y * self.speed * dt
        else:
            self.rect.x = new_x
            self.rect.y = new_y
    
    def _check_collisions(self, collision_tiles):
        """Check if player collides with any tiles"""
        for tile in collision_tiles:
            if self.rect.colliderect(tile):
                return True
        return False
    
    def get_position(self):
        """Get player position"""
        return (self.rect.x, self.rect.y)
    
    def set_position(self, x, y):
        """Set player position"""
        self.rect.x = x
        self.rect.y = y

