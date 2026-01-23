"""
Academy Scene - Main hub where player can explore
"""
import pygame
from src.scenes.scene import Scene
from src.player import Player
from src.npc import NPC
from src.ui.dialogue_box import DialogueBox

class AcademyScene(Scene):
    def __init__(self, game_engine):
        super().__init__(game_engine)
        self.player = None
        self.npcs = []
        self.collision_tiles = []
        self.camera_x = 0
        self.camera_y = 0
        self.font = None
        self.dialogue_box = None
        self.active_npc = None
        self.show_omnipad = False
    
    def on_enter(self, **kwargs):
        """Initialize academy scene"""
        self.font = pygame.font.Font(None, 28)
        
        # Create player
        start_x = self.game.player_data['position']['x']
        start_y = self.game.player_data['position']['y']
        self.player = Player(start_x, start_y)
        
        # Create simple map (walls)
        self._create_map()
        
        # Create NPCs
        self._create_npcs()
        
        # Create dialogue box
        self.dialogue_box = DialogueBox(50, 500, 1180, 170)
    
    def _create_map(self):
        """Create academy map with collision tiles"""
        # Simple room boundaries (walls)
        wall_color = (40, 44, 80)
        
        # Top wall
        for x in range(0, 1280, 64):
            wall = pygame.Rect(x, 0, 64, 64)
            self.collision_tiles.append(wall)
        
        # Bottom wall
        for x in range(0, 1280, 64):
            wall = pygame.Rect(x, 656, 64, 64)
            self.collision_tiles.append(wall)
        
        # Left wall
        for y in range(64, 656, 64):
            wall = pygame.Rect(0, y, 64, 64)
            self.collision_tiles.append(wall)
        
        # Right wall
        for y in range(64, 656, 64):
            wall = pygame.Rect(1216, y, 64, 64)
            self.collision_tiles.append(wall)
        
        # Central building
        for x in range(512, 768, 64):
            for y in range(192, 384, 64):
                wall = pygame.Rect(x, y, 64, 64)
                self.collision_tiles.append(wall)
    
    def _create_npcs(self):
        """Create NPCs in the academy"""
        # Director Synthesis - center bottom
        director = NPC(600, 500, "Director Synthesis", [
            "Welcome to Odyssey Academy, Subject #4729.",
            "The Academy's Core Reactor is running at 45% power.",
            "We need you to collect Dimensional Runes from alternate universes.",
            "Begin your training in the Training Hall.",
            "The portal to Technova will unlock once you're ready."
        ])
        self.npcs.append(director)
        
        # Professor Algorithm - left side
        professor = NPC(200, 300, "Prof. Algorithm", [
            "Ah, a new student!",
            "I teach Python and programming fundamentals.",
            "You'll need coding skills to survive in Technova.",
            "Press 'I' to open your OmniPad device anytime."
        ])
        self.npcs.append(professor)
        
        # Training NPC - near building
        trainer = NPC(450, 250, "Trainer", [
            "Ready to start training?",
            "Complete lessons to unlock universes!",
            "(Training system coming soon in full version)"
        ])
        self.npcs.append(trainer)
    
    def handle_event(self, event):
        """Handle events"""
        if event.type == pygame.KEYDOWN:
            # Toggle OmniPad
            if event.key == pygame.K_i:
                self.show_omnipad = not self.show_omnipad
            
            # Interact with NPCs
            if event.key == pygame.K_e:
                if self.dialogue_box.active:
                    # Progress dialogue
                    if not self.dialogue_box.next_message():
                        self.dialogue_box.close()
                        self.active_npc = None
                else:
                    # Try to start conversation with nearby NPC
                    for npc in self.npcs:
                        distance = ((self.player.rect.centerx - npc.rect.centerx) ** 2 + 
                                  (self.player.rect.centery - npc.rect.centery) ** 2) ** 0.5
                        if distance < 80:
                            self.active_npc = npc
                            self.dialogue_box.start_conversation(npc.name, npc.dialogue)
                            break
            
            # Enter battle (temporary trigger for testing)
            if event.key == pygame.K_b:
                self.game.change_scene('battle', return_scene='academy')
    
    def update(self, dt):
        """Update academy scene"""
        # Update dialogue box
        if self.dialogue_box.active:
            self.dialogue_box.update(dt)
            return  # Don't move player during dialogue
        
        # Update player
        keys = pygame.key.get_pressed()
        self.player.handle_input(keys)
        self.player.update(dt, self.collision_tiles)
        
        # Save player position
        self.game.player_data['position']['x'] = self.player.rect.x
        self.game.player_data['position']['y'] = self.player.rect.y
        
        # Update NPCs
        for npc in self.npcs:
            npc.update(dt)
    
    def render(self, screen):
        """Render academy scene"""
        # Background
        screen.fill((10, 14, 39))
        
        # Draw floor tiles
        for x in range(64, 1216, 64):
            for y in range(64, 656, 64):
                # Skip central building area
                if not (512 <= x < 768 and 192 <= y < 384):
                    pygame.draw.rect(screen, (20, 24, 50), (x, y, 64, 64))
                    pygame.draw.rect(screen, (30, 34, 60), (x, y, 64, 64), 2)
        
        # Draw walls
        for wall in self.collision_tiles:
            pygame.draw.rect(screen, (40, 44, 80), wall)
            pygame.draw.rect(screen, (60, 64, 100), wall, 2)
        
        # Draw NPCs
        for npc in self.npcs:
            npc.render(screen)
            
            # Show interact prompt
            if not self.dialogue_box.active:
                distance = ((self.player.rect.centerx - npc.rect.centerx) ** 2 + 
                          (self.player.rect.centery - npc.rect.centery) ** 2) ** 0.5
                if distance < 80:
                    prompt = self.font.render("[E] Talk", True, (255, 255, 255))
                    screen.blit(prompt, (npc.rect.centerx - 30, npc.rect.y - 30))
        
        # Draw player
        screen.blit(self.player.image, self.player.rect)
        
        # Draw UI
        self._render_ui(screen)
        
        # Draw dialogue box
        if self.dialogue_box.active:
            self.dialogue_box.render(screen)
        
        # Draw OmniPad (simple version)
        if self.show_omnipad:
            self._render_omnipad(screen)
    
    def _render_ui(self, screen):
        """Render UI elements"""
        # Top bar - Player info
        ui_rect = pygame.Rect(10, 10, 400, 80)
        pygame.draw.rect(screen, (20, 24, 50, 200), ui_rect)
        pygame.draw.rect(screen, (0, 212, 255), ui_rect, 2)
        
        # Player name
        name_text = self.font.render(f"Subject #4729", True, (0, 212, 255))
        screen.blit(name_text, (20, 20))
        
        # Level and XP
        level_text = self.font.render(f"Level: {self.game.player_data['level']}", True, (255, 255, 255))
        screen.blit(level_text, (20, 50))
        
        xp_text = self.font.render(f"XP: {self.game.player_data['xp']}/500", True, (167, 139, 250))
        screen.blit(xp_text, (150, 50))
        
        # Controls hint
        controls = self.font.render("[WASD] Move  [E] Interact  [I] OmniPad  [B] Battle Test", True, (100, 100, 100))
        screen.blit(controls, (10, 690))
    
    def _render_omnipad(self, screen):
        """Render OmniPad interface"""
        # Semi-transparent overlay
        overlay = pygame.Surface((self.game.width, self.game.height))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        # OmniPad window
        pad_rect = pygame.Rect(200, 100, 880, 520)
        pygame.draw.rect(screen, (15, 20, 50), pad_rect)
        pygame.draw.rect(screen, (0, 212, 255), pad_rect, 3)
        
        # Title
        title_font = pygame.font.Font(None, 48)
        title = title_font.render("OMNIPAD", True, (0, 212, 255))
        screen.blit(title, (220, 120))
        
        # Tabs
        tab_font = pygame.font.Font(None, 32)
        tabs = ["Missions", "Inventory", "Stats", "Academy Status"]
        for i, tab_name in enumerate(tabs):
            tab_text = tab_font.render(tab_name, True, (167, 139, 250))
            screen.blit(tab_text, (220 + i * 200, 180))
        
        # Content area
        content_font = pygame.font.Font(None, 28)
        
        # Mission info
        mission_text = content_font.render("Active Missions:", True, (255, 255, 255))
        screen.blit(mission_text, (220, 240))
        
        mission1 = content_font.render("• Explore Odyssey Academy", True, (0, 212, 255))
        screen.blit(mission1, (240, 280))
        
        mission2 = content_font.render("• Talk to Director Synthesis", True, (0, 212, 255))
        screen.blit(mission2, (240, 310))
        
        # Stats
        stats_y = 360
        stats_texts = [
            f"Runes Collected: {self.game.player_data['runes_collected']}/5",
            f"Pets Captured: {len(self.game.player_data['pets'])}",
            f"HP: {self.game.player_data['hp']}/{self.game.player_data['max_hp']}"
        ]
        for text in stats_texts:
            stat = content_font.render(text, True, (255, 255, 255))
            screen.blit(stat, (220, stats_y))
            stats_y += 35
        
        # Close instruction
        close_text = content_font.render("Press [I] to close", True, (100, 100, 100))
        screen.blit(close_text, (220, 570))

