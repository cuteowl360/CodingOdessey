"""
Game Engine - Core game loop and scene management
"""
import pygame
from src.scenes.intro_scene import IntroScene
from src.scenes.academy_scene import AcademyScene
from src.scenes.battle_scene import BattleScene
from src.player import Player

class GameEngine:
    def __init__(self, screen, width, height):
        self.screen = screen
        self.width = width
        self.height = height
        
        # Game state
        self.current_scene = None
        self.scenes = {}
        self.player_data = {
            'name': 'Subject #4729',
            'level': 1,
            'xp': 0,
            'hp': 100,
            'max_hp': 100,
            'inventory': [],
            'runes_collected': 0,
            'pets': [],
            'unlocked_worlds': [False, False, False, False, False],
            'position': {'x': 400, 'y': 300}
        }
        
        # Initialize scenes
        self._init_scenes()
        
        # Start with intro
        self.change_scene('intro')
    
    def _init_scenes(self):
        """Initialize all game scenes"""
        self.scenes['intro'] = IntroScene(self)
        self.scenes['academy'] = AcademyScene(self)
        self.scenes['battle'] = BattleScene(self)
    
    def change_scene(self, scene_name, **kwargs):
        """Change to a different scene"""
        if scene_name in self.scenes:
            if self.current_scene:
                self.current_scene.on_exit()
            self.current_scene = self.scenes[scene_name]
            self.current_scene.on_enter(**kwargs)
    
    def handle_event(self, event):
        """Handle input events"""
        if self.current_scene:
            self.current_scene.handle_event(event)
    
    def update(self, dt):
        """Update game state"""
        if self.current_scene:
            self.current_scene.update(dt)
    
    def render(self):
        """Render current scene"""
        self.screen.fill((10, 14, 39))  # Dark background
        if self.current_scene:
            self.current_scene.render(self.screen)

